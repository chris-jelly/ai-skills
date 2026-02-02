import json
import re


def clean_json_content(json_str: str) -> str:
    """Remove trailing commas from JSON content to make it valid."""
    json_str = re.sub(r",(\s*[}\]])", r"\1", json_str)
    return json_str


def validate_and_format_json(json_str: str) -> tuple[str, bool]:
    """Validate JSON and return formatted version with success status."""
    try:
        data = json.loads(json_str)
        return json.dumps(data, indent=2, ensure_ascii=False), True
    except json.JSONDecodeError:
        return json_str, False


def fix_trailing_commas(json_content: str) -> str:
    """Fix trailing commas in JSON content."""
    cleaned = clean_json_content(json_content)
    formatted, is_valid = validate_and_format_json(cleaned)
    return formatted if is_valid else cleaned
