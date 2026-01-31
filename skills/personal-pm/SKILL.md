---
name: personal-pm
description: Personal project management framework for tracking individual projects with essential planning and tracking documents
license: MIT
compatibility: opencode
metadata:
  version: 1.0.0
---

## What I do

Help manage personal projects with a streamlined framework focused on essentials:
- Scaffold new personal projects with standardized folder structure
- Create and maintain project planning documents (charter, requirements, scope)
- Track work breakdown, task lists, and issues
- Record decisions and maintain project documentation
- Keep documents synchronized and up-to-date

## When to use me

Use when working on personal projects that need structure and tracking:
- Starting a new personal project (hobby, learning, side project)
- Managing home improvement or renovation projects
- Planning personal goals or life events
- Tracking research or learning initiatives
- Any individual project needing organization and progress tracking

## How I work

1. **Scaffold new project**: Create folder structure and initialize all documents
2. **Fill in charter**: Define purpose, success criteria, and timeline
3. **Document requirements**: Capture what you're building and why
4. **Break down work**: Create WBS and derive task list
5. **Track progress**: Update work list status, log issues, record decisions
6. **Maintain sync**: Keep related documents consistent

## Project Structure

Every personal project uses this folder structure:

```
project-name/
├── 00-overview/
│   ├── PROJECT_CHARTER.md       # Why, success criteria, timeline
│   └── DECISION_LOG.md          # All decisions made
├── 01-requirements/
│   ├── REQUIREMENTS_ANALYSIS.md # What we're building, priorities
│   ├── ASSUMPTIONS_AND_CONSTRAINTS.md
│   └── SCOPE_STATEMENT.md       # In/out scope
├── 02-planning/
│   ├── WORK_BREAKDOWN_STRUCTURE.md
│   └── WORK_LIST.md             # Flat task list with status
├── 03-tracking/
│   └── ISSUES_LOG.md            # Current problems
└── 04-artifacts/                # Supporting materials
```

## Core Documents

### 00-overview/PROJECT_CHARTER.md
The project's foundation. Defines purpose, success criteria, timeline, and constraints.

### 00-overview/DECISION_LOG.md
Records every significant decision made during the project. Your institutional memory.

### 01-requirements/REQUIREMENTS_ANALYSIS.md
Bridge between "what you want" and "what you'll deliver." Drives planning documents.

### 01-requirements/ASSUMPTIONS_AND_CONSTRAINTS.md
What you believe (assumptions) and what limits you (constraints).

### 01-requirements/SCOPE_STATEMENT.md
Authoritative definition of what is in and out of scope.

### 02-planning/WORK_BREAKDOWN_STRUCTURE.md
Hierarchical decomposition of work into manageable pieces.

### 02-planning/WORK_LIST.md
Flat, actionable list of all tasks. The operational truth of the project.

### 03-tracking/ISSUES_LOG.md
Current problems requiring resolution.

## Document Relationships

- REQUIREMENTS_ANALYSIS → drives → WORK_BREAKDOWN_STRUCTURE
- WORK_BREAKDOWN_STRUCTURE → decomposes into → WORK_LIST
- Decisions in DECISION_LOG may affect any document
- Issues in ISSUES_LOG may drive changes to work or scope

## Key Behaviors

**When scaffolding a new project:**
- Create all folders and documents before doing anything else
- Populate known information, mark unknowns as "TBD"
- Start with PROJECT_CHARTER, then move through documents sequentially

**When maintaining a project:**
- Update WORK_LIST status as work progresses
- Add decisions to DECISION_LOG as they're made
- Log current problems in ISSUES_LOG
- Keep related documents synchronized

**When discussing the project:**
- Use the project documents as single source of truth
- Reference specific documents and sections
- Record decisions in DECISION_LOG immediately

## Scaffolding a New Project

1. Run the init script: `python3 scripts/init_project.py project-name`
2. Fill in PROJECT_CHARTER.md (purpose, success criteria, timeline)
3. Document requirements in REQUIREMENTS_ANALYSIS.md
4. Define scope in SCOPE_STATEMENT.md
5. Create WBS and derive WORK_LIST
6. Start tracking progress

## Maintenance Rules

**Update immediately:** When information changes, update the document in the same session.

**Preserve history:** Use DECISION_LOG to capture why things changed, not just what changed.

**Validate consistency:** Before completing any session, verify related documents are synchronized.

**Mark uncertainty:** If something is unknown, use "TBD - [reason]" or "Unknown - to be determined by [date/event]."

**Date everything:** Decisions, issues, and status updates all need dates.

## What's Different from Enterprise PM

**Removed for personal use:**
- No stakeholder register (only you)
- No communication plan (no stakeholders to inform)
- No resource plan (implicit - you're the resource)
- No formal project timeline (dates in WORK_LIST)
- No risk register (use ISSUES_LOG for current problems)
- No progress log (WORK_LIST status is the truth)
- No change log (updates happen naturally)

**Streamlined approach:**
- Focus on what matters for one person
- Less ceremony, more action
- Documents are tools, not paperwork
- Adapt and evolve as needed

## Integrations

This skill provides no integration code. Project-level tool integrations are handled separately:

1. Use `/skill personal-pm` to load this skill for project planning
2. Use other skills (e.g., `/skill todoist`) for external tool integrations
3. Project AGENTS.md can document integration workflows

## Best Practices

1. **Start with why**: The charter answers "why am I doing this?"
2. **Define done**: Success criteria must be measurable
3. **Scope boundaries**: Prevent project creep by defining what's NOT in scope
4. **Break it down**: WBS should go to tasks you can actually do
5. **Track reality**: Update WORK_LIST status as work happens, not after
6. **Document decisions**: Record why you made decisions, not just what
7. **Keep it alive**: Review and update documents weekly or as changes occur

## Templates

Document templates are in the `templates/` directory. Use these to initialize new projects manually if needed.

## Example: Creating a Project

```
$ python3 scripts/personal-pm/scripts/init_project.py build-shed
Created project: build-shed/
  00-overview/PROJECT_CHARTER.md
  00-overview/DECISION_LOG.md
  01-requirements/REQUIREMENTS_ANALYSIS.md
  01-requirements/ASSUMPTIONS_AND_CONSTRAINTS.md
  01-requirements/SCOPE_STATEMENT.md
  02-planning/WORK_BREAKDOWN_STRUCTURE.md
  02-planning/WORK_LIST.md
  03-tracking/ISSUES_LOG.md
  04-artifacts/
```

Then edit PROJECT_CHARTER.md to define the project, and work through the documents.
