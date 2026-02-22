## Context

The ai-skills repository serves a dual purpose: it's a skill development workspace (the `skills/` library with 5 skills) and a project that uses OpenSpec for its own change management (the `.opencode/skills/` directory with 10 operational skills). Skills developed here need to be installed to global skill directories for two platforms — OpenCode (personal use) and Codex CLI (work use) — and skills from external repos (team collections, open source) need to be pulled in selectively.

Both platforms follow the agent skills standard (SKILL.md with YAML frontmatter), so the same skill content works for both. The only difference is where they discover global skills:
- **OpenCode**: `~/.config/opencode/skills/<name>/SKILL.md`
- **Codex CLI**: `~/.agents/skills/<name>/SKILL.md` (user scope)

Current state:
- `skills/` contains 5 locally-developed skills (blog-post-reviewer, personal-pm, prd, ralph, todoist)
- `.opencode/skills/` contains 10 openspec workflow skills (auto-discovered for this project only)
- `~/.config/opencode/skills/` does not exist — no global OpenCode skills installed
- `~/.agents/skills/` does not exist — no global Codex skills installed
- Python tooling uses uv + ruff; existing scripts in `scripts/` handle skill scaffolding, validation, and packaging
- No KDL parser exists in the project yet

Constraints:
- Python 3.14+ (per pyproject.toml), scripts use uv for execution
- External repos may have different structures (skills at root, in subdirectories, mixed with non-skill content)
- Must not disturb existing skills or the openspec workflow

## Goals / Non-Goals

**Goals:**
- Define a KDL manifest format for declaring external skill sources with selective skill picking
- Implement fetch, diff, update commands as Python scripts in `scripts/`
- Implement install/uninstall/list commands for deploying to both OpenCode (`~/.config/opencode/skills/`) and Codex (`~/.agents/skills/`) global skill directories
- Record provenance metadata (`.source.kdl`) for every externally-fetched skill
- Generate `THIRD_PARTY_LICENSES` for license compliance

**Non-Goals:**
- Package registry or skill discovery service — this is file-based, not a package manager
- Conflict resolution for skill name collisions across sources — first-declared wins, user resolves manually
- Versioning or semver for skills — we pin to git refs, not version numbers
- Modifying the `.opencode/skills/` directory (project-local skills) — only `skills/` and global config are in scope
- Supporting platforms beyond OpenCode and Codex — others can be added later via the platform registry
- Supporting non-git sources (HTTP archives, npm packages, etc.) — git-only for now

## Decisions

### Decision 1: KDL manifest format (`skills.kdl`)

