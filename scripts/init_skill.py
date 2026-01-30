#!/usr/bin/env python3
"""Initialize a new skill directory structure."""

import argparse
import os
import sys


def main():
    parser = argparse.ArgumentParser(description="Initialize a new skill")
    parser.add_argument("name", help="Skill name (lowercase, hyphens only)")
    parser.add_argument("--path", default="skills", help="Output directory (default: skills)")
    parser.add_argument("--description", help="Skill description")

    args = parser.parse_args()

    skill_name = args.name.lower().replace(" ", "-")

    if not skill_name.replace("-", "").isalnum():
        print(
            "Error: Skill name must contain only lowercase letters, numbers, and hyphens",
            file=sys.stderr,
        )
        sys.exit(1)

    skill_dir = os.path.join(args.path, skill_name)
    os.makedirs(skill_dir, exist_ok=True)
    os.makedirs(os.path.join(skill_dir, "scripts"), exist_ok=True)
    os.makedirs(os.path.join(skill_dir, "references"), exist_ok=True)
    os.makedirs(os.path.join(skill_dir, "assets"), exist_ok=True)

    description = args.description or f"A skill for {skill_name}"

    skill_md = f"""---
name: {skill_name}
description: {description}
license: MIT
compatibility: opencode
---

## What I do
- [List what this skill does]
- [Add more bullet points]

## When to use me
Use this when you need to [describe when to use this skill].

## How I work
1. [Step 1 of the workflow]
2. [Step 2 of the workflow]
3. [Step 3 of the workflow]
"""

    with open(os.path.join(skill_dir, "SKILL.md"), "w") as f:
        f.write(skill_md)

    print(f"Created skill: {skill_dir}")
    print(f"Edit {skill_dir}/SKILL.md to customize the skill")
    print(f"Add scripts to {skill_dir}/scripts/")
    print(f"Add references to {skill_dir}/references/")
    print(f"Add assets to {skill_dir}/assets/")


if __name__ == "__main__":
    main()
