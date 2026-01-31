#!/usr/bin/env python3
"""Initialize a new personal project with the personal-pm framework."""

import argparse
import os
import sys
import shutil
from pathlib import Path
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description="Initialize a new personal project")
    parser.add_argument("project_name", help="Name of the project (creates a new directory)")
    parser.add_argument(
        "--templates-dir",
        default=None,
        help="Path to templates directory (default: auto-detect from skill location)",
    )

    args = parser.parse_args()

    project_name = args.project_name

    if not project_name or not project_name.strip():
        print("Error: Project name is required", file=sys.stderr)
        sys.exit(1)

    project_dir = Path(project_name).resolve()

    if project_dir.exists():
        print(f"Error: Directory '{project_dir}' already exists", file=sys.stderr)
        sys.exit(1)

    templates_dir = Path(args.templates_dir) if args.templates_dir else None
    assets_dir = None

    if templates_dir is None:
        script_path = Path(__file__).resolve()
        skill_dir = script_path.parent.parent
        templates_dir = skill_dir / "templates"
        assets_dir = skill_dir / "assets"

    if not templates_dir.exists():
        print(
            f"Error: Templates directory not found at '{templates_dir}'",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"Creating project: {project_dir}")

    folder_structure = [
        "00-overview",
        "01-requirements",
        "02-planning",
        "03-tracking",
        "04-artifacts",
    ]

    template_files = [
        ("00-overview/PROJECT_CHARTER.md", "PROJECT_CHARTER.md"),
        ("00-overview/DECISION_LOG.md", "DECISION_LOG.md"),
        ("01-requirements/REQUIREMENTS_ANALYSIS.md", "REQUIREMENTS_ANALYSIS.md"),
        ("01-requirements/ASSUMPTIONS_AND_CONSTRAINTS.md", "ASSUMPTIONS_AND_CONSTRAINTS.md"),
        ("01-requirements/SCOPE_STATEMENT.md", "SCOPE_STATEMENT.md"),
        ("02-planning/WORK_BREAKDOWN_STRUCTURE.md", "WORK_BREAKDOWN_STRUCTURE.md"),
        ("02-planning/WORK_LIST.md", "WORK_LIST.md"),
        ("03-tracking/ISSUES_LOG.md", "ISSUES_LOG.md"),
    ]

    asset_files = [("AGENTS.md", "AGENTS.md")]

    for folder in folder_structure:
        (project_dir / folder).mkdir(parents=True, exist_ok=True)

    for target_path, template_file in template_files:
        source_path = templates_dir / template_file
        target = project_dir / target_path

        if not source_path.exists():
            print(
                f"Warning: Template '{template_file}' not found, skipping",
                file=sys.stderr,
            )
            continue

        shutil.copy(source_path, target)

    for target_path, asset_file in asset_files:
        if assets_dir is None:
            continue
        source_path = assets_dir / asset_file
        target = project_dir / target_path

        if not source_path.exists():
            continue

        shutil.copy(source_path, target)

    readme_content = f"""# {project_name}

Personal project managed with the personal-pm framework.

## Getting Started

1. Edit `00-overview/PROJECT_CHARTER.md` to define the project
2. Fill in `01-requirements/REQUIREMENTS_ANALYSIS.md` for what you're building
3. Define scope in `01-requirements/SCOPE_STATEMENT.md`
4. Create a work breakdown structure in `02-planning/WORK_BREAKDOWN_STRUCTURE.md`
5. Derive tasks in `02-planning/WORK_LIST.md`
6. Start tracking progress!

## Project Structure

```
{project_name}/
├── 00-overview/
│   ├── PROJECT_CHARTER.md
│   └── DECISION_LOG.md
├── 01-requirements/
│   ├── REQUIREMENTS_ANALYSIS.md
│   ├── ASSUMPTIONS_AND_CONSTRAINTS.md
│   └── SCOPE_STATEMENT.md
├── 02-planning/
│   ├── WORK_BREAKDOWN_STRUCTURE.md
│   └── WORK_LIST.md
├── 03-tracking/
│   └── ISSUES_LOG.md
├── 04-artifacts/
├── AGENTS.md (optional - for integrations)
└── README.md
```

## Using the personal-pm Skill

Load the skill in OpenCode:

```
/skill personal-pm
```

Then work through the project documents to plan and track your progress.

## Integrations (Optional)

The `AGENTS.md` file can help you set up integrations with other tools like Todoist.
Customize it based on which skills you want to use with this project.

## Last Updated

Created: {datetime.now().strftime("%Y-%m-%d")}
"""

    (project_dir / "README.md").write_text(readme_content)

    print("\nProject structure created:")
    for folder in sorted(folder_structure):
        print(f"  {folder}/")

    print("\nDocument templates initialized:")
    for target_path, _ in sorted(template_files):
        print(f"  {target_path}")

    if assets_dir and (assets_dir / "AGENTS.md").exists():
        print("  AGENTS.md")

    print("\nNext steps:")
    print(f"  1. cd {project_name}")
    print("  2. Edit 00-overview/PROJECT_CHARTER.md")
    print("  3. Work through each document to plan your project")
    print("  4. Review AGENTS.md for integration setup (optional)")


if __name__ == "__main__":
    main()
