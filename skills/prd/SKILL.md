---
name: prd
description: "Generate a Product Requirements Document (PRD) in JSON format for the Ralph autonomous agent. Use when planning a feature, starting a new project, or when asked to create a PRD. Triggers on: create a prd, write prd for, plan this feature, requirements for, spec out."
user-invocable: true
---

# PRD Generator (Ralph Format)

Create detailed Product Requirements Documents in JSON format for the Ralph autonomous agent.

---

## The Job

1. Receive a feature description from the user
2. Ask 3-5 essential clarifying questions (with lettered options)
3. Generate a structured PRD in JSON format based on answers
4. Save to `plans/prd.json` (relative to repository root)

**Important:** Do NOT start implementing. Just create the PRD.

---

## Step 1: Clarifying Questions

Ask only critical questions where the initial prompt is ambiguous. Focus on:

- **Problem/Goal:** What problem does this solve?
- **Core Functionality:** What are the key actions?
- **Scope/Boundaries:** What should it NOT do?
- **Success Criteria:** How do we know it's done?

### Format Questions Like This:

```
1. What is the primary goal of this feature?
   A. Improve user onboarding experience
   B. Increase user retention
   C. Reduce support burden
   D. Other: [please specify]

2. Who is the target user?
   A. New users only
   B. Existing users only
   C. All users
   D. Admin users only

3. What is the scope?
   A. Minimal viable version
   B. Full-featured implementation
   C. Just the backend/API
   D. Just the UI
```

This lets users respond with "1A, 2C, 3B" for quick iteration.

---

## Step 2: PRD Structure

Generate the PRD as JSON with this structure:

### JSON Format

```json
{
  "project": "[project-name]",
  "branchName": "ralph/[kebab-case-feature-name]",
  "description": "[one-sentence description]",
  "userStories": [
    {
      "id": "US-001",
      "title": "[story title]",
      "description": "As a [user], I want [feature] so that [benefit]",
      "acceptanceCriteria": [
        "Specific verifiable criterion",
        "Typecheck/lint passes"
      ],
      "priority": 1,
      "passes": false,
      "notes": ""
    }
  ]
}
```

### Key Elements

**project:** The project name (can be derived from directory or ask user)

**branchName:** Must start with `ralph/` followed by kebab-case feature name

**description:** Single sentence describing the feature

**userStories:** Array of user stories, each requiring:
- **id:** Unique identifier (US-001, US-002, etc.)
- **title:** Short descriptive name
- **description:** "As a [user], I want [feature] so that [benefit]"
- **acceptanceCriteria:** Array of verifiable criteria (strings, not checkboxes)
- **priority:** Number indicating order (1 = highest priority)
- **passes:** Always `false` initially
- **notes:** Empty string initially

**Important:**
- Acceptance criteria must be verifiable, not vague. "Works correctly" is bad. "Button shows confirmation dialog before deleting" is good.
- **For any story with UI changes:** Always include "Verify in browser using dev-browser skill" as acceptance criteria. This ensures visual verification of frontend work.
- Each story should be small enough to implement in one focused session.
- Set appropriate priority numbers (1 = most important) to guide Ralph's execution order.

---

## Example PRD (JSON)

```json
{
  "project": "MyApp",
  "branchName": "ralph/task-priority-system",
  "description": "Task Priority System - Add priority levels to tasks so users can focus on what matters most",
  "userStories": [
    {
      "id": "US-001",
      "title": "Add priority field to database",
      "description": "As a developer, I need to store task priority so it persists across sessions",
      "acceptanceCriteria": [
        "Add priority column to tasks table: 'high' | 'medium' | 'low' (default 'medium')",
        "Generate and run migration successfully",
        "Typecheck passes"
      ],
      "priority": 1,
      "passes": false,
      "notes": ""
    },
    {
      "id": "US-002",
      "title": "Display priority indicator on task cards",
      "description": "As a user, I want to see task priority at a glance so I know what needs attention first",
      "acceptanceCriteria": [
        "Each task card shows colored priority badge (red=high, yellow=medium, gray=low)",
        "Priority visible without hovering or clicking",
        "Typecheck passes",
        "Verify in browser using dev-browser skill"
      ],
      "priority": 2,
      "passes": false,
      "notes": ""
    },
    {
      "id": "US-003",
      "title": "Add priority selector to task edit",
      "description": "As a user, I want to change a task's priority when editing it",
      "acceptanceCriteria": [
        "Priority dropdown in task edit modal",
        "Shows current priority as selected",
        "Saves immediately on selection change",
        "Typecheck passes",
        "Verify in browser using dev-browser skill"
      ],
      "priority": 3,
      "passes": false,
      "notes": ""
    },
    {
      "id": "US-004",
      "title": "Filter tasks by priority",
      "description": "As a user, I want to filter the task list to see only high-priority items when I'm focused",
      "acceptanceCriteria": [
        "Filter dropdown with options: All | High | Medium | Low",
        "Filter persists in URL params",
        "Empty state message when no tasks match filter",
        "Typecheck passes",
        "Verify in browser using dev-browser skill"
      ],
      "priority": 4,
      "passes": false,
      "notes": ""
    }
  ]
}
```

---

## Output

- **Format:** JSON
- **Location:** `plans/` (relative to repository root)
- **Filename:** `prd.json`

---

## Checklist

Before saving the PRD:

- [ ] Asked clarifying questions with lettered options
- [ ] Incorporated user's answers
- [ ] User stories are small and specific
- [ ] Acceptance criteria are verifiable strings (not checkbox format)
- [ ] All stories have `priority` numbers (1 = highest)
- [ ] All stories have `passes: false`
- [ ] Validated JSON is valid (no trailing commas)
- [ ] Saved to `plans/prd.json` (repository root)

## JSON Validation

Before saving `plans/prd.json`, ensure the JSON is valid by:
```bash
python -m json.tool plans/prd.json
```
**Pro tip:** Use Python when writing JSON files to ensure validity:
```python
import json
json_data = {"project": "MyApp", ...}
with open("plans/prd.json", "w") as f:
    json.dump(json_data, f, indent=2)
```