The manifest uses KDL (https://kdl.dev) as the configuration language. KDL was chosen over YAML (user preference — cleaner syntax, typed values, no indentation ambiguity) and TOML (deeply nested structures are awkward in TOML).

**Format:**

```kdl
// External skill sources
source "opencode-community" {
    repo "https://github.com/opencode-ai/community-skills"
    path "skills/"
    ref "main"
    license "MIT"
    attribution "OpenCode Community Contributors"
    skill "code-review"
    skill "test-gen"
    skill "doc-writer"
}

source "company-skills" {
    repo "git@github.com:acme/ai-skills.git"
    path "shared/skills/"
    ref "v2.1.0"
    license "Proprietary"
    attribution "Acme Corp"
    skill "api-reviewer"
}

// Optional: limit which skills get installed to global config
install {
    skill "code-review"
    skill "todoist"
    skill "blog-post-reviewer"
}
```

Each `source` block is identified by name. `repo` and at least one `skill` child are required. `path` defaults to repo root, `ref` defaults to `main`.

**Alternative considered**: A flat list of `(repo, skill)` tuples. Rejected because grouping by source is natural — you typically pull multiple skills from one repo, sharing the same license and ref.

**KDL parsing**: Use the `kdl-py` package (https://github.com/tabatkins/kdlpy), installable via `uv add kdl-py`. This is the reference Python implementation of the KDL spec.

### Decision 2: Git sparse checkout for fetching

Fetching uses `git archive` with `--remote` or, for GitHub/GitLab repos that don't support `git archive --remote`, falls back to the GitHub/GitLab archive API with path filtering.

**Primary strategy**: For each source, download a tarball of the specific ref and extract only the subdirectories matching the listed skills. This avoids cloning entire repos.

```
GET https://api.github.com/repos/{owner}/{repo}/tarball/{ref}
```

Then extract only `{path}/{skill-name}/` from the tarball.

**Fallback strategy**: If tarball extraction is insufficient (e.g., self-hosted git without API), perform a shallow clone with sparse checkout:

```bash
git clone --depth 1 --filter=blob:none --sparse <repo> /tmp/skill-fetch-<hash>
git sparse-checkout set <path>/<skill-1> <path>/<skill-2>
git checkout <ref>
```

**Alternative considered**: Full `git clone` — rejected because external repos may be large and we only need specific subdirectories. Git submodules were rejected in the proposal for similar reasons.

### Decision 3: Provenance stored as `.source.kdl` per skill

Each fetched skill gets a `.source.kdl` file:

```kdl
source {
    repo "https://github.com/opencode-ai/community-skills"
    path "skills/"
    ref "main"
    sha "abc123def456"
    license "MIT"
    fetched "2026-02-22T10:30:00Z"
}
```

This file is the marker that distinguishes fetched skills from local skills. Commands like `diff` and `update` use it to know where to look upstream.

**Alternative considered**: A central provenance database (e.g., a `.skill-lock.kdl` at the root). Rejected because per-skill files are self-contained — you can move or delete a skill directory and provenance travels with it. Also easier to inspect when browsing the skills directory.

### Decision 4: CLI implemented as Python scripts under `scripts/`

All commands are Python scripts following the existing pattern:

| Script | Commands |
|---|---|
| `scripts/skill_sync.py` | `fetch`, `diff`, `update` (registry operations) |
| `scripts/skill_install.py` | `install`, `uninstall`, `list` (deployment operations) |

Run via `uv run python scripts/skill_sync.py fetch` etc. This matches the existing `scripts/init_skill.py`, `scripts/validate_skill.py`, `scripts/package_skill.py` pattern.

**Alternative considered**: A single `scripts/skill_manager.py` with subcommands. Rejected because the two concerns (registry, install) are independent — you may use install without fetch. Separate scripts are clearer.

### Decision 5: Platform registry for multi-platform install

The installer uses a simple platform registry — a dict mapping platform names to their global skill directory paths:

```python
PLATFORMS = {
    "opencode": Path.home() / ".config" / "opencode" / "skills",
    "codex": Path.home() / ".agents" / "skills",
}
```

Both platforms use the same skill format (SKILL.md + optional scripts/, references/, assets/ per the agent skills standard at agentskills.io), so no format conversion is needed. The `install` command defaults to deploying to all platforms; `--platform <name>` limits to one.

The manifest can optionally declare per-platform install filters:

```kdl
install {
    skill "code-review"
    skill "todoist"

    // Platform-specific overrides
    platform "codex" {
        skill "code-review"  // codex only gets code-review
    }
}
```

If a `platform` block exists inside `install`, it overrides the default list for that platform. This supports the use case where work (codex) and personal (opencode) need different skill sets.

**Alternative considered**: Separate install config files per platform. Rejected because a single manifest with optional overrides is simpler and keeps all configuration in one place.

Codex also supports `agents/openai.yaml` for UI metadata alongside SKILL.md. This is Codex-specific and optional — the installer copies it if present but does not generate it.

### Decision 6: Diff uses git to compare, not file-level hashing

The `diff` command re-fetches the upstream version to a temp directory and runs `diff -ru` between the local skill dir and the upstream version. This gives standard unified diff output that users are familiar with.

For `--latest`, it resolves the default branch HEAD rather than the pinned ref.

**Alternative considered**: Store file hashes in `.source.kdl` and compare against local hashes. Rejected because it only detects *that* files changed, not *what* changed — the unified diff is far more useful.

## Risks / Trade-offs

**[GitHub API rate limits]** → Tarball downloads count against API rate limits for unauthenticated requests (60/hr). Mitigation: Support `GITHUB_TOKEN` env var for authenticated requests (5000/hr). For private repos this is required anyway.

**[KDL ecosystem maturity]** → `kdl-py` is less widely used than YAML/TOML parsers. Mitigation: KDL spec is stable (v2), the Python library is maintained by a spec author, and the manifest files are simple enough that a fallback parser could be written if needed.

**[Skill name collisions across sources]** → Two sources could declare a skill with the same name. Mitigation: First source in `skills.kdl` wins; the fetch command warns about collisions. Non-goal to auto-resolve — user should rename or restructure.

## Open Questions

1. **Should the install section in `skills.kdl` also support exclude patterns?** Current design is include-only. Exclude might be useful for "install everything except X" workflows.

2. **Should `.source.kdl` be gitignored or committed?** Committing means provenance is shared with collaborators. Gitignoring means each user tracks their own fetch state. Leaning toward committing since license compliance benefits from shared provenance.

3. **Should per-platform install filters default to the global list or to empty?** Current design: if a platform-specific block exists, it fully overrides the default. Alternative: platform blocks could extend/exclude from the default list.
