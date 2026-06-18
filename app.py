import streamlit as st
from pathlib import Path
from PIL import Image
from src.pipeline import run_video_agency_pipeline
from src.config import OUTPUTS_DIR

# ---------------------------------------------------------------
# Page config — must be the very first Streamlit call
# ---------------------------------------------------------------
st.set_page_config(
    page_title="SAYL · AI Video Creator",
    page_icon="🎬",
    layout="wide",
)

# ---------------------------------------------------------------
# Global CSS — blue gradient theme, yellow accents
# ---------------------------------------------------------------
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── Root palette ── */
:root {
    --blue-deep:   #0a1628;
    --blue-dark:   #0d1f3c;
    --blue-mid:    #102a50;
    --blue-bright: #1a4a8a;
    --blue-accent: #2d6bcf;
    --blue-light:  #4d8ee8;
    --yellow:      #f5c842;
    --yellow-dark: #d4a820;
    --white:       #e8f0fe;
    --muted:       #7a9cc4;
    --border:      rgba(45,107,207,0.35);
}

/* ── App-wide reset ── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif;
    background: linear-gradient(160deg, var(--blue-deep) 0%, var(--blue-mid) 50%, #0b2540 100%);
    color: var(--white);
}

/* ── Remove default Streamlit padding ── */
[data-testid="stAppViewContainer"] > .main { padding-top: 0; }
[data-testid="stHeader"] { background: transparent; }
section[data-testid="stSidebar"] { display: none; }

/* ── Top bar / header ── */
.sayl-header {
    display: flex;
    align-items: center;
    gap: 14px;
    padding: 24px 32px 18px;
    border-bottom: 1px solid var(--border);
    background: linear-gradient(90deg, rgba(10,22,40,0.95) 0%, rgba(16,42,80,0.8) 100%);
    backdrop-filter: blur(10px);
    position: sticky;
    top: 0;
    z-index: 100;
}
.sayl-logo {
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: 3px;
    color: var(--yellow);
    text-shadow: 0 0 24px rgba(245,200,66,0.4);
}
.sayl-tagline {
    font-size: 0.82rem;
    color: var(--muted);
    letter-spacing: 0.5px;
    margin-top: 2px;
}
.sayl-badge {
    margin-left: auto;
    font-size: 0.72rem;
    background: rgba(45,107,207,0.25);
    border: 1px solid var(--blue-accent);
    border-radius: 20px;
    padding: 4px 14px;
    color: var(--blue-light);
    letter-spacing: 0.5px;
}

/* ── Chat container ── */
.chat-wrap {
    max-width: 900px;
    margin: 0 auto;
    padding: 28px 16px 120px;
}

/* ── Chat bubbles ── */
[data-testid="stChatMessage"] {
    background: transparent !important;
    border: none !important;
    padding: 6px 0 !important;
}

