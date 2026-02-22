## ADDED Requirements

### Requirement: KDL manifest file declares external skill sources
The system SHALL use a `skills.kdl` file at the repository root to declare external skill sources. Each source entry SHALL specify a git repository URL, an optional subdirectory path within that repo, a git ref (branch, tag, or commit SHA), and a list of skill names to pull from that source. Each source entry SHALL also declare a license identifier and optional attribution text.

#### Scenario: Minimal source declaration
- **WHEN** a user adds a source node to `skills.kdl` with a repo URL and at least one skill name
- **THEN** the system accepts the manifest as valid, defaulting ref to `main` and subdirectory to the repo root

#### Scenario: Fully specified source with pinned ref
- **WHEN** a user declares a source with repo, subdirectory `skills/`, ref `v2.1.0`, license `MIT`, and skills `["code-review", "test-gen"]`
- **THEN** the system records all fields and uses the pinned ref for fetch operations

#### Scenario: Missing required fields
- **WHEN** a source node omits the repo URL or has zero skill names
- **THEN** the system SHALL reject the manifest with a clear error indicating which fields are missing

### Requirement: Provenance metadata is recorded for each fetched skill
The system SHALL record provenance metadata for each skill fetched from an external source. Provenance SHALL include: source repo URL, git ref used, commit SHA at time of fetch, subdirectory path, license identifier, and fetch timestamp. Provenance SHALL be stored in a `.source.kdl` file within each fetched skill's directory.

#### Scenario: Provenance file created on first fetch
- **WHEN** a skill is fetched from an external source for the first time
- **THEN** a `.source.kdl` file is created in the skill's directory under `skills/<name>/` containing repo URL, ref, resolved commit SHA, subdirectory, license, and ISO 8601 timestamp

#### Scenario: Provenance file updated on subsequent fetch
- **WHEN** a skill is re-fetched (updated) from the same source
- **THEN** the `.source.kdl` file is updated with the new commit SHA and timestamp, preserving the source repo URL and license

### Requirement: Fetch command downloads selected skills from external sources
The system SHALL provide a `fetch` command that reads `skills.kdl`, resolves each source's git ref to a commit SHA, and downloads only the specified skill directories into this repo's `skills/` directory. The fetch SHALL use git sparse checkout or archive extraction to avoid cloning entire repositories.

#### Scenario: Fetch all sources
- **WHEN** a user runs the fetch command with no arguments
- **THEN** the system processes every source in `skills.kdl` and downloads all listed skills that are not already present at the current pinned ref

#### Scenario: Fetch a specific source
- **WHEN** a user runs the fetch command with a source name argument
- **THEN** the system processes only that source entry, skipping all others

#### Scenario: Skill already exists at current ref
- **WHEN** a listed skill already exists locally and its `.source.kdl` shows the same commit SHA as the remote ref resolves to
- **THEN** the system skips that skill and reports it as up-to-date

#### Scenario: Network failure during fetch
- **WHEN** a git operation fails due to network issues
- **THEN** the system reports the error, does not leave partially-written skill directories, and continues processing remaining sources

### Requirement: Diff command compares local skills against upstream
The system SHALL provide a `diff` command that compares each fetched skill's local content against the upstream version at the pinned ref (or optionally at a different ref). The diff output SHALL use standard unified diff format.

#### Scenario: No local modifications
- **WHEN** a user runs diff and the local skill content matches the upstream at the pinned ref
- **THEN** the system reports the skill as clean with no diff output

#### Scenario: Local modifications exist
- **WHEN** a user has modified a fetched skill locally (files differ from upstream at pinned ref)
- **THEN** the system displays a unified diff showing local changes relative to upstream

#### Scenario: Upstream has newer commits
- **WHEN** a user runs diff with `--latest` flag and the upstream default branch has commits newer than the pinned ref
- **THEN** the system displays a diff between the local version and the upstream latest, and reports the new commit SHA

### Requirement: Update command pulls upstream changes into local skills
The system SHALL provide an `update` command that fetches the latest version of skills from their upstream source and replaces the local copy. The update SHALL also update the pinned ref and provenance metadata.

#### Scenario: Clean update with no local modifications
- **WHEN** a user runs update and the local skill has no modifications relative to its pinned ref
- **THEN** the system replaces the local skill content with the upstream latest, updates `.source.kdl` with the new SHA and timestamp, and updates the ref in `skills.kdl` if it was a branch ref

#### Scenario: Update with local modifications
- **WHEN** a user runs update and the local skill has been modified
- **THEN** the system SHALL warn the user about local modifications, display the diff, and require a `--force` flag to proceed (overwriting local changes)

#### Scenario: Update a specific skill
- **WHEN** a user runs update with a skill name argument
- **THEN** only that skill is updated, leaving all others untouched

### Requirement: Manifest supports local-only skills without a source
The system SHALL allow skills in `skills/` that have no entry in `skills.kdl` and no `.source.kdl` file. These are locally-developed skills and SHALL be ignored by fetch, diff, and update commands.

#### Scenario: Local skill coexists with fetched skills
- **WHEN** `skills/` contains both locally-developed skills (no `.source.kdl`) and fetched skills (with `.source.kdl`)
- **THEN** fetch, diff, and update commands operate only on fetched skills, leaving local skills untouched

### Requirement: License information is surfaced in a standard location
The system SHALL generate or maintain a `THIRD_PARTY_LICENSES` file at the repository root listing all external skill sources, their licenses, and attribution text. This file SHALL be regenerated on each fetch or update operation.

#### Scenario: Licenses file generated after fetch
- **WHEN** a fetch or update completes successfully
- **THEN** the `THIRD_PARTY_LICENSES` file is regenerated listing each external source's repo URL, license identifier, and attribution text from `skills.kdl`
