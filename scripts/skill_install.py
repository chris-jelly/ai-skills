#!/usr/bin/env python3
"""Skill installer: install, uninstall, and list skills across platforms.

Usage:
    uv run python scripts/skill_install.py install [skill ...] [--platform <name>]
    uv run python scripts/skill_install.py uninstall <skill> [skill ...] [--platform <name>]
    uv run python scripts/skill_install.py list
"""

from __future__ import annotations

import argparse
import filecmp
import shutil
import sys
from pathlib import Path

import kdl

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "skills.kdl"
SKILLS_DIR = REPO_ROOT / "skills"

# Platform registry (task 6.1)
PLATFORMS: dict[str, Path] = {
    "opencode": Path.home() / ".config" / "opencode" / "skills",
    "codex": Path.home() / ".agents" / "skills",
}


# ---------------------------------------------------------------------------
# Platform detection (task 6.2)
# ---------------------------------------------------------------------------


def _detect_platforms() -> dict[str, bool]:
    """Check which platforms are available (directory or binary exists)."""
    result: dict[str, bool] = {}
    for name, path in PLATFORMS.items():
        # Check if the platform skills directory exists, or if the binary is available
        if path.exists():
            result[name] = True
        else:
            # Check for platform binaries
            binary_check = shutil.which(name)
            result[name] = binary_check is not None
    return result


# ---------------------------------------------------------------------------
# Install filter parsing (tasks 6.3, 7.4)
# ---------------------------------------------------------------------------


def _parse_install_filters() -> tuple[list[str] | None, dict[str, list[str]]]:
    """Parse the install section from skills.kdl.

    Returns:
        (default_skills, platform_overrides)
        - default_skills: list of skill names in the default install list, or None if no install section
        - platform_overrides: dict mapping platform name to skill list (overrides default for that platform)
    """
    if not MANIFEST_PATH.exists():
        return None, {}

    try:
        doc = kdl.parse(MANIFEST_PATH.read_text())
    except Exception:
        return None, {}

    for node in doc.nodes:
        if node.name == "install":
            default_skills: list[str] = []
            platform_overrides: dict[str, list[str]] = {}

            for child in node.nodes:
                if child.name == "skill" and child.args:
                    default_skills.append(str(child.args[0]))
                elif child.name == "platform" and child.args:
                    platform_name = str(child.args[0])
                    platform_skills = [
                        str(s.args[0]) for s in child.nodes if s.name == "skill" and s.args
                    ]
                    platform_overrides[platform_name] = platform_skills

            return default_skills, platform_overrides

    return None, {}


def _get_eligible_skills(platform: str | None = None) -> list[str]:
    """Get the list of skills eligible for installation.

    If platform is given, applies per-platform overrides.
    If no install section exists, returns all skills in skills/.
    """
    default_skills, platform_overrides = _parse_install_filters()

    if default_skills is None:
        # No install section — all skills are eligible
        if not SKILLS_DIR.exists():
            return []
        return sorted(d.name for d in SKILLS_DIR.iterdir() if d.is_dir())

    if platform and platform in platform_overrides:
        return platform_overrides[platform]

    return default_skills


# ---------------------------------------------------------------------------
# Comparison helpers
# ---------------------------------------------------------------------------


def _dirs_differ(dir1: Path, dir2: Path) -> bool:
    """Check if two directories differ (shallow comparison)."""
    if not dir1.exists() or not dir2.exists():
        return True

    cmp = filecmp.dircmp(dir1, dir2)
    if cmp.left_only or cmp.right_only or cmp.diff_files:
        return True

    # Check subdirectories recursively
    for subdir in cmp.common_dirs:
        if _dirs_differ(dir1 / subdir, dir2 / subdir):
            return True

    return False


# ---------------------------------------------------------------------------
# Install command (tasks 7.1-7.4)
# ---------------------------------------------------------------------------