/* User bubble */
[data-testid="stChatMessage"][data-role="user"] .stMarkdown,
[data-testid="stChatMessage"]:has([aria-label="user avatar"]) .stMarkdown {
    background: linear-gradient(135deg, #1a4a8a 0%, #2d6bcf 100%);
    border: 1px solid rgba(77,142,232,0.4);
    border-radius: 18px 18px 4px 18px;
    padding: 14px 20px;
    color: var(--white);
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}

/* Assistant bubble */
[data-testid="stChatMessage"][data-role="assistant"] .stMarkdown,
[data-testid="stChatMessage"]:has([aria-label="assistant avatar"]) .stMarkdown {
    background: linear-gradient(135deg, rgba(13,31,60,0.95) 0%, rgba(16,42,80,0.9) 100%);
    border: 1px solid var(--border);
    border-radius: 18px 18px 18px 4px;
    padding: 18px 22px;
    color: var(--white);
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}

/* ── Step cards inside assistant bubble ── */
.step-card {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    background: rgba(45,107,207,0.1);
    border: 1px solid rgba(45,107,207,0.2);
    border-radius: 10px;
    padding: 12px 16px;
    margin: 8px 0;
}
.step-icon { font-size: 1.2rem; flex-shrink: 0; margin-top: 2px; }
.step-body { flex: 1; min-width: 0; }
.step-label {
    font-weight: 600;
    color: var(--blue-light);
    font-size: 0.88rem;
}
.step-badge {
    display: inline-block;
    background: rgba(245,200,66,0.15);
    border: 1px solid rgba(245,200,66,0.4);
    color: var(--yellow);
    border-radius: 12px;
    padding: 1px 10px;
    font-size: 0.72rem;
    margin-left: 8px;
    font-weight: 500;
}
.step-preview {
    font-size: 0.8rem;
    color: var(--muted);
    margin-top: 4px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

/* ── Script display ── */
.script-box {
    background: rgba(10,22,40,0.8);
    border: 1px solid var(--border);
    border-left: 3px solid var(--yellow);
    border-radius: 10px;
    padding: 16px 20px;
    font-size: 0.85rem;
    color: var(--white);
    white-space: pre-wrap;
    margin-top: 14px;
    line-height: 1.6;
}

/* ── Image grid ── */
.scenes-title {
    font-size: 1rem;
    font-weight: 700;
    color: var(--yellow);
    margin: 20px 0 10px;
    letter-spacing: 0.5px;
}

/* ── Summary pill ── */
.summary-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-weight: 700;
    font-size: 1rem;
    color: var(--white);
    margin-bottom: 14px;
}

/* ── Error box ── */
.error-box {
    background: rgba(180,30,30,0.15);
    border: 1px solid rgba(220,60,60,0.4);
    border-radius: 10px;
    padding: 12px 16px;
    color: #ff8080;
    font-size: 0.85rem;
    margin-top: 10px;
}

/* ── Chat input bar ── */
[data-testid="stChatInput"] {
    background: rgba(13,31,60,0.95) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    padding: 4px 8px !important;
    backdrop-filter: blur(10px);
}
[data-testid="stChatInput"] textarea {
    color: var(--white) !important;
    background: transparent !important;
    font-family: 'Inter', sans-serif !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--muted) !important;
}

/* ── Send button → yellow ── */
[data-testid="stChatInput"] button,
[data-testid="stChatInputSubmitButton"] {
    background: var(--yellow) !important;
    border-radius: 10px !important;
    border: none !important;
    color: var(--blue-deep) !important;
}
[data-testid="stChatInput"] button:hover,
[data-testid="stChatInputSubmitButton"]:hover {
    background: var(--yellow-dark) !important;
}
[data-testid="stChatInput"] button svg path,
[data-testid="stChatInputSubmitButton"] svg path {
    fill: var(--blue-deep) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--blue-deep); }
::-webkit-scrollbar-thumb { background: var(--blue-bright); border-radius: 4px; }

/* ── Streamlit code block ── */
.stCode { border-radius: 10px; }

