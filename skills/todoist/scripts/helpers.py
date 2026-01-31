"""
Helper functions for common Todoist operations.

This module provides convenience functions for working with Todoist API.
"""

from todoist_api_python.api import TodoistAPI


def create_task_quick(api: TodoistAPI, content: str, **kwargs) -> dict:
    """Create a task with sensible defaults."""
    return api.add_task(content=content, **kwargs)


def get_todays_tasks(api: TodoistAPI) -> list:
    """Get all tasks due today or overdue."""
    return api.filter_tasks(filter="today | overdue")


def get_high_priority_tasks(api: TodoistAPI) -> list:
    """Get all high priority tasks (priority 3 or 4)."""
    tasks = api.get_tasks()
    return [t for t in tasks if t.priority >= 3]


def complete_tasks_matching_content(api: TodoistAPI, search: str) -> int:
    """Complete all tasks matching a content string."""
    tasks = [t for t in api.get_tasks() if search.lower() in t.content.lower()]
    for task in tasks:
        api.complete_task(task_id=task.id)
    return len(tasks)


def get_tasks_by_project_name(api: TodoistAPI, name: str) -> list:
    """Get all tasks in a project by name (case-insensitive)."""
    projects = api.get_projects()
    project = next((p for p in projects if p.name.lower() == name.lower()), None)
    if project:
        return api.get_tasks(project_id=project.id)
    return []


def set_all_tasks_priority(api: TodoistAPI, project_id: str, priority: int) -> int:
    """Set priority for all tasks in a project."""
    tasks = api.get_tasks(project_id=project_id)
    for task in tasks:
        api.update_task(task_id=task.id, priority=priority)
    return len(tasks)


def cleanup_completed_tasks(api: TodoistAPI, days_old: int = 30) -> int:
    """Delete completed tasks older than specified days."""
    completed = api.get_completed_tasks_by_completion_date()
    from datetime import datetime, timedelta

    cutoff = datetime.now() - timedelta(days=days_old)

    deleted = 0
    for task in completed:
        if task.completed_at and task.completed_at < cutoff:
            api.delete_task(task_id=task.id)
            deleted += 1

    return deleted


def get_project_by_name(api: TodoistAPI, name: str) -> dict | None:
    """Find a project by name (case-insensitive)."""
    projects = api.get_projects()
    return next((p for p in projects if p.name.lower() == name.lower()), None)


def list_all_projects_with_counts(api: TodoistAPI) -> list:
    """List all projects with task counts."""
    projects = api.get_projects()
    result = []
    for project in projects:
        tasks = api.get_tasks(project_id=project.id)
        completed = [t for t in tasks if hasattr(t, "is_completed") and t.is_completed]
        result.append(
            {
                "project": project,
                "total": len(tasks),
                "completed": len(completed),
            }
        )
    return result
