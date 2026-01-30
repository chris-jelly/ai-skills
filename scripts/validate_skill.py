#!/usr/bin/env python3
"""Validate a SKILL.md file."""

import argparse
import os
import re
import sys
import yaml


def validate_name(name, directory_name):
    if not 1 <= len(name) <= 64:
        print("Error: name must be 1-64 characters", file=sys.stderr)
        return False

    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", name):
        print(
            "Error: name must be lowercase alphanumeric with single hyphen separators",
            file=sys.stderr,
        )
        return False

    if name != directory_name:
        print(f"Error: name '{name}' must match directory name '{directory_name}'", file=sys.stderr)
        return False

    return True


def validate_description(description):
    if not 1 <= len(description) <= 1024:
        print("Error: description must be 1-1024 characters", file=sys.stderr)
        return False
    return True


def validate_frontmatter(frontmatter):
    if "name" not in frontmatter:
        print("Error: missing required field 'name'", file=sys.stderr)
        return False

    if "description" not in frontmatter:
        print("Error: missing required field 'description'", file=sys.stderr)
        return False

    valid_fields = {"name", "description", "license", "compatibility", "metadata"}
    for field in frontmatter:
        if field not in valid_fields:
            print(f"Warning: unknown field '{field}' (will be ignored)")

    return True


def main():
    parser = argparse.ArgumentParser(description="Validate a SKILL.md file")
    parser.add_argument("path", help="Path to skill directory or SKILL.md file")

    args = parser.parse_args()

    if args.path.endswith("SKILL.md"):
        skill_dir = os.path.dirname(args.path)
        skill_md = args.path
    else:
        skill_dir = args.path
        skill_md = os.path.join(args.path, "SKILL.md")

    if not os.path.exists(skill_md):
        print(f"Error: SKILL.md not found at {skill_md}", file=sys.stderr)
        sys.exit(1)

    with open(skill_md) as f:
        content = f.read()

    if not content.startswith("---"):
        print("Error: SKILL.md must start with YAML frontmatter delimited by ---", file=sys.stderr)
        sys.exit(1)

    try:
        frontmatter_end = content.find("---", 4)
        if frontmatter_end == -1:
            print("Error: missing closing --- for frontmatter", file=sys.stderr)
            sys.exit(1)

        frontmatter_str = content[4:frontmatter_end]
        frontmatter = yaml.safe_load(frontmatter_str)

        if frontmatter is None:
            print("Error: frontmatter is empty", file=sys.stderr)
            sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error parsing YAML frontmatter: {e}", file=sys.stderr)
        sys.exit(1)

    if not validate_frontmatter(frontmatter):
        sys.exit(1)

    if not validate_name(frontmatter["name"], os.path.basename(skill_dir)):
        sys.exit(1)

    if not validate_description(frontmatter["description"]):
        sys.exit(1)

    print(f"Valid: {skill_dir}/SKILL.md")
    print(f"  Name: {frontmatter['name']}")
    print(f"  Description: {frontmatter['description']}")
    if "license" in frontmatter:
        print(f"  License: {frontmatter['license']}")
    if "compatibility" in frontmatter:
        print(f"  Compatibility: {frontmatter['compatibility']}")


if __name__ == "__main__":
    main()
