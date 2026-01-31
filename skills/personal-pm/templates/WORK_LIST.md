# Work List

[Flat, actionable list of all tasks derived from the WBS. This is the operational truth of the project.]

| Task ID | Task Name | WBS Ref | Description | Status | Priority | Due Date | Notes |
|---------|-----------|---------|-------------|--------|----------|----------|-------|
| T001 | [Task name] | [1.1.1] | [What specifically needs to be done] | [Not started/In progress/Blocked/Complete] | [High/Medium/Low] | [YYYY-MM-DD] | [Context, blockers, dependencies] |
| T002 | [Task name] | [1.1.1] | [What specifically needs to be done] | [Not started/In progress/Blocked/Complete] | [High/Medium/Low] | [YYYY-MM-DD] | [Context, blockers, dependencies] |
| T003 | [Task name] | [1.1.2] | [What specifically needs to be done] | [Not started/In progress/Blocked/Complete] | [High/Medium/Low] | [YYYY-MM-DD] | [Context, blockers, dependencies] |

---

## Column Definitions

- **Task ID**: Unique identifier (e.g., T001, T002)
- **Task Name**: Action-oriented name (verb + noun)
- **WBS Ref**: Reference to Work Breakdown Structure element
- **Description**: Enough detail that you could execute it without additional context
- **Status**: Not started, In progress, Blocked, Complete
- **Priority**: High, Medium, Low (derived from requirements)
- **Due Date**: Planned completion date in YYYY-MM-DD format
- **Notes**: Context, blockers, dependencies, or other information

## Synchronization Rules

- A task cannot exist here without a corresponding WBS element
- A WBS work package cannot exist without corresponding tasks here
- Update status as work progresses, not retrospectively
- Move tasks from "Not started" → "In progress" → "Complete" as they happen

## Quick Status

- **Total Tasks:** [Count]
- **Complete:** [Count] ([X]%)
- **In Progress:** [Count]
- **Blocked:** [Count]
- **Not Started:** [Count]

## Last Updated
[YYYY-MM-DD]
