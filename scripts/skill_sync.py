#!/usr/bin/env python3
"""Skill registry: fetch, diff, and update skills from external sources.

Usage:
    uv run python scripts/skill_sync.py fetch [--source <name>]
    uv run python scripts/skill_sync.py diff [<skill>] [--latest]
    uv run python scripts/skill_sync.py update [--skill <name>] [--force]
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import kdl

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "skills.kdl"
SKILLS_DIR = REPO_ROOT / "skills"
LICENSES_PATH = REPO_ROOT / "THIRD_PARTY_LICENSES"

GITHUB_HTTPS_RE = re.compile(r"https://github\.com/([^/]+)/([^/.]+?)(?:\.git)?$")
GITHUB_SSH_RE = re.compile(r"git@github\.com:([^/]+)/([^/.]+?)(?:\.git)?$")


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


@dataclass
class SkillSource:
    """A source block from skills.kdl."""

    name: str
    repo: str
    path: str  # subdirectory within repo, default ""
    ref: str  # git ref, default "main"
    license: str
    attribution: str
    skills: list[str] = field(default_factory=list)


@dataclass
class SkillProvenance:
    """Provenance metadata from a .source.kdl file."""

    repo: str
    path: str
    ref: str
    sha: str
    license: str
    fetched: str


# ---------------------------------------------------------------------------
# Manifest parsing (tasks 2.1, 2.2, 2.3)
# ---------------------------------------------------------------------------


def parse_manifest(manifest_path: Path = MANIFEST_PATH) -> list[SkillSource]:
    """Parse skills.kdl and return structured source data.

    Validates:
    - Each source must have 'repo' and at least one 'skill' child
    - Defaults 'ref' to 'main' and 'path' to ''
    """
    if not manifest_path.exists():
        print(f"Error: Manifest not found at {manifest_path}", file=sys.stderr)
        sys.exit(1)

    text = manifest_path.read_text()
    try:
        doc = kdl.parse(text)
    except Exception as e:
        print(f"Error: Failed to parse {manifest_path}: {e}", file=sys.stderr)
        sys.exit(1)

    sources: list[SkillSource] = []
    errors: list[str] = []

    for node in doc.nodes:
        if node.name != "source":
            continue

        if not node.args:
            errors.append("source node missing name argument")
            continue

        source_name = str(node.args[0])
        children = {child.name: child for child in node.nodes if child.name != "skill"}
        skill_nodes = [child for child in node.nodes if child.name == "skill"]

        # Validate required fields
        missing = []
        if "repo" not in children:
            missing.append("repo")
        if not skill_nodes:
            missing.append("at least one 'skill' entry")
        if "license" not in children:
            missing.append("license")

        if missing:
            errors.append(f"source '{source_name}': missing {', '.join(missing)}")
            continue

        repo = str(children["repo"].args[0]) if children["repo"].args else ""
        path_val = (
            str(children["path"].args[0]) if "path" in children and children["path"].args else ""
        )
        ref_val = (
            str(children["ref"].args[0]) if "ref" in children and children["ref"].args else "main"
        )
        license_val = str(children["license"].args[0]) if children["license"].args else ""
        attribution_val = (
            str(children["attribution"].args[0])
            if "attribution" in children and children["attribution"].args
            else ""
        )
        skills = [str(s.args[0]) for s in skill_nodes if s.args]

        if not repo:
            errors.append(f"source '{source_name}': 'repo' is empty")
            continue

        sources.append(
            SkillSource(
                name=source_name,
                repo=repo,
                path=path_val,
                ref=ref_val,
                license=license_val,
                attribution=attribution_val,
                skills=skills,
            )
        )

    if errors:
        print("Manifest validation errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    return sources


# ---------------------------------------------------------------------------
# GitHub helpers (tasks 3.1, 3.3)
# ---------------------------------------------------------------------------


def _parse_github_repo(repo_url: str) -> tuple[str, str] | None:
    """Extract (owner, repo) from a GitHub URL, or None if not GitHub."""
    for pattern in (GITHUB_HTTPS_RE, GITHUB_SSH_RE):
        m = pattern.match(repo_url)
        if m:
            return m.group(1), m.group(2)
    return None


def _github_headers() -> dict[str, str]:
    """Build HTTP headers, including auth if GITHUB_TOKEN is set."""
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "skill-sync"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _github_api_get(url: str) -> dict | list | str:
    """Make an authenticated GET request to the GitHub API."""
    req = urllib.request.Request(url, headers=_github_headers())
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode() if e.fp else ""
        raise RuntimeError(f"GitHub API error {e.code} for {url}: {body}") from e


def _resolve_github_ref(owner: str, repo: str, ref: str) -> str:
    """Resolve a git ref to a commit SHA via GitHub API."""
    url = f"https://api.github.com/repos/{owner}/{repo}/commits/{ref}"
    data = _github_api_get(url)
    return data["sha"]


def _download_github_tarball(owner: str, repo: str, ref: str) -> bytes:
    """Download a tarball for a specific ref from GitHub."""
    url = f"https://api.github.com/repos/{owner}/{repo}/tarball/{ref}"
    req = urllib.request.Request(url, headers=_github_headers())
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Failed to download tarball: {e.code}") from e


def _extract_skills_from_tarball(
    tarball_bytes: bytes, path_prefix: str, skill_names: list[str]
) -> dict[str, Path]:
    """Extract specific skill directories from a tarball to a temp dir.

    Returns a dict mapping skill_name -> temp directory path containing the skill.
    """
    tmpdir = Path(tempfile.mkdtemp(prefix="skill-fetch-"))
    result: dict[str, Path] = {}

    with tarfile.open(fileobj=io.BytesIO(tarball_bytes), mode="r:gz") as tf:
        # GitHub tarballs have a top-level dir like "owner-repo-sha/"
        members = tf.getmembers()
        if not members:
            return result

        # Find the top-level prefix (first component of first member)
        top_prefix = members[0].name.split("/")[0] + "/"

        for skill_name in skill_names:
            # The path within the tarball: top_prefix + path_prefix + skill_name/
            if path_prefix:
                skill_tar_prefix = f"{top_prefix}{path_prefix.rstrip('/')}/{skill_name}/"
            else:
                skill_tar_prefix = f"{top_prefix}{skill_name}/"

            skill_members = [m for m in members if m.name.startswith(skill_tar_prefix)]
            if not skill_members:
                print(f"  Warning: skill '{skill_name}' not found in tarball at {skill_tar_prefix}")
                continue

            # Extract to temp dir, stripping the prefix
            skill_tmpdir = tmpdir / skill_name
            skill_tmpdir.mkdir(parents=True, exist_ok=True)

            for member in skill_members:
                # Get the relative path within the skill directory
                rel_path = member.name[len(skill_tar_prefix) :]
                if not rel_path:
                    continue

                target = skill_tmpdir / rel_path
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                elif member.isfile():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with tf.extractfile(member) as src:
                        if src:
                            target.write_bytes(src.read())

            result[skill_name] = skill_tmpdir

    return result


# ---------------------------------------------------------------------------
# Git fallback (task 3.2)
# ---------------------------------------------------------------------------


def _fetch_via_git_clone(
    repo_url: str, ref: str, path_prefix: str, skill_names: list[str]
) -> tuple[dict[str, Path], str]:
    """Fallback: shallow clone with sparse checkout. Returns (skill_paths, sha)."""
    tmpdir = Path(tempfile.mkdtemp(prefix="skill-clone-"))
    clone_dir = tmpdir / "repo"

    # Shallow clone
    subprocess.run(
        [
            "git",
            "clone",
            "--depth",
            "1",
            "--filter=blob:none",
            "--sparse",
            repo_url,
            str(clone_dir),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    # Set up sparse checkout for skill directories
    sparse_paths = []
    for skill_name in skill_names:
        if path_prefix:
            sparse_paths.append(f"{path_prefix.rstrip('/')}/{skill_name}")
        else:
            sparse_paths.append(skill_name)

    subprocess.run(
        ["git", "sparse-checkout", "set"] + sparse_paths,
        cwd=clone_dir,
        check=True,
        capture_output=True,
        text=True,
    )

    # Checkout the specific ref if not default
    if ref != "main" and ref != "HEAD":
        subprocess.run(
            ["git", "fetch", "origin", ref, "--depth", "1"],
            cwd=clone_dir,
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            ["git", "checkout", "FETCH_HEAD"],
            cwd=clone_dir,
            check=True,
            capture_output=True,
            text=True,
        )

    # Get the SHA
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=clone_dir,
        capture_output=True,
        text=True,
        check=True,
    )
    sha = result.stdout.strip()

    # Collect skill paths
    skill_paths: dict[str, Path] = {}
    for skill_name in skill_names:
        if path_prefix:
            skill_dir = clone_dir / path_prefix.rstrip("/") / skill_name
        else:
            skill_dir = clone_dir / skill_name
        if skill_dir.exists():
            skill_paths[skill_name] = skill_dir
        else:
            print(f"  Warning: skill '{skill_name}' not found in cloned repo")

    return skill_paths, sha


# ---------------------------------------------------------------------------
# Provenance (tasks 3.5, 3.6)
# ---------------------------------------------------------------------------


def _read_provenance(skill_dir: Path) -> SkillProvenance | None:
    """Read .source.kdl from a skill directory."""
    source_file = skill_dir / ".source.kdl"
    if not source_file.exists():
        return None

    try:
        doc = kdl.parse(source_file.read_text())
    except Exception:
        return None

    for node in doc.nodes:
        if node.name == "source":
            children = {child.name: child for child in node.nodes}
            return SkillProvenance(
                repo=str(children["repo"].args[0])
                if "repo" in children and children["repo"].args
                else "",
                path=str(children["path"].args[0])
                if "path" in children and children["path"].args
                else "",
                ref=str(children["ref"].args[0])
                if "ref" in children and children["ref"].args
                else "",
                sha=str(children["sha"].args[0])
                if "sha" in children and children["sha"].args
                else "",
                license=str(children["license"].args[0])
                if "license" in children and children["license"].args
                else "",
                fetched=str(children["fetched"].args[0])
                if "fetched" in children and children["fetched"].args
                else "",
            )
    return None


def _write_provenance(
    skill_dir: Path,
    repo: str,
    path: str,
    ref: str,
    sha: str,
    license_id: str,
) -> None:
    """Write .source.kdl provenance file."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    content = f"""source {{
    repo "{repo}"
    path "{path}"
    ref "{ref}"
    sha "{sha}"
    license "{license_id}"
    fetched "{now}"
}}
"""
    (skill_dir / ".source.kdl").write_text(content)


# ---------------------------------------------------------------------------
# THIRD_PARTY_LICENSES (task 3.9)
# ---------------------------------------------------------------------------


def _generate_licenses(sources: list[SkillSource]) -> None:
    """Generate/regenerate THIRD_PARTY_LICENSES file."""
    if not sources:
        # No external sources, remove the file if it exists
        if LICENSES_PATH.exists():
            LICENSES_PATH.unlink()
        return

    lines = [
        "# Third-Party Licenses",
        "",
        "This file lists licenses for externally-sourced skills.",
        "",
    ]

    for src in sources:
        lines.append(f"## {src.name}")
        lines.append(f"- Repository: {src.repo}")
        lines.append(f"- License: {src.license}")
        if src.attribution:
            lines.append(f"- Attribution: {src.attribution}")
        lines.append(f"- Skills: {', '.join(src.skills)}")
        lines.append("")

    LICENSES_PATH.write_text("\n".join(lines))
    print(f"Generated {LICENSES_PATH}")


# ---------------------------------------------------------------------------
# Fetch command (tasks 3.1-3.9)
# ---------------------------------------------------------------------------


def _fetch_source(source: SkillSource) -> bool:
    """Fetch skills from a single source. Returns True on success."""
    print(f"\nFetching source: {source.name}")
    print(f"  Repo: {source.repo}")
    print(f"  Ref: {source.ref}")
    print(f"  Skills: {', '.join(source.skills)}")

    github_info = _parse_github_repo(source.repo)

    try:
        if github_info:
            owner, repo = github_info
            # Resolve ref to SHA
            sha = _resolve_github_ref(owner, repo, source.ref)
            print(f"  Resolved SHA: {sha[:12]}")

            # Check which skills need fetching
            skills_to_fetch = []
            for skill_name in source.skills:
                local_dir = SKILLS_DIR / skill_name
                prov = _read_provenance(local_dir) if local_dir.exists() else None
                if prov and prov.sha == sha:
                    print(f"  Skill '{skill_name}': up-to-date (SHA {sha[:12]})")
                else:
                    skills_to_fetch.append(skill_name)

            if not skills_to_fetch:
                print("  All skills up-to-date, skipping download")
                return True

            # Download tarball and extract
            print("  Downloading tarball...")
            tarball = _download_github_tarball(owner, repo, source.ref)
            extracted = _extract_skills_from_tarball(tarball, source.path, skills_to_fetch)
        else:
            # Fallback to git clone
            print("  Using git clone fallback (non-GitHub repo)")
            extracted, sha = _fetch_via_git_clone(
                source.repo, source.ref, source.path, source.skills
            )
            # For git clone, also filter out up-to-date skills
            skills_to_fetch = []
            for skill_name in source.skills:
                local_dir = SKILLS_DIR / skill_name
                prov = _read_provenance(local_dir) if local_dir.exists() else None
                if prov and prov.sha == sha:
                    print(f"  Skill '{skill_name}': up-to-date (SHA {sha[:12]})")
                else:
                    skills_to_fetch.append(skill_name)

            if not skills_to_fetch:
                print("  All skills up-to-date, skipping")
                return True

            extracted = {k: v for k, v in extracted.items() if k in skills_to_fetch}

        # Write extracted skills to skills/
        for skill_name, tmp_path in extracted.items():
            target = SKILLS_DIR / skill_name
            # Remove existing content if present
            if target.exists():
                shutil.rmtree(target)
            # Copy from temp
            shutil.copytree(tmp_path, target)
            # Write provenance
            _write_provenance(target, source.repo, source.path, source.ref, sha, source.license)
            print(f"  Fetched: {skill_name}")

        return True

    except Exception as e:
        print(f"  Error fetching source '{source.name}': {e}", file=sys.stderr)
        return False
    finally:
        # Clean up temp dirs
        for tmp_path in extracted.values() if "extracted" in dir() else []:
            parent = tmp_path.parent
            if parent.name != "skills" and str(parent).startswith(tempfile.gettempdir()):
                shutil.rmtree(parent, ignore_errors=True)


def cmd_fetch(args: argparse.Namespace) -> None:
    """Fetch skills from external sources."""
    sources = parse_manifest()

    if not sources:
        print("No sources defined in skills.kdl")
        return

    # Filter to specific source if requested
    if args.source:
        sources = [s for s in sources if s.name == args.source]
        if not sources:
            print(f"Error: source '{args.source}' not found in skills.kdl", file=sys.stderr)
            sys.exit(1)

    SKILLS_DIR.mkdir(parents=True, exist_ok=True)

    success_count = 0
    for source in sources:
        if _fetch_source(source):
            success_count += 1

    # Regenerate licenses file
    all_sources = parse_manifest()
    _generate_licenses(all_sources)

    total = len(sources)
    if success_count == total:
        print(f"\nFetch complete: {success_count}/{total} sources succeeded")
    else:
        print(
            f"\nFetch completed with errors: {success_count}/{total} sources succeeded",
            file=sys.stderr,
        )
        sys.exit(1)


# ---------------------------------------------------------------------------
# Diff command (tasks 4.1-4.5)
# ---------------------------------------------------------------------------


def _fetch_upstream_to_temp(
    source: SkillSource, skill_name: str, ref_override: str | None = None
) -> tuple[Path | None, str]:
    """Fetch a single skill from upstream to a temp dir. Returns (path, sha) or (None, "")."""
    ref = ref_override or source.ref
    github_info = _parse_github_repo(source.repo)

    if github_info:
        owner, repo = github_info
        sha = _resolve_github_ref(owner, repo, ref)
        tarball = _download_github_tarball(owner, repo, ref)
        extracted = _extract_skills_from_tarball(tarball, source.path, [skill_name])
        if skill_name in extracted:
            return extracted[skill_name], sha
        return None, sha
    else:
        extracted, sha = _fetch_via_git_clone(source.repo, ref, source.path, [skill_name])
        if skill_name in extracted:
            return extracted[skill_name], sha
        return None, sha


def _find_source_for_skill(sources: list[SkillSource], skill_name: str) -> SkillSource | None:
    """Find the source that declares a given skill."""
    for source in sources:
        if skill_name in source.skills:
            return source
    return None


def cmd_diff(args: argparse.Namespace) -> None:
    """Compare local skills against upstream."""
    sources = parse_manifest()

    # Build list of skills to diff
    skills_to_diff: list[tuple[str, Path]] = []

    if args.skill:
        # Diff a single skill
        skill_dir = SKILLS_DIR / args.skill
        if not skill_dir.exists():
            print(f"Error: skill '{args.skill}' not found in {SKILLS_DIR}", file=sys.stderr)
            sys.exit(1)
        prov = _read_provenance(skill_dir)
        if not prov:
            print(f"Skill '{args.skill}' is local-only (no .source.kdl), skipping")
            return
        skills_to_diff.append((args.skill, skill_dir))
    else:
        # Diff all fetched skills
        if not SKILLS_DIR.exists():
            print("No skills directory found")
            return
        for skill_dir in sorted(SKILLS_DIR.iterdir()):
            if not skill_dir.is_dir():
                continue
            prov = _read_provenance(skill_dir)
            if prov:
                skills_to_diff.append((skill_dir.name, skill_dir))

    if not skills_to_diff:
        print("No fetched skills to diff")
        return

    for skill_name, skill_dir in skills_to_diff:
        prov = _read_provenance(skill_dir)
        if not prov:
            continue

        # Find the source for this skill
        source = _find_source_for_skill(sources, skill_name)
        if not source:
            # Try to construct a minimal source from provenance
            source = SkillSource(
                name="unknown",
                repo=prov.repo,
                path=prov.path,
                ref=prov.ref,
                license=prov.license,
                attribution="",
                skills=[skill_name],
            )

        print(f"\n--- Diff: {skill_name} ---")

        try:
            ref_to_use = None
            if args.latest:
                # Diff against latest on default branch
                github_info = _parse_github_repo(source.repo)
                if github_info:
                    owner, repo = github_info
                    # Get the default branch
                    repo_info = _github_api_get(f"https://api.github.com/repos/{owner}/{repo}")
                    default_branch = repo_info["default_branch"]
                    ref_to_use = default_branch
                    latest_sha = _resolve_github_ref(owner, repo, default_branch)
                    if latest_sha != prov.sha:
                        print(f"  New upstream SHA: {latest_sha[:12]} (pinned: {prov.sha[:12]})")
                    else:
                        print(f"  Upstream is at same SHA as pinned: {prov.sha[:12]}")
                else:
                    ref_to_use = "HEAD"

            upstream_path, upstream_sha = _fetch_upstream_to_temp(source, skill_name, ref_to_use)
            if not upstream_path:
                print(f"  Could not fetch upstream for {skill_name}")
                continue

            # Run diff between local and upstream, excluding .source.kdl
            result = subprocess.run(
                [
                    "diff",
                    "-ru",
                    "--exclude=.source.kdl",
                    str(upstream_path),
                    str(skill_dir),
                ],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                print("  No differences (clean)")
            elif result.returncode == 1:
                print(result.stdout)
            else:
                print(f"  diff error: {result.stderr}", file=sys.stderr)

        except Exception as e:
            print(f"  Error diffing '{skill_name}': {e}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Update command (tasks 5.1-5.5)
# ---------------------------------------------------------------------------


def _is_tag_ref(owner: str, repo: str, ref: str) -> bool:
    """Check if a ref looks like a tag (starts with v, contains dots, etc.)."""
    # Simple heuristic: if it matches a semver-like pattern or starts with 'v', treat as tag
    return bool(re.match(r"^v?\d+(\.\d+)*", ref))


def _update_manifest_ref(source_name: str, new_sha: str) -> None:
    """Update the ref in skills.kdl for a source (only for branch refs)."""
    # Read the manifest
    text = MANIFEST_PATH.read_text()
    doc = kdl.parse(text)

    for node in doc.nodes:
        if node.name == "source" and node.args and str(node.args[0]) == source_name:
            for child in node.nodes:
                if child.name == "ref":
                    old_ref = str(child.args[0]) if child.args else "main"
                    # Only update branch refs, not tags
                    github_info = _parse_github_repo(
                        str(
                            next(
                                (c.args[0] for c in node.nodes if c.name == "repo" and c.args),
                                "",
                            )
                        )
                    )
                    if github_info and _is_tag_ref(github_info[0], github_info[1], old_ref):
                        return  # Don't update tag refs
                    break

    # For simplicity, we don't rewrite the KDL file here since the ref stays
    # as a branch name (like "main"). The SHA is tracked in .source.kdl provenance.
    # The manifest ref field points to a branch, not a SHA.


def cmd_update(args: argparse.Namespace) -> None:
    """Update fetched skills to latest upstream."""
    sources = parse_manifest()

    # Build list of skills to update
    skills_to_update: list[tuple[str, Path, SkillSource]] = []

    if args.skill:
        skill_dir = SKILLS_DIR / args.skill
        if not skill_dir.exists():
            print(f"Error: skill '{args.skill}' not found", file=sys.stderr)
            sys.exit(1)
        prov = _read_provenance(skill_dir)
        if not prov:
            print(f"Skill '{args.skill}' is local-only, cannot update")
            return
        source = _find_source_for_skill(sources, args.skill)
        if not source:
            print(f"Error: skill '{args.skill}' not found in any source", file=sys.stderr)
            sys.exit(1)
        skills_to_update.append((args.skill, skill_dir, source))
    else:
        # Update all fetched skills
        for source in sources:
            for skill_name in source.skills:
                skill_dir = SKILLS_DIR / skill_name
                if skill_dir.exists() and _read_provenance(skill_dir):
                    skills_to_update.append((skill_name, skill_dir, source))

    if not skills_to_update:
        print("No fetched skills to update")
        return

    updated = 0
    for skill_name, skill_dir, source in skills_to_update:
        print(f"\nUpdating: {skill_name}")
        prov = _read_provenance(skill_dir)
        if not prov:
            continue

        try:
            # Check for local modifications by diffing against pinned ref
            upstream_pinned, _ = _fetch_upstream_to_temp(source, skill_name)

            if upstream_pinned:
                diff_result = subprocess.run(
                    [
                        "diff",
                        "-ru",
                        "--exclude=.source.kdl",
                        str(upstream_pinned),
                        str(skill_dir),
                    ],
                    capture_output=True,
                    text=True,
                )

                if diff_result.returncode == 1 and not args.force:
                    print(f"  Local modifications detected in '{skill_name}':")
                    print(diff_result.stdout)
                    print("  Use --force to overwrite local changes")
                    continue

            # Fetch latest upstream
            upstream_latest, new_sha = _fetch_upstream_to_temp(source, skill_name)
            if not upstream_latest:
                print(f"  Could not fetch upstream for {skill_name}")
                continue

            if new_sha == prov.sha:
                print(f"  Already at latest SHA ({new_sha[:12]})")
                continue

            # Replace local copy
            if skill_dir.exists():
                shutil.rmtree(skill_dir)
            shutil.copytree(upstream_latest, skill_dir)

            # Update provenance
            _write_provenance(
                skill_dir, source.repo, source.path, source.ref, new_sha, source.license
            )

            # Update manifest ref if it was a branch ref
            _update_manifest_ref(source.name, new_sha)

            print(f"  Updated: {prov.sha[:12]} -> {new_sha[:12]}")
            updated += 1

        except Exception as e:
            print(f"  Error updating '{skill_name}': {e}", file=sys.stderr)

    # Regenerate licenses
    all_sources = parse_manifest()
    _generate_licenses(all_sources)

    print(f"\nUpdate complete: {updated} skill(s) updated")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Skill registry: fetch, diff, and update skills from external sources"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # fetch
    fetch_parser = subparsers.add_parser("fetch", help="Fetch skills from external sources")
    fetch_parser.add_argument("--source", help="Fetch from a specific source only")

    # diff
    diff_parser = subparsers.add_parser("diff", help="Compare local skills against upstream")
    diff_parser.add_argument("skill", nargs="?", help="Diff a specific skill by name")
    diff_parser.add_argument(
        "--latest", action="store_true", help="Diff against upstream HEAD instead of pinned ref"
    )

    # update
    update_parser = subparsers.add_parser("update", help="Update fetched skills to latest")
    update_parser.add_argument("--skill", help="Update a specific skill only")
    update_parser.add_argument("--force", action="store_true", help="Overwrite local modifications")

    args = parser.parse_args()

    if args.command == "fetch":
        cmd_fetch(args)
    elif args.command == "diff":
        cmd_diff(args)
    elif args.command == "update":
        cmd_update(args)


if __name__ == "__main__":
    main()
