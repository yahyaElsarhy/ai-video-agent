def brief_to_text(brief: dict) -> str:
    """
    تحول قاموس بيانات العميل إلى تقرير نصي منسق ومنظم جداً.
    """
    lines = [
        'CLIENT BRIEF REPORT',
        '=' * 40
    ]
    for k, v in brief.items():
        # تنظيف المفاتيح لتصبح كلمات تبدأ بحرف كبير ومقروءة
        formatted_key = k.replace("_", " ").title()
        lines.append(f'{formatted_key}: {v}')
        
    return '\n'.join(lines)
