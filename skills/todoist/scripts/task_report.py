"""
Example: Task filtering and reporting.

This demonstrates how to filter tasks and generate reports.
"""

from todoist_api_python.api import TodoistAPI
from collections import Counter


def generate_task_report(api: TodoistAPI) -> dict:
    """Generate a comprehensive task report."""
    all_tasks = api.get_tasks()

    report = {
        "total": len(all_tasks),
        "by_priority": Counter(),
        "by_project": Counter(),
        "due_today": 0,
        "overdue": 0,
    }

    for task in all_tasks:
        report["by_priority"][task.priority] += 1

        if hasattr(task, "project_id") and task.project_id:
            report["by_project"][task.project_id] += 1

        if hasattr(task, "due") and task.due:
            if "date" in task.due:
                from datetime import date

                today = date.today()
                task_date = date.fromisoformat(task.due["date"])

                if task_date == today:
                    report["due_today"] += 1
                elif task_date < today:
                    report["overdue"] += 1

    return report


def print_report(api: TodoistAPI):
    """Print a formatted task report."""
    report = generate_task_report(api)

    print("=== Todoist Task Report ===")
    print(f"Total tasks: {report['total']}")
    print(f"Due today: {report['due_today']}")
    print(f"Overdue: {report['overdue']}")
    print()
    print("By priority:")
    for priority, count in sorted(report["by_priority"].items()):
        priority_name = ["Low", "Normal", "Urgent", "Very Urgent"][priority - 1]
        print(f"  {priority_name} ({priority}): {count}")


if __name__ == "__main__":
    api = TodoistAPI("YOUR_API_TOKEN")
    print_report(api)
