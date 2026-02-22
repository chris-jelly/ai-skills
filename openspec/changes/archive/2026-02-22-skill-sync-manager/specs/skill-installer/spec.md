## ADDED Requirements

### Requirement: Platform registry defines supported platforms and their skill paths
The system SHALL maintain a platform registry mapping platform names to their global skill directories. The initial supported platforms SHALL be:
- `opencode`: `~/.config/opencode/skills/`
- `codex`: `~/.agents/skills/`

Both platforms use the same skill format (SKILL.md with YAML frontmatter per the agent skills standard), so the same skill content SHALL be installable to either platform without modification.

#### Scenario: Platform registry resolves paths
- **WHEN** the system looks up platform "opencode"
- **THEN** it resolves the skills directory to `~/.config/opencode/skills/`

#### Scenario: Platform registry resolves codex
- **WHEN** the system looks up platform "codex"
- **THEN** it resolves the skills directory to `~/.agents/skills/`

#### Scenario: Unknown platform requested
- **WHEN** a user specifies an unrecognized platform name
- **THEN** the system reports an error listing the valid platform names

### Requirement: Install command deploys skills to platform skill directories
The system SHALL provide an `install` command that copies selected skills from this repo's `skills/` directory to platform global skill directories. Each installed skill SHALL be a complete copy of the skill directory (SKILL.md plus any scripts/, references/, assets/ subdirectories). By default, the install command SHALL target all supported platforms. The `--platform` flag SHALL limit installation to a specific platform.

#### Scenario: Install to all platforms
- **WHEN** a user runs the install command with no `--platform` flag
- **THEN** the system copies skills to both `~/.config/opencode/skills/` and `~/.agents/skills/`, creating target directories if they do not exist

#### Scenario: Install to specific platform
- **WHEN** a user runs the install command with `--platform opencode`
- **THEN** the system copies skills only to `~/.config/opencode/skills/`, not touching other platform directories

#### Scenario: Install specific skills
- **WHEN** a user runs the install command with one or more skill names
- **THEN** only the named skills are copied, leaving other installed skills untouched

#### Scenario: Install overwrites existing skill
- **WHEN** a skill already exists at the target platform's skills directory
- **THEN** the system replaces it with the version from this repo's `skills/` directory

#### Scenario: Skill does not exist in source
- **WHEN** a user requests installation of a skill name that does not exist in `skills/`
- **THEN** the system reports an error listing the invalid skill name and does not modify the target directory

### Requirement: Uninstall command removes skills from platform skill directories
The system SHALL provide an `uninstall` command that removes specified skills from platform skill directories. The `--platform` flag SHALL limit uninstallation to a specific platform. Without `--platform`, the command SHALL target all supported platforms.

#### Scenario: Uninstall specific skills from all platforms
- **WHEN** a user runs the uninstall command with one or more skill names and no `--platform` flag
- **THEN** the system removes those skill directories from all supported platform skill directories

#### Scenario: Uninstall from specific platform
- **WHEN** a user runs the uninstall command with `--platform codex` and a skill name
- **THEN** the system removes that skill only from `~/.agents/skills/`, leaving other platforms untouched

#### Scenario: Uninstall skill that is not installed
- **WHEN** a user requests uninstall of a skill that does not exist in a platform's skill directory
- **THEN** the system reports a warning but does not fail

### Requirement: List command shows installed vs available skills per platform
The system SHALL provide a `list` command that shows all skills in `skills/` alongside their installation status per platform. A skill is outdated when the installed version differs from the source version.

#### Scenario: Mixed installation state across platforms
- **WHEN** `skills/` contains 5 skills, 3 are installed in opencode, and 2 are installed in codex
- **THEN** the list command shows all 5 skills with per-platform status columns

#### Scenario: Installed skill is outdated
- **WHEN** a skill was installed previously but the version in `skills/` has been updated since
- **THEN** the list command shows that skill with status "outdated" for the affected platform(s)

### Requirement: Install respects a selection filter from the manifest
The system SHALL support an `install` section in `skills.kdl` that declares which skills (local and fetched) should be deployed to the global config. If no install section is present, all skills in `skills/` are eligible for installation. The install section MAY include per-platform overrides.

#### Scenario: Install section limits deployment
- **WHEN** `skills.kdl` contains an `install` section listing only `["code-review", "todoist"]`
- **THEN** the install command only deploys those two skills, even if `skills/` contains additional skills

#### Scenario: Per-platform install filter
- **WHEN** `skills.kdl` contains platform-specific install sections (e.g., codex gets `["code-review"]`, opencode gets `["code-review", "todoist"]`)
- **THEN** the install command respects the per-platform filter when deploying

#### Scenario: No install section defaults to all
- **WHEN** `skills.kdl` has no `install` section
- **THEN** the install command deploys all skills from `skills/` to all platforms
