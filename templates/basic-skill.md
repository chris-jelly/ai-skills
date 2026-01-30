---
name: example-skill
description: A basic template for creating new skills
license: MIT
compatibility: opencode
---

## What I do
- Provide a starting template for skill creation
- Demonstrate proper SKILL.md structure
- Show best practices for skill documentation

## When to use me
Use this as a reference when creating new skills. Copy this structure and customize for your specific use case.

## How I work

1. **Copy this template** to create your skill directory
2. **Update the frontmatter** with your skill's name and description
3. **Fill in the sections** below to document your skill
4. **Add bundled resources** if needed (scripts/, references/, assets/)
5. **Test your skill** by loading it in OpenCode

## Frontmatter Reference

Required fields:
- `name`: Skill identifier (lowercase, hyphens only)
- `description`: What the skill does (1-1024 characters)

Optional fields:
- `license`: License for the skill
- `compatibility`: Compatible agents (e.g., "opencode")
- `metadata`: Additional key-value information

## Bundled Resources

Your skill can include:

**scripts/** - Executable code (Python, Bash, etc.)
```
scripts/
  ├── helper.py
  └── setup.sh
```

**references/** - Documentation loaded into context
```
references/
  ├── api.md
  └── schemas.md
```

**assets/** - Files used in output (templates, images, etc.)
```
assets/
  ├── template.html
  └── logo.png
```

## Best Practices

- Be specific and concise in your description
- Use imperative/infinitive form for instructions
- Focus on information that's not obvious to AI
- Include concrete examples when possible
- Test your skill thoroughly before sharing

## Testing Your Skill

1. Place in `.opencode/skills/<name>/`
2. Open opencode in your project
3. Use the `/skill` command to load it
4. Verify it works as expected
