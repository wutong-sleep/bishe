import html
import re

def escape_html(text: str) -> str:
    if not text:
        return ""
    return html.escape(str(text))

def escape_dict(data: dict) -> dict:
    result = {}
    for key, value in data.items():
        if isinstance(value, str):
            result[key] = escape_html(value)
        elif isinstance(value, dict):
            result[key] = escape_dict(value)
        elif isinstance(value, list):
            result[key] = escape_list(value)
        else:
            result[key] = value
    return result

def escape_list(data: list) -> list:
    result = []
    for item in data:
        if isinstance(item, str):
            result.append(escape_html(item))
        elif isinstance(item, dict):
            result.append(escape_dict(item))
        elif isinstance(item, list):
            result.append(escape_list(item))
        else:
            result.append(item)
    return result

def sanitize_input(text: str) -> str:
    if not text:
        return ""
    text = escape_html(text)
    dangerous_patterns = [
        r'<script.*?>.*?</script>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe.*?>.*?</iframe>',
        r'<object.*?>.*?</object>',
        r'<embed.*?>',
        r'<link.*?>',
        r'<style.*?>.*?</style>',
    ]
    for pattern in dangerous_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE | re.DOTALL)
    return text
