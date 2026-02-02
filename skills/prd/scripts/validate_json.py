import json
import sys
import re


def clean_json_content(json_str: str) -> str:
    """Remove trailing commas from JSON content to make it valid."""
    # Remove comma before closing brackets/braces
    json_str = re.sub(r",(\s*[}\]])", r"\1", json_str)
    return json_str


def validate_and_format_json(json_str: str) -> tuple[str, bool]:
    """Validate JSON and return formatted version with success status."""
    try:
        data = json.loads(json_str)
        return json.dumps(data, indent=2, ensure_ascii=False), True
    except json.JSONDecodeError as e:
        return json_str, False


def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_json.py <json_string>")
        sys.exit(1)

    json_str = sys.argv[1]

    # First try to parse and re-format
    formatted, is_valid = validate_and_format_json(json_str)

    if is_valid:
        print(formatted, end="")
        sys.exit(0)

    # If invalid, try to clean trailing commas and re-parse
    cleaned = clean_json_content(json_str)
    formatted, is_valid = validate_and_format_json(cleaned)

    if is_valid:
        print(formatted, end="")
    else:
        sys.stderr.write("Invalid JSON: Could not parse after cleaning\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
