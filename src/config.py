import os
from pathlib import Path
from dotenv import load_dotenv

# شحن المتغيرات السرية من ملف .env
load_dotenv()

# قراءة المفاتيح الإستراتيجية
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
HF_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# اسم الموديل المعتمد في الـ Pipeline
MODEL_NAME = "qwen/qwen3-32b"

# إدارة المسارات والمجلدات محلياً بنظام البرودكشن
BASE_DIR = Path(__file__).resolve().parent.parent

# مجلد حفظ الصور المتولدة
OUTPUTS_DIR = BASE_DIR / "outputs"
OUTPUTS_DIR.mkdir(exist_ok=True)

# مجلد حفظ تقارير الـ Agents (السكربتات والـ JSON)
AGENTS_DIR = BASE_DIR / "video_project_outputs"
AGENTS_DIR.mkdir(exist_ok=True)

print("⚙️ Configuration and paths loaded successfully.")
 