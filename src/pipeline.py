import json
from pathlib import Path
from PIL import Image
from huggingface_hub import InferenceClient

# Import the agents, configs, and prompts
from src.config import HF_TOKEN, OUTPUTS_DIR
from src.agents import BaseAgent, JSONAgent
from src.utils import brief_to_text
from src.prompts import (
    BRIEF_ANALYST_PROMPT,
    SCRIPT_WRITER_PROMPT,
    STORYBOARD_PROMPT,
    IMAGE_PROMPTS_PROMPT,
    QUALITY_REVIEWER_PROMPT,
)


def run_video_agency_pipeline(raw_user_brief: str) -> dict:
    """
    Manages the complete Marketing Agency Pipeline step by step in order.
    Receives the user's raw idea, outputs the script and prompts, and generates images.
    """
    results = {}

    # ------------------------------------------------------------------
    # Step 1: Brief Analyst (JSON)
    # ------------------------------------------------------------------
    brief_analyst = JSONAgent(
        name="Step 1: Brief Analyst",
        system_prompt=BRIEF_ANALYST_PROMPT,
        output_filename="1_marketing_brief.json",
    )
    brief_json = brief_analyst.run(raw_user_brief)
    results["brief"] = brief_json

    # Convert the JSON to a readable text report for the next agent
    formatted_brief_text = brief_to_text(brief_json)

    # ------------------------------------------------------------------
    # Step 2: Script Writer (Text)
    # ------------------------------------------------------------------
    script_writer = BaseAgent(
        name="Step 2: Script Writer",
        system_prompt=SCRIPT_WRITER_PROMPT,
        output_filename="2_video_script.txt",
    )
    video_script = script_writer.run(formatted_brief_text)
    results["script"] = video_script

    # ------------------------------------------------------------------
    # Step 3: Storyboard Agent (JSON)
    # ------------------------------------------------------------------
    storyboard_agent = JSONAgent(
        name="Step 3: Storyboard Specialist",
        system_prompt=STORYBOARD_PROMPT,
        output_filename="3_storyboard_directions.json",
    )
    # Pass the generated script from Step 2 for the agent to work on independently
    storyboard_json = storyboard_agent.run(video_script)
    results["storyboard"] = storyboard_json

    # ------------------------------------------------------------------
    # Step 4: Image Prompts Agent (JSON)
    # ------------------------------------------------------------------
    image_prompts_agent = JSONAgent(
        name="Step 4: AI Image Prompt Engineer",
        system_prompt=IMAGE_PROMPTS_PROMPT,
        output_filename="4_initial_image_prompts.json",
    )
    # Runs independently based on the script as well
    initial_prompts_json = image_prompts_agent.run(video_script)

    # ------------------------------------------------------------------
    # Step 5: Quality Reviewer (JSON)
    # ------------------------------------------------------------------
    quality_reviewer = JSONAgent(
        name="Step 5: Creative Quality Reviewer",
        system_prompt=QUALITY_REVIEWER_PROMPT,
        output_filename="5_refined_final_prompts.json",
    )
    # Merges the outputs of Steps 3 and 4 for review and visual consistency
    review_input_data = {
        "storyboard_directions": storyboard_json,
        "initial_image_prompts": initial_prompts_json,
    }
    refined_prompts_json = quality_reviewer.run(
        json.dumps(review_input_data, ensure_ascii=False)
    )
    results["final_prompts"] = refined_prompts_json

    # ==================================================================
    # Image Generation: iterate over approved final prompts and generate
    # ==================================================================
    from datetime import datetime

    print(f'\n{"="*60}\n🎨 Initiating Image Generation via FLUX API\n{"="*60}')

    hf_client = InferenceClient(
        model="black-forest-labs/FLUX.1-schnell",
        token=HF_TOKEN,
    )

    # Create a new timestamped subfolder for this run's images
    # so previous runs are never deleted and every run is isolated
    run_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_images_dir = OUTPUTS_DIR / f"run_{run_timestamp}"
    run_images_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 Images will be saved to: {run_images_dir}")

    # Store the run folder path so app.py can find the images
    results["images_dir"] = run_images_dir

    # ── Debug: print the raw structure so we always know what the model returned ──
    print(f"\n📦 refined_prompts_json type: {type(refined_prompts_json)}")
    if isinstance(refined_prompts_json, dict):
        print(f"📦 Top-level keys: {list(refined_prompts_json.keys())}")
    elif isinstance(refined_prompts_json, list) and refined_prompts_json:
        first = refined_prompts_json[0]
        print(f"📦 First item keys: {list(first.keys()) if isinstance(first, dict) else first}")

    # Keys that could wrap the scene list at the top level
    SCENE_LIST_KEYS = ["final_prompts", "prompts", "refined_prompts", "scenes"]
    # Keys inside each scene item that could hold the actual image prompt text
    # Priority: most-specific (Quality Reviewer) → most-generic (Script Writer)
    PROMPT_TEXT_KEYS = [
        "final_image_prompt",  # Quality Reviewer output
        "image_prompt",        # Image Prompts Agent output
        "prompt",              # generic fallback
        "visual_description",  # Script Writer output (last resort)
    ]

    # ── Unwrap the scene list from its container ──
    if isinstance(refined_prompts_json, dict):
        unwrapped = False
        for key in SCENE_LIST_KEYS:
            if key in refined_prompts_json and isinstance(refined_prompts_json[key], list):
                print(f"📂 Unwrapping list from key: \'{key}\'")
                refined_prompts_json = refined_prompts_json[key]
                unwrapped = True
                break
        if not unwrapped:
            print("⚠️ No list found under any known key — wrapping the whole dict as one item.")
            refined_prompts_json = [refined_prompts_json]

    if not isinstance(refined_prompts_json, list) or not refined_prompts_json:
        print("❌ No scenes to process after unwrapping. Skipping image generation.")
        refined_prompts_json = []
    else:
        print(f"✅ Found {len(refined_prompts_json)} scene(s) to generate.")

    for idx, item in enumerate(refined_prompts_json):
        scene_num = item.get("scene_number", idx + 1)

        # Try every known key in priority order until we find a non-empty string
        prompt_text = ""
        for key in PROMPT_TEXT_KEYS:
            value = item.get(key, "")
            if value and isinstance(value, str) and value.strip():
                prompt_text = value.strip()
                print(f"🔑 Scene {scene_num}: using prompt from key \'{key}\'")
                break

        if not prompt_text:
            print(f"⚠️ No prompt found for Scene {scene_num}. Item keys: {list(item.keys())}. Skipping...")
            continue

        print(f"🎬 Sending Prompt to FLUX for Scene {scene_num}...")
        print(f"📄 Prompt Preview: {prompt_text[:60]}...")

        try:
            # Call the API — the library returns a ready-to-save image object
            image = hf_client.text_to_image(prompt_text)

            # Save into the run-specific subfolder
            image_save_path = run_images_dir / f"scene_{scene_num}.png"
            image.save(image_save_path)

            print(f"✅ Saved successfully: {run_images_dir.name}/scene_{scene_num}.png")

        except Exception as e:
            error_str = str(e)
            print(f"❌ Failed to generate image for Scene {scene_num}: {e}")

            # 402 = quota exhausted — no point retrying the remaining scenes
            if "402" in error_str:
                print(
                    "🚫 HuggingFace quota exhausted (402 Payment Required). "
                    "Stopping image generation early to avoid further failed attempts. "
                    "Top up your credits or subscribe to PRO to continue."
                )
                break

    return results