/* ── Image captions ── */
[data-testid="caption"] { color: var(--muted) !important; font-size: 0.75rem !important; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
st.markdown("""
<div class="sayl-header">
    <div>
        <div class="sayl-logo">SAYL</div>
        <div class="sayl-tagline">AI-Powered Video Content Studio</div>
    </div>
    <div class="sayl-badge">🤖 Multi-Agent Pipeline</div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Session State
# ---------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "running" not in st.session_state:
    st.session_state.running = False

# ---------------------------------------------------------------
# Helper: render an agent result message
# ---------------------------------------------------------------
def render_agent_message(msg: dict):
    with st.chat_message("assistant"):

        # Summary line
        if msg.get("summary"):
            st.markdown(f'<div class="summary-pill">{msg["summary"]}</div>', unsafe_allow_html=True)

        # Step cards
        status_icon = {"done": "✅", "active": "⏳", "error": "❌"}
        for step in msg.get("steps", []):
            icon = status_icon.get(step["status"], "✅")
            st.markdown(f"""
            <div class="step-card">
                <div class="step-icon">{icon}</div>
                <div class="step-body">
                    <div>
                        <span class="step-label">{step['label']}</span>
                        <span class="step-badge">{step['badge']}</span>
                    </div>
                    <div class="step-preview">{step['preview'][:180]}…</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Error
        if msg.get("error"):
            st.markdown(f'<div class="error-box">⚠️ {msg["error"]}</div>', unsafe_allow_html=True)

        # Script
        if msg.get("script"):
            st.markdown("### 📄 Video Script")
            st.markdown(f'<div class="script-box">{msg["script"]}</div>', unsafe_allow_html=True)

        # Generated images
        if msg.get("images"):
            st.markdown('<div class="scenes-title">🖼️ Generated Scenes</div>', unsafe_allow_html=True)
            cols = st.columns(3)
            for i, img_path in enumerate(msg["images"]):
                try:
                    img = Image.open(img_path)
                    with cols[i % 3]:
                        st.image(img, caption=img_path.stem.replace("_", " ").title(), width="stretch")
                except Exception as e:
                    st.markdown(f'<div class="error-box">Failed to load {img_path.name}: {e}</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Core: run pipeline and display results
# ---------------------------------------------------------------
def run_pipeline_and_stream(user_brief: str):
    st.session_state.running = True

    with st.chat_message("assistant"):
        st.markdown("🔍 **Analyzing your request and spinning up the agent pipeline…**")

    try:
        results = run_video_agency_pipeline(user_brief)
    except Exception as e:
        error_msg = {
            "steps": [],
            "summary": "⚠️ Pipeline encountered an error.",
            "error": f"Pipeline failed: {e}",
            "script": "",
            "images": [],
        }
        render_agent_message(error_msg)
        st.session_state.messages.append({"role": "assistant", "content": error_msg})
        st.session_state.running = False
        return

    if results is None:
        error_msg = {
            "steps": [],
            "summary": "⚠️ Pipeline returned no results.",
            "error": (
                "No output was produced. Check your API keys, "
                "HuggingFace credits, and terminal logs."
            ),
            "script": "",
            "images": [],
        }
        render_agent_message(error_msg)
        st.session_state.messages.append({"role": "assistant", "content": error_msg})
        st.session_state.running = False
        return

    # Collect images from the run-specific subfolder that pipeline created
    images_dir = results.get("images_dir", OUTPUTS_DIR)
    generated_images = sorted(images_dir.glob("*.png"))
    total_scenes = len(results.get("final_prompts", {}).get("scenes", [])) or 5
    image_count = len(generated_images)

    if image_count == 0:
        summary = "⚠️ Pipeline finished — no images were generated (check HuggingFace credits)."
    elif image_count < total_scenes:
        summary = f"⚠️ Partial success: {image_count}/{total_scenes} scenes generated."
    else:
        summary = "✨ Pipeline complete! Your video content is ready."

    agent_msg = {
        "steps": [
            {
                "label": "Brief Analyst",
                "badge": "Step 1 / 5",
                "preview": str(results.get("brief") or "N/A"),
                "status": "done" if results.get("brief") else "error",
            },
            {
                "label": "Script Writer",
                "badge": "Step 2 / 5",
                "preview": str(results.get("script") or "N/A"),
                "status": "done" if results.get("script") else "error",
            },
            {
                "label": "Storyboard Specialist",
                "badge": "Step 3 / 5",
                "preview": str(results.get("storyboard") or "N/A"),
                "status": "done" if results.get("storyboard") else "error",
            },
            {
                "label": "Image Prompt Engineer",
                "badge": "Step 4 / 5",
                "preview": str(results.get("final_prompts") or "N/A"),
                "status": "done" if results.get("final_prompts") else "error",
            },
            {
                "label": "Image Generation · FLUX",
                "badge": "Step 5 / 5",
                "preview": f"{image_count} scene(s) saved to {OUTPUTS_DIR}",
                "status": (
                    "done" if image_count == total_scenes
                    else ("error" if image_count == 0 else "active")
                ),
            },
        ],
        "script": results.get("script") or "",
        "images": generated_images,
        "summary": summary,
        "error": None,
    }

    render_agent_message(agent_msg)
    st.session_state.messages.append({"role": "assistant", "content": agent_msg})
    st.session_state.running = False

# ---------------------------------------------------------------
# Chat history replay
# ---------------------------------------------------------------
st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)

for message in st.session_state.messages:
    if message["role"] == "user":
        with st.chat_message("user"):
            st.markdown(message["content"])
    else:
        render_agent_message(message["content"])

# ---------------------------------------------------------------
# Chat input
# ---------------------------------------------------------------
if prompt := st.chat_input("Describe your video idea — product, audience, vibe…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not st.session_state.running:
        run_pipeline_and_stream(prompt)

st.markdown('</div>', unsafe_allow_html=True)