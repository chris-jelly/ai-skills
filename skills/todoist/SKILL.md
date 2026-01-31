---
name: todoist
description: Interact with Todoist task manager using official Python SDK (todoist-api-python)
license: MIT
compatibility: opencode
metadata:
  language: python
  sdk: todoist-api-python
---

## What I do

Help manage Todoist tasks through official Python SDK. Support for:
- Creating, updating, deleting, and completing tasks
- Managing projects and labels
- Filtering and searching tasks
- Working with comments and attachments
- Handling recurring tasks and due dates

## When to use me

Use when working on Python code that needs to interact with Todoist, such as:
- Building Todoist integrations or bots
- Automating task management workflows
- Syncing data between systems and Todoist
- Creating custom task analysis tools
- Developing Todoist-powered applications

## Installation

Install the official Todoist Python SDK:

```bash
pip install todoist-api-python
```

Or add to `pyproject.toml`:

```toml
dependencies = [
    "todoist-api-python>=3.1.0,<4",
]
```

## Authentication

Get an API token from https://todoist.com/app/settings/integrations/developer.

Initialize the API client:

```python
from todoist_api_python.api import TodoistAPI

api = TodoistAPI("YOUR_API_TOKEN")
```

Use the API client as a context manager to ensure proper session cleanup:

```python
with TodoistAPI("YOUR_API_TOKEN") as api:
    tasks = api.get_tasks()
    for task in tasks:
        print(task.content)
```

## Task Operations

### Create a Task

```python
from todoist_api_python.api import TodoistAPI

api = TodoistAPI("YOUR_API_TOKEN")

task = api.add_task(
    content="Buy groceries",
    description="Milk, eggs, bread",
    due_date="2026-01-31",
    priority=4,  # 1=low, 2=normal, 3=urgent, 4=very urgent
)
```

### Get Tasks

```python
# Get all tasks
tasks = api.get_tasks()

# Get tasks for a specific project
tasks = api.get_tasks(project_id="PROJECT_ID")

# Get completed tasks
completed = api.get_completed_tasks_by_due_date()

# Filter tasks using Todoist's filter language
filtered = api.filter_tasks(filter="today | overdue")
```

### Update a Task

```python
task = api.update_task(
    task_id="TASK_ID",
    content="Updated content",
    description="New description",
    priority=3,
)
```

### Complete a Task

```python
api.complete_task(task_id="TASK_ID")

# Or mark as incomplete
api.uncomplete_task(task_id="TASK_ID")
```

### Delete a Task

```python
api.delete_task(task_id="TASK_ID")
```

### Move a Task

```python
api.move_task(
    task_id="TASK_ID",
    project_id="NEW_PROJECT_ID",
)
```

## Project Operations

```python
# List all projects
projects = api.get_projects()

# Get a specific project
project = api.get_project(project_id="PROJECT_ID")

# Create a project
project = api.add_project(
    name="My Project",
    color="#ff0000",
    is_favorite=True,
)

# Update a project
api.update_project(
    project_id="PROJECT_ID",
    name="Updated Name",
)

# Delete or archive a project
api.delete_project(project_id="PROJECT_ID")
api.archive_project(project_id="PROJECT_ID")
```

## Labels

```python
# Get all labels
labels = api.get_labels()

# Add a label
api.add_label(
    name="urgent",
    color="#ff0000",
)

# Update a label
api.update_label(
    label_id="LABEL_ID",
    name="critical",
)
```

## Filtering Tasks

Use Todoist's powerful filter language:

```python
# Tasks due today
today = api.filter_tasks(filter="today")

# Overdue tasks
overdue = api.filter_tasks(filter="overdue")

# Tasks with a specific label
labeled = api.filter_tasks(filter="@urgent")

# Tasks in a project
project_tasks = api.filter_tasks(filter="project:Project Name")

# Complex filters
complex = api.filter_tasks(filter="(today | overdue) & @urgent")
```

Filter operators:
- `&` - AND
- `|` - OR
- `!` - NOT
- `#` - Label (e.g., `@urgent`)
- `p:` - Project (e.g., `p:My Project`)
- `d:` - Due date (e.g., `d:today`)
- `p1-p4` - Priority levels

## Due Dates and Recurring Tasks

```python
import datetime

# Specific date
api.add_task(content="Task", due_date="2026-01-31")

# Relative date
api.add_task(content="Task", due_string="tomorrow")

# Recurring task
api.add_task(
    content="Daily standup",
    due_string="every day at 9am",
)

# More recurring patterns
api.add_task(
    content="Weekly review",
    due_string="every Friday",
)

api.add_task(
    content="Monthly report",
    due_string="every 1st of the month",
)
```

## Comments

```python
# Add comment to a task
api.add_comment(
    task_id="TASK_ID",
    content="This is important!",
)

# Get comments for a task
comments = api.get_comments(task_id="TASK_ID")

# Get a specific comment
comment = api.get_comment(comment_id="COMMENT_ID")

# Update a comment
api.update_comment(
    comment_id="COMMENT_ID",
    content="Updated comment",
)

# Delete a comment
api.delete_comment(comment_id="COMMENT_ID")
```

## Sections

```python
# Get all sections
sections = api.get_sections()

# Add a section
api.add_section(
    name="Backlog",
    project_id="PROJECT_ID",
)

# Update a section
api.update_section(
    section_id="SECTION_ID",
    name="To Do",
)
```

## Common Patterns

### Quick Add Task

```python
api.add_task_quick("Buy milk today")
```

### Bulk Create Tasks

```python
tasks = [
    api.add_task(content=f"Task {i}")
    for i in range(10)
]
```

### Get Task Details with Comments

```python
task = api.get_task(task_id="TASK_ID")
comments = api.get_comments(task_id=task.id)

print(f"Task: {task.content}")
for comment in comments:
    print(f"  Comment: {comment.content}")
```

### Process All Tasks in a Project

```python
tasks = api.get_tasks(project_id="PROJECT_ID")

for task in tasks:
    if "urgent" in task.content.lower():
        api.update_task(
            task_id=task.id,
            priority=4,
        )
```

## Error Handling

```python
from todoist_api_python.api import TodoistAPI

try:
    api = TodoistAPI("YOUR_API_TOKEN")
    tasks = api.get_tasks()
except Exception as e:
    print(f"Error: {e}")
```

## Best Practices

1. **Use context managers** to ensure sessions close properly
2. **Handle rate limiting** - Todoist has API rate limits
3. **Paginate large datasets** using built-in iterators
4. **Cache frequently accessed data** like projects and labels
5. **Use filters** instead of fetching all tasks when possible
6. **Set appropriate priorities** (1-4 scale)
7. **Use relative due strings** like "tomorrow" for recurring tasks

## API Limits

- Todoist REST API has rate limits (typically 150 requests per minute)
- Use pagination for large datasets
- Consider caching to reduce API calls

## References

- [Official Todoist Python SDK](https://doist.github.io/todoist-api-python/)
- [Todoist API Documentation](https://developer.todoist.com/)
- [Quick Add Format](https://todoist.com/help/articles/205432266)
- [Filter Language](https://todoist.com/help/articles/205248842)
