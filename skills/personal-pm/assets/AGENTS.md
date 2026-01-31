# Project Agents

This file configures how AI agents should work with this personal project.

## Load Skills

When working on this project, load the personal-pm skill first:

```
/skill personal-pm
```

## Integration Skills

Load additional skills as needed for tool integrations:

### Todoist Integration
```
/skill todoist
```

Example workflows:
- **Sync tasks to Todoist**: Export WORK_LIST.md tasks to a Todoist project
- **Update status**: Pull completed tasks from Todoist and update WORK_LIST.md

### Other Integrations
Add more skills here as you develop workflows for other tools.

## Agent Instructions

When helping with this project:

1. **Use personal-pm framework**: All project planning and tracking should follow the personal-pm structure
2. **Maintain documents**: Update relevant documents as work progresses
3. **Sync related docs**: When updating one document, check if others need updates
4. **Record decisions**: Prompt to log decisions in DECISION_LOG.md when significant choices are made
5. **Log issues**: Add current problems to ISSUES_LOG.md

## Document Priority

The WORK_LIST.md is the operational truth. Task status should always reflect reality.

## Integration Notes

- This project does not include automated integration code
- Integrations should be manual workflows driven by agents
- Use the 04-artifacts/ folder for any integration exports or reference materials

## Last Updated

[YYYY-MM-DD]