def cmd_install(args: argparse.Namespace) -> None:
    """Install skills to platform skill directories."""
    # Determine target platforms
    if args.platform:
        if args.platform not in PLATFORMS:
            print(
                f"Error: unknown platform '{args.platform}'. Valid platforms: {', '.join(PLATFORMS)}",
                file=sys.stderr,
            )
            sys.exit(1)
        target_platforms = {args.platform: PLATFORMS[args.platform]}
    else:
        target_platforms = PLATFORMS

    # Determine which skills to install
    if args.skills:
        # Validate that requested skills exist
        for skill_name in args.skills:
            if not (SKILLS_DIR / skill_name).is_dir():
                print(
                    f"Error: skill '{skill_name}' not found in {SKILLS_DIR}",
                    file=sys.stderr,
                )
                sys.exit(1)
        skills_to_install = args.skills
    else:
        # Install all eligible skills (respecting install filters)
        # When installing to specific platform, use that platform's filter
        if args.platform:
            skills_to_install = _get_eligible_skills(args.platform)
        else:
            skills_to_install = _get_eligible_skills()

    if not skills_to_install:
        print("No skills to install")
        return

    installed_count = 0
    for platform_name, platform_dir in target_platforms.items():
        # Apply per-platform filter if installing by eligibility (not explicit names)
        if not args.skills:
            platform_skills = _get_eligible_skills(platform_name)
            # Intersect with the overall list
            effective = [s for s in skills_to_install if s in platform_skills]
        else:
            effective = skills_to_install

        for skill_name in effective:
            source = SKILLS_DIR / skill_name
            if not source.is_dir():
                print(f"  Warning: skill '{skill_name}' not found in {SKILLS_DIR}, skipping")
                continue

            target = platform_dir / skill_name
            target.parent.mkdir(parents=True, exist_ok=True)

            # Remove existing and copy fresh
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source, target)
            print(f"  Installed: {skill_name} -> {platform_name} ({target})")
            installed_count += 1

    print(f"\nInstalled {installed_count} skill(s)")


# ---------------------------------------------------------------------------
# Uninstall command (task 7.5)
# ---------------------------------------------------------------------------


def cmd_uninstall(args: argparse.Namespace) -> None:
    """Remove skills from platform skill directories."""
    if not args.skills:
        print("Error: specify at least one skill to uninstall", file=sys.stderr)
        sys.exit(1)

    # Determine target platforms
    if args.platform:
        if args.platform not in PLATFORMS:
            print(
                f"Error: unknown platform '{args.platform}'. Valid platforms: {', '.join(PLATFORMS)}",
                file=sys.stderr,
            )
            sys.exit(1)
        target_platforms = {args.platform: PLATFORMS[args.platform]}
    else:
        target_platforms = PLATFORMS

    removed_count = 0
    for platform_name, platform_dir in target_platforms.items():
        for skill_name in args.skills:
            target = platform_dir / skill_name
            if target.exists():
                shutil.rmtree(target)
                print(f"  Uninstalled: {skill_name} from {platform_name} ({target})")
                removed_count += 1
            else:
                print(f"  Warning: {skill_name} not installed in {platform_name}")

    print(f"\nUninstalled {removed_count} skill(s)")


# ---------------------------------------------------------------------------
# List command (tasks 7.6, 7.7)
# ---------------------------------------------------------------------------


def cmd_list(args: argparse.Namespace) -> None:
    """Show all skills with per-platform installation status."""
    if not SKILLS_DIR.exists():
        print("No skills directory found")
        return

    skill_dirs = sorted(d for d in SKILLS_DIR.iterdir() if d.is_dir())
    if not skill_dirs:
        print("No skills found in skills/")
        return

    # Detect available platforms
    available = _detect_platforms()

    # Get eligible skills per platform
    eligible: dict[str, list[str]] = {}
    for platform_name in PLATFORMS:
        eligible[platform_name] = _get_eligible_skills(platform_name)

    # Header
    platform_names = list(PLATFORMS.keys())
    header = f"{'Skill':<30}"
    for pn in platform_names:
        status_indicator = " *" if available.get(pn) else ""
        header += f"  {pn + status_indicator:<20}"
    print(header)
    print("-" * len(header))

    for skill_dir in skill_dirs:
        skill_name = skill_dir.name
        row = f"{skill_name:<30}"

        for platform_name in platform_names:
            platform_dir = PLATFORMS[platform_name]
            installed_path = platform_dir / skill_name

            if not installed_path.exists():
                status = "not installed"
            elif _dirs_differ(skill_dir, installed_path):
                status = "outdated"
            else:
                status = "installed"

            # Check eligibility
            is_eligible = skill_name in eligible.get(platform_name, [])
            if not is_eligible:
                status += " (excluded)"

            row += f"  {status:<20}"

        print(row)

    print()
    print("* = platform detected")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Skill installer: install, uninstall, and list skills across platforms"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # install
    install_parser = subparsers.add_parser("install", help="Install skills to platform directories")
    install_parser.add_argument(
        "skills", nargs="*", help="Skill names to install (default: all eligible)"
    )
    install_parser.add_argument("--platform", help="Limit to a specific platform")

    # uninstall
    uninstall_parser = subparsers.add_parser(
        "uninstall", help="Remove skills from platform directories"
    )
    uninstall_parser.add_argument("skills", nargs="*", help="Skill names to uninstall")
    uninstall_parser.add_argument("--platform", help="Limit to a specific platform")

    # list
    subparsers.add_parser("list", help="Show skills with per-platform status")

    args = parser.parse_args()

    if args.command == "install":
        cmd_install(args)
    elif args.command == "uninstall":
        cmd_uninstall(args)
    elif args.command == "list":
        cmd_list(args)


if __name__ == "__main__":
    main()
