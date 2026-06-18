import json
import re
from datetime import datetime
from openai import OpenAI

# استيراد الإعدادات والمفاتيح والمسارات من ملف الإعدادات الخاص بنا
from src.config import OPENROUTER_KEY, OPENROUTER_BASE_URL, MODEL_NAME, AGENTS_DIR

# تهيئة عميل OpenAI ليتصل بـ OpenRouter برمجياً لمرة واحدة
client = OpenAI(
    base_url=OPENROUTER_BASE_URL,
    api_key=OPENROUTER_KEY,
)

class BaseAgent:
    
    def __init__(self, name: str, system_prompt: str, output_filename: str):
        self.name = name
        self.system_prompt = system_prompt
        self.output_filename = AGENTS_DIR / output_filename

    def run(self, user_message: str, max_tokens: int = 4096) -> str:
        print(f'\n{"="*60}')
        print(f'🤖 Running Agent: {self.name}')
        print(f'{"="*60}')

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=max_tokens,
            temperature=0.7 
        )

        output = response.choices[0].message.content
        
        # حفظ المخرج تلقائياً
        self._save(output)

        print(f'✅ {self.name} finished! Output saved to: {self.output_filename.name}')
        return output

    def _save(self, content: str):
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        header = (
            f'# {self.name} Output\n'
            f'Generated: {timestamp}\n\n'
            f'---\n\n'
        )
        with open(self.output_filename, 'w', encoding='utf-8') as f:
            f.write(header + content)


class JSONAgent(BaseAgent):
    
    def run(self, user_message: str, max_tokens: int = 4096) -> dict:
        print(f'\n{"="*60}')
        print(f'📦 Running JSON Agent: {self.name}')
        print(f'{"="*60}')

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": user_message}
            ],
            max_tokens=max_tokens,
            temperature=0.2 
        )

        raw = response.choices[0].message.content.strip()

        raw = re.sub(r'^```json\s*', '', raw)
        raw = re.sub(r'^```\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw)

        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as e:
            print(f'❌ JSON Parsing Error: {e}')
            # إنشاء ملف للطوارئ لحفظ المخرج الخربان لمراجعته
            fallback_path = self.output_filename.with_suffix('.raw.txt')
            with open(fallback_path, 'w', encoding='utf-8') as f:
                f.write(raw)
            raise json.JSONDecodeError(f"النموذج أخرج صيغة JSON تالفة. تم حفظ النص الخام في {fallback_path.name}", raw, e.pos)

        self._save(parsed)
        print(f'✅ {self.name} finished! Valid JSON saved to: {self.output_filename.name}')
        return parsed

    def _save(self, content):
        with open(self.output_filename, 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
