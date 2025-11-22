import re
import json

def extract_json_from_text(text: str) -> str:
    """
    Extracts a JSON string from a text that might contain markdown code blocks
    or other preamble/postamble.
    """
    # 1. Try to find content within ```json ... ``` or ``` ... ```
    match = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if match:
        text = match.group(1)
    
    # 2. Find the first '{' and last '}'
    start = text.find("{")
    end = text.rfind("}")
    
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    
    # Return original if no braces found (let json.loads fail naturally or handle it)
    return text.strip()
