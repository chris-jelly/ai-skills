#!/usr/bin/env python3
"""Package a skill for distribution."""

import argparse
import os
import shutil
import sys
import zipfile


def main():
    parser = argparse.ArgumentParser(description="Package a skill into a zip file")
    parser.add_argument("path", help="Path to skill directory")
    parser.add_argument("--output", "-o", help="Output zip file path (default: <name>-skill.zip)")

    args = parser.parse_args()

    if not os.path.isdir(args.path):
        print(f"Error: {args.path} is not a directory", file=sys.stderr)
        sys.exit(1)

    skill_md = os.path.join(args.path, "SKILL.md")
    if not os.path.exists(skill_md):
        print(f"Error: SKILL.md not found in {args.path}", file=sys.stderr)
        sys.exit(1)

    skill_name = os.path.basename(args.path)
    output_path = args.output or f"{skill_name}-skill.zip"

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(args.path):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, args.path)
                zf.write(file_path, arcname)

    print(f"Packaged skill: {output_path}")
    print(f"  Size: {os.path.getsize(output_path)} bytes")


if __name__ == "__main__":
    main()
