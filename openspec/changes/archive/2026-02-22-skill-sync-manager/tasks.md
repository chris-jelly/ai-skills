## 1. Project Setup

- [x] 1.1 Add `kdl-py` dependency to `pyproject.toml` via `uv add kdl-py`
- [x] 1.2 Create initial `skills.kdl` manifest at repository root with an example source entry (commented out) and document the format
- [x] 1.3 Add `.source.kdl` to `.gitignore` or verify it should be committed (resolve open question 2 from design — leaning toward committed)

## 2. KDL Manifest Parser

- [x] 2.1 Create `scripts/skill_sync.py` with a `parse_manifest()` function that reads `skills.kdl` and returns structured source data (repo, path, ref, license, attribution, skill list)
- [x] 2.2 Add manifest validation: require `repo` and at least one `skill` per source, default `ref` to `main` and `path` to root
- [x] 2.3 Add error reporting for invalid manifest entries with clear messages indicating which fields are missing

## 3. Fetch Command

- [x] 3.1 Implement GitHub tarball download: resolve ref to SHA via GitHub API, download tarball, extract only listed skill subdirectories
- [x] 3.2 Implement fallback shallow clone with sparse checkout for non-GitHub repos
- [x] 3.3 Implement `GITHUB_TOKEN` env var support for authenticated API requests
- [x] 3.4 Write fetched skills to `skills/<name>/` with full directory contents (SKILL.md, scripts/, references/, assets/)
- [x] 3.5 Generate `.source.kdl` provenance file for each fetched skill (repo, path, ref, sha, license, fetched timestamp)
- [x] 3.6 Skip fetch for skills already at the current pinned SHA (compare `.source.kdl` against resolved ref)
- [x] 3.7 Support `--source <name>` argument to fetch from a specific source only
- [x] 3.8 Handle network failures gracefully: clean up partial writes, report errors, continue with remaining sources
- [x] 3.9 Generate/regenerate `THIRD_PARTY_LICENSES` file at repo root after successful fetch

## 4. Diff Command

- [x] 4.1 Implement diff for fetched skills: re-fetch upstream version to temp dir, run unified diff against local copy
- [x] 4.2 Support `--latest` flag to diff against upstream default branch HEAD instead of pinned ref
- [x] 4.3 Report new upstream SHA when `--latest` detects newer commits
- [x] 4.4 Skip local-only skills (no `.source.kdl`) in diff output
- [x] 4.5 Support diffing a single skill by name argument

## 5. Update Command

- [x] 5.1 Implement update: fetch latest upstream, replace local copy, update `.source.kdl` with new SHA and timestamp
- [x] 5.2 Detect local modifications before update by diffing against pinned ref; warn and require `--force` to proceed
- [x] 5.3 Update `skills.kdl` ref field when a branch ref resolves to a new SHA (leave tag refs unchanged)
- [x] 5.4 Support `--skill <name>` argument to update a single skill
- [x] 5.5 Regenerate `THIRD_PARTY_LICENSES` after successful update

## 6. Platform Registry

- [x] 6.1 Create platform registry in `scripts/skill_install.py` mapping platform names to skill directory paths (opencode: `~/.config/opencode/skills/`, codex: `~/.agents/skills/`)
- [x] 6.2 Implement platform detection: check if platform skill directories or binaries exist to report which platforms are available
- [x] 6.3 Parse optional per-platform install filters from `skills.kdl` manifest (platform-specific `install` blocks override the default list)

## 7. Install / Uninstall / List Commands

- [x] 7.1 Implement `install` subcommand: copy skill directories from `skills/` to all platform skill directories by default, creating target dirs if needed
- [x] 7.2 Support `--platform <name>` flag to limit install to a specific platform
- [x] 7.3 Support installing specific skills by name or all skills when no arguments given
- [x] 7.4 Respect `install` section in `skills.kdl` to filter which skills are eligible, including per-platform overrides
- [x] 7.5 Implement `uninstall` subcommand: remove named skill directories from platform skill directories (all platforms or `--platform`)
- [x] 7.6 Implement `list` subcommand: show all skills in `skills/` with per-platform status columns (installed / not installed / outdated)
- [x] 7.7 Report errors for skill names that don't exist in source

## 8. Testing and Documentation

- [x] 8.1 Test fetch with a real public GitHub repo (e.g., a test skills repo or the opencode community repo)
- [x] 8.2 Test diff and update cycle: fetch, modify locally, diff shows changes, update with --force restores
- [x] 8.3 Test install/uninstall cycle for OpenCode: install to `~/.config/opencode/skills/`, verify discovery, uninstall
- [x] 8.4 Test install/uninstall cycle for Codex: install to `~/.agents/skills/`, verify discovery, uninstall
- [x] 8.5 Test `--platform` flag limits operations to a single platform
- [x] 8.6 Update `README.md` with skill-sync-manager usage documentation
- [x] 8.7 Update `AGENTS.md` with new scripts and workflow description
