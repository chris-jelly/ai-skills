# AI Skills Repository

A collection of OpenCode agent skills for extending AI coding capabilities.

## What are Skills?

Skills are modular, self-contained packages that extend OpenCode's capabilities by providing specialized knowledge, workflows, and tools. Each skill is defined by a `SKILL.md` file with YAML frontmatter and can include bundled resources like scripts, documentation, and templates.

## Repository Structure

```
ai-skills/
├── .opencode/
│   ├── config/
│   │   └── opencode.json       # Skill permissions
│   └── skills/                  # Project-local skills
├── skills/                       # Your skill library
│   └── skill-name/
│       ├── SKILL.md            # Skill definition
│       ├── scripts/            # Optional executable code
│       ├── references/         # Optional documentation
│       └── assets/             # Optional output files
├── scripts/                      # Development tools
│   ├── init_skill.py           # Scaffold new skills
│   ├── validate_skill.py       # Validate SKILL.md files
│   ├── package_skill.py        # Package for distribution
│   ├── skill_sync.py           # Fetch/diff/update from external sources
│   └── skill_install.py        # Install/uninstall to platform directories
├── templates/                    # Skill templates
│   └── basic-skill.md          # Starting template
├── skills.kdl                  # External skill source registry
├── pyproject.toml              # Python tooling config
├── AGENTS.md                   # Project documentation
└── README.md                   # This file
```

## Getting Started

### Prerequisites

- Python 3.14+
- OpenCode installed
- `uv` for Python packaging
- `ruff` for Python formatting

### Installation

1. Clone this repository
2. Install Python dependencies:
   ```bash
   uv sync
   ```

### Creating a New Skill

Use the init script to scaffold a new skill:

```bash
python scripts/init_skill.py my-new-skill --description "What this skill does"
```

This creates:
- `skills/my-new-skill/SKILL.md` - Main skill file
- `skills/my-new-skill/scripts/` - For executable code
- `skills/my-new-skill/references/` - For documentation
- `skills/my-new-skill/assets/` - For output files

### Validating a Skill

Before using or sharing a skill, validate it:

```bash
python scripts/validate_skill.py skills/my-new-skill
```

### Packaging a Skill

Package a skill for distribution:

```bash
python scripts/package_skill.py skills/my-new-skill
```

This creates `my-new-skill-skill.zip`.

## Skill Sync Manager

Manage skills from external sources and deploy them across AI coding platforms.

### Registry: Fetching External Skills

Declare external skill sources in `skills.kdl` at the repo root:

```kdl
source "my-source" {
    repo "https://github.com/org/skills-repo"
    path "skills/"
    ref "main"
    license "MIT"
    attribution "Org Contributors"
    skill "code-review"
    skill "test-gen"
}
```

Fetch skills from all sources:

```bash
uv run python scripts/skill_sync.py fetch
```

Fetch from a specific source:

```bash
uv run python scripts/skill_sync.py fetch --source my-source
```

Compare local skills against upstream:

```bash
uv run python scripts/skill_sync.py diff
uv run python scripts/skill_sync.py diff code-review        # specific skill
uv run python scripts/skill_sync.py diff --latest            # compare against HEAD
```

Update fetched skills to latest upstream:

```bash
uv run python scripts/skill_sync.py update
uv run python scripts/skill_sync.py update --skill code-review
uv run python scripts/skill_sync.py update --force           # overwrite local modifications
```

### Installer: Deploying Skills to Platforms

Install skills to platform global directories (OpenCode: `~/.config/opencode/skills/`, Codex: `~/.agents/skills/`):

```bash
uv run python scripts/skill_install.py install               # all skills, all platforms
uv run python scripts/skill_install.py install todoist        # specific skill
uv run python scripts/skill_install.py install --platform opencode  # specific platform
```

List skills with per-platform install status:

```bash
uv run python scripts/skill_install.py list
```

Uninstall skills:

```bash
uv run python scripts/skill_install.py uninstall todoist
uv run python scripts/skill_install.py uninstall todoist --platform codex
```

Optionally limit which skills are eligible for installation via `skills.kdl`:

```kdl
install {
    skill "code-review"
    skill "todoist"

    platform "codex" {
        skill "code-review"
    }
}
```

## Skill Development Guidelines

### Naming Rules

- 1-64 characters
- Lowercase alphanumeric with single hyphens
- Must match directory name
- Regex: `^[a-z0-9]+(-[a-z0-9]+)*$`

### Description Rules

- 1-1024 characters
- Be specific enough for agents to choose correctly

### Best Practices

1. **Use imperative/infinitive form**: "Create a new file" not "Creates a new file"
2. **Be specific**: Describe exactly what the skill does
3. **Include examples**: Show concrete usage patterns
4. **Bundle resources**: Add scripts, docs, and templates as needed
5. **Test thoroughly**: Verify the skill works in OpenCode

### Required Frontmatter

```yaml
---
name: my-skill
description: What this skill does
---
```

### Optional Frontmatter

```yaml
---
name: my-skill
description: What this skill does
license: MIT
compatibility: opencode
metadata:
  audience: developers
  workflow: web-development
---
```

## Using Skills in OpenCode

### Project-Local Skills

Place skills in `.opencode/skills/<name>/`. OpenCode will discover them automatically.

### Global Skills

Install skills globally in `~/.config/opencode/skills/<name>/` to use across all projects.

### Loading a Skill

In the OpenCode TUI, use the `/skill` command:

```
/skill my-skill
```

Or simply describe what you want to do and OpenCode will suggest relevant skills.

## Skill Permissions

Configure skill permissions in `.opencode/config/opencode.json`:

```json
{
  "permission": {
    "skill": {
      "*": "allow",
      "experimental-*": "ask"
    }
  }
}
```

Permissions:
- `allow`: Skill loads immediately
- `deny`: Skill is hidden
- `ask`: User prompted before loading

## Development Workflow

1. Create skill: `python scripts/init_skill.py my-skill`
2. Edit SKILL.md with your content
3. Add bundled resources (scripts, references, assets)
4. Validate: `python scripts/validate_skill.py skills/my-skill`
5. Format: `ruff format scripts/*.py`
6. Test in OpenCode
7. Package: `python scripts/package_skill.py skills/my-skill`

## Contributing

Contributions welcome! Please:

1. Follow the naming and description rules
2. Validate your skills before submitting
3. Include tests if using bundled scripts
4. Document usage examples
5. License your skills appropriately

## Resources

- [OpenCode Skills Documentation](https://opencode.ai/docs/skills/)
- [Agent Skills Standard](https://github.com/anthropics/skills)
- [Awesome Agent Skills](https://github.com/VoltAgent/awesome-agent-skills)

## License

MIT License - See LICENSE file for details

## Installing skill-creator Globally

The `skill-creator` skill from Anthropic provides guidance for creating skills:

```bash
mkdir -p ~/.config/opencode/skills/skill-creator
cd ~/.config/opencode/skills/skill-creator
# Download SKILL.md from https://github.com/anthropics/skills
```

Then use it in OpenCode:

```
/skill skill-creator
```

Tell it you want to create a skill and it will guide you through the process.
