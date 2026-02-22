## Why

Skills are scattered across multiple repositories (personal, team, open source), but there is no mechanism to reference a subset of skills from an external repo, track upstream changes, diff local modifications, or install selected skills to platform-specific global config directories. Today, sharing skills between repos requires manual copying with no provenance tracking, no license attribution, and no way to pull upstream updates. This repo needs a coherent system that solves the full lifecycle: reference, select, attribute, diff, sync, and install — across multiple AI coding platforms (currently OpenCode for personal use and Codex CLI for work).

## What Changes

- Add a **skill registry manifest** (`skills.kdl`) that declares external skill sources (git repos, specific subdirectories, pinned refs) and which skills to pull from each
- Add **provenance metadata** to tracked skills: source repo, commit SHA, license, attribution notes
- Add a **diff/update workflow** to compare local skill versions against upstream and selectively pull changes
- Add an **install command** that deploys selected skills from this repo to platform-specific global config directories (OpenCode: `~/.config/opencode/skills/`, Codex: `~/.agents/skills/`)

### Approach: Why a thin registry, not git submodules or chezmoi

Three approaches were evaluated:

**Option A: Git submodules** — Mount external skill repos as submodules under `vendor/` or similar.
- Pros: Native git, exact pinning, full repo history available.
- Cons: Submodules are notoriously painful (detached HEAD, forgotten `--recursive` clones, nested `.git` dirs). They pull entire repos when you only want specific skill subdirectories. No built-in way to select a subset of skills from a submodule. Doesn't solve the install-to-platform-dirs problem at all. Forces contributors to understand submodule workflows.

**Option B: Move everything into chezmoi dotfiles** — Make the chezmoi repo the single source of truth, using `.chezmoiexternals` to pull skill archives from GitHub.
- Pros: Single `chezmoi apply` deploys everything. Externals support archive downloads with `stripComponents` for subdirectory extraction. Already manages `~/.claude/settings.json`.
- Cons: Conflates skill *development* (this repo's purpose) with skill *deployment* (chezmoi's purpose). External skill repos would need tagged releases or archive URLs — can't point at a subdirectory of a branch. No diff workflow against upstream. Chezmoi externals refresh on a timer, not on-demand. Makes ai-skills repo dependent on chezmoi for basic skill management. Not portable to machines without chezmoi.

**Option C (Recommended): Thin registry in ai-skills with direct install** — This repo owns a manifest declaring external sources, scripts to fetch/diff/update, and a direct install command that copies skills to platform directories.
- Pros: Self-contained — no external tool dependency for any operation. Supports sparse checkout / subdirectory selection from external repos. Provenance tracking lives in the manifest alongside the skills. Simple `install` command deploys to both OpenCode and Codex. Both platforms use the same SKILL.md format (per the agent skills standard), so no format conversion needed.
- Cons: Must run `install` manually after fetch/update (trivial).

Option C wins because it's self-contained and doesn't couple skill management to dotfile management. A chezmoi bridge could be added later if needed, but the direct install command makes it unnecessary for typical workflows.

## Capabilities

### New Capabilities
- `skill-registry`: KDL-based manifest format (`skills.kdl`) for declaring external skill sources (repos, subdirs, refs, licenses) and which skills to track. Fetch, diff, and update commands for syncing upstream changes into this repo's `skills/` directory.
- `skill-installer`: Command to deploy selected skills from this repo to platform-specific global skill directories (OpenCode: `~/.config/opencode/skills/`, Codex: `~/.agents/skills/`). Supports platform selection via `--platform` flag.

### Modified Capabilities
<!-- No existing specs to modify — openspec/specs/ is currently empty -->

## Impact

- **New files**: `skills.kdl` (registry manifest), new script(s) in `scripts/` for fetch/diff/install operations
- **skills/ directory**: Will gain vendored skills from external sources alongside locally-developed ones, each with provenance metadata (likely a `.source.kdl` or annotation in the skill's SKILL.md frontmatter)
- **Dependencies**: The fetch/diff scripts will use git (sparse checkout or archive download) — no new runtime dependencies beyond git and Python (already available via uv)
- **Existing skills unaffected**: The 5 skills in `skills/` and 10 openspec skills in `.opencode/skills/` are not modified — this is additive
- **License compliance**: Each external skill source in the manifest must declare its license; vendored skills will carry attribution in their provenance metadata
