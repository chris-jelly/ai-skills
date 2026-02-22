# AI Skills Repository

This repository houses a collection of OpenCode agent skills for extending AI coding capabilities.

## Project Overview

This is a skill development repository for creating, testing, and distributing OpenCode agent skills.

## Project Structure

```
ai-skills/
├── .opencode/                 # OpenCode configuration
│   ├── config/
│   │   └── opencode.json     # Skill permissions
│   └── skills/                # Project-local skills
├── skills/                    # Main skill library
│   └── <skill-name>/          # Individual skill directories
│       ├── SKILL.md          # Skill definition (required)
│       ├── scripts/          # Optional: executable code
│       ├── references/       # Optional: documentation
│       └── assets/           # Optional: templates, images, etc.
├── scripts/                   # Development tooling
│   ├── init_skill.py        # Scaffold new skills
│   ├── validate_skill.py    # Validate SKILL.md files
│   ├── package_skill.py     # Package for distribution
│   ├── skill_sync.py        # Fetch/diff/update from external sources
│   └── skill_install.py     # Install/uninstall to platform directories
├── templates/                 # Skill templates
│   └── basic-skill.md       # Starter template
├── skills.kdl               # External skill source registry (KDL format)
├── pyproject.toml           # Python tooling (uv, ruff)
└── README.md                 # Repository documentation
```

## Key Files

### Configuration Files

- **pyproject.toml**: Python project configuration with uv and ruff settings
- **.opencode/config/opencode.json**: Skill permissions configuration

### Development Scripts

- **scripts/init_skill.py**: Create a new skill directory structure with template
- **scripts/validate_skill.py**: Validate SKILL.md frontmatter and naming rules
- **scripts/package_skill.py**: Package a skill into a distributable zip file
- **scripts/skill_sync.py**: Fetch/diff/update skills from external sources declared in `skills.kdl`
- **scripts/skill_install.py**: Install/uninstall skills to platform-specific global directories

### Templates

- **templates/basic-skill.md**: Reference template showing proper SKILL.md structure

## Skills

Skills are discovered automatically by OpenCode from:
- Project-local: `.opencode/skills/<name>/SKILL.md`
- Global: `~/.config/opencode/skills/<name>/SKILL.md`

Each skill must have:
- A directory matching the skill name
- A `SKILL.md` file with YAML frontmatter (name, description)
- Optional bundled resources (scripts/, references/, assets/)

## Development Workflow

When working on this project:

1. **Creating a skill**:
   ```bash
   python scripts/init_skill.py my-skill --description "Description"
   ```

2. **Validating changes**:
   ```bash
   python scripts/validate_skill.py skills/my-skill
   ```

3. **Formatting code**:
   ```bash
   ruff format scripts/*.py
   ```

4. **Testing**: Load skills in OpenCode TUI with `/skill` command

5. **Packaging**: 
   ```bash
   python scripts/package_skill.py skills/my-skill
   ```

6. **Fetching external skills**:
   ```bash
   uv run python scripts/skill_sync.py fetch
   ```

7. **Installing to platforms**:
   ```bash
   uv run python scripts/skill_install.py install
   ```

## Python Tooling

This project uses:
- **uv**: Python package manager
- **ruff**: Python formatter and linter

Always run `ruff format` after Python file changes.

## Git Commit Messages

Use commitizen format for all commits:
- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `refactor:` for code refactoring
- `test:` for adding tests
- `chore:` for maintenance tasks

## Skill Permissions

The `.opencode/config/opencode.json` configures which skills agents can access:
- `"*": "allow"` - Allow all skills
- `"skill-creator": "allow"` - Allow skill-creator specifically
- `"experimental-*": "ask"` - Prompt before loading experimental skills

## Resources

- [OpenCode Skills Documentation](https://opencode.ai/docs/skills/)
- [Agent Skills Standard](https://github.com/anthropics/skills)
- [Repository README](README.md)
