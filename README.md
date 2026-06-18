# 🎬 AI Content Creator

A multi-agent pipeline that turns a raw marketing brief into a complete video production package — script, storyboard, refined image prompts, and AI-generated scene images — all accessible through a Streamlit chat interface.

---

## How It Works

The pipeline runs five specialized agents in sequence. Each agent receives only what it needs from the previous step, keeping responsibilities cleanly separated.

```
User Brief
    │
    ▼
┌─────────────────────┐
│  1. Brief Analyst   │  Parses the raw idea into structured JSON
└─────────────────────┘
    │ formatted brief
    ▼
┌─────────────────────┐
│  2. Script Writer   │  Writes the full video script
└─────────────────────┘
    │ script
    ├──────────────────────────────┐
    ▼                              ▼
┌─────────────────────┐  ┌──────────────────────────┐
│  3. Storyboard      │  │  4. Image Prompt Engineer │
│     Specialist      │  │                          │
└─────────────────────┘  └──────────────────────────┘
    │ storyboard JSON         │ initial prompts JSON
    └──────────┬──────────────┘
               ▼
    ┌─────────────────────┐
    │  5. Quality         │  Merges storyboard + prompts,
    │     Reviewer        │  ensures visual consistency
    └─────────────────────┘
               │ refined final prompts
               ▼
    ┌─────────────────────┐
    │  FLUX.1-schnell     │  Generates one image per scene
    │  (HuggingFace API)  │
    └─────────────────────┘
               │
               ▼
    outputs/run_YYYYMMDD_HHMMSS/
        run_..._scene_1.png
        run_..._scene_2.png
        ...
```

- **Agents (Steps 1–5)** call `qwen/qwen3-32b` via [OpenRouter](https://openrouter.ai), which gives access to hundreds of models through one unified API.
- **Image generation** uses `FLUX.1-schnell` via the HuggingFace Inference API.
- Each run is saved in its own timestamped folder — previous runs are never overwritten.

---

## Project Structure

```
ai-content-creator/
├── app.py                   # Streamlit chat interface
├── requirements.txt
├── .env                     # Secret keys (not committed)
├── .env.example             # Template — copy this to .env
│
├── src/
│   ├── agents.py            # BaseAgent and JSONAgent classes
│   ├── config.py            # Loads env vars, defines paths
│   ├── pipeline.py          # Core pipeline logic (standalone runner)
│   ├── prompts.py           # System prompts for all five agents
│   └── utils.py             # brief_to_text and other helpers
│
├── outputs/                 # Generated scene images (git-ignored)
│   └── run_20240613_182611/
│       ├── run_..._scene_1.png
│       └── run_..._scene_2.png
│
├── video_project_outputs/   # Agent JSON/text reports (git-ignored)
│   ├── 1_marketing_brief.json
│   ├── 2_video_script.txt
│   ├── 3_storyboard_directions.json
│   ├── 4_initial_image_prompts.json
│   └── 5_refined_final_prompts.json
│
└── tests/
```

---

## Setup

### 1. Clone and create a virtual environment

```bash
git clone https://github.com/your-username/ai-content-creator.git
cd ai-content-creator

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and fill in both keys:

```env
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
HUGGINGFACEHUB_API_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

**OpenRouter API key** — create one at [openrouter.ai/keys](https://openrouter.ai/keys). The pipeline uses `qwen/qwen3-32b` by default; you can swap the model by changing `MODEL_NAME` in `src/config.py`.

**HuggingFace token** — get one at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) with **read** scope. Used only for FLUX image generation.

### 4. Run the app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`.

---

## Usage

Type your marketing brief in the chat input and hit **Send**. The UI streams each agent's progress live as it finishes:

```
Brief Analyst      ✅  Parsed brief into structured JSON
Script Writer      ✅  30-second script written
Storyboard         ✅  6 scene directions generated
Image Prompt Eng.  ✅  6 initial prompts crafted
Quality Reviewer   ✅  Prompts refined for visual consistency
FLUX Generation    ⏳  Scene 3: A close-up of steaming coffee...
```

Once complete, the generated images appear inline in the chat. All outputs are also saved locally:

- Scene images → `outputs/run_YYYYMMDD_HHMMSS/`
- Agent reports (JSON + script) → `video_project_outputs/`

You can run the pipeline multiple times in the same session — each run creates a new folder and the chat history is preserved.

---

## Running Without the UI

To run the pipeline directly from a script or notebook:

```python
from src.pipeline import run_video_agency_pipeline

result = run_video_agency_pipeline("A 30-second reel for an Egyptian coffee brand targeting Gen Z")

print(result['script'])        # Video script
print(result['final_prompts']) # Refined image prompts
# Generated images are in result['images'] as Path objects
```

---

## Configuration

| Variable | Description | Required |
|---|---|---|
| `OPENROUTER_API_KEY` | OpenRouter API key — used by all five agents | ✅ |
| `HUGGINGFACEHUB_API_TOKEN` | HuggingFace token — used for FLUX image generation | ✅ |

Other settings in `src/config.py`:

| Setting | Default | Description |
|---|---|---|
| `MODEL_NAME` | `qwen/qwen3-32b` | LLM used by all agents — any OpenRouter model works |
| `OUTPUTS_DIR` | `./outputs` | Where scene images are saved |
| `AGENTS_DIR` | `./video_project_outputs` | Where JSON/text agent reports are saved |

Both output directories are created automatically on first run.

---

## Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Chat UI |
| `openai` | OpenRouter client (OpenAI-compatible) |
| `huggingface-hub` | FLUX.1-schnell inference via InferenceClient |
| `Pillow` | Saving generated images |
| `python-dotenv` | Loading `.env` |

---

## Example Output Structure

```
outputs/
└── run_20240613_182611/
    ├── run_20240613_182611_scene_1.png   # Opening shot
    ├── run_20240613_182611_scene_2.png   # Product close-up
    ├── run_20240613_182611_scene_3.png   # Lifestyle scene
    └── run_20240613_182611_scene_4.png   # Call to action

video_project_outputs/
    ├── 1_marketing_brief.json
    ├── 2_video_script.txt
    ├── 3_storyboard_directions.json
    ├── 4_initial_image_prompts.json
    └── 5_refined_final_prompts.json
```
