"""
Example: Creating tasks in bulk.

This demonstrates how to efficiently create multiple tasks.
"""

from todoist_api_python.api import TodoistAPI


def create_project_with_tasks(api: TodoistAPI, project_name: str, task_names: list) -> dict:
    """Create a new project and add multiple tasks to it."""
    project = api.add_project(name=project_name)

    tasks = []
    for task_name in task_names:
        task = api.add_task(content=task_name, project_id=project.id)
        tasks.append(task)

    return {
        "project": project,
        "tasks": tasks,
    }


if __name__ == "__main__":
    api = TodoistAPI("YOUR_API_TOKEN")

    result = create_project_with_tasks(
        api,
        "Weekly Goals",
        [
            "Complete project proposal",
            "Review team PRs",
            "Update documentation",
            "Prepare for sprint meeting",
        ],
    )

    print(f"Created project: {result['project'].name}")
    print(f"Created {len(result['tasks'])} tasks")
