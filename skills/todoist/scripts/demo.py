"""
Example: Basic Todoist API usage.

This demonstrates the most common operations.
"""

from todoist_api_python.api import TodoistAPI


def main():
    api = TodoistAPI("YOUR_API_TOKEN")

    print("=== Todoist Demo ===\n")

    # Create a task
    print("Creating a task...")
    task = api.add_task(
        content="Test task from Python",
        description="This is a test",
        priority=2,
    )
    print(f"Created task: {task.content} (ID: {task.id})\n")

    # List all tasks
    print("Listing all tasks...")
    tasks = api.get_tasks()
    for t in tasks[:5]:  # Show first 5
        status = "✓" if hasattr(t, "is_completed") and t.is_completed else "○"
        print(f"{status} {t.content}")
    print(f"\nTotal tasks: {len(tasks)}\n")

    # Get today's tasks
    print("Today's tasks...")
    today_tasks = api.filter_tasks(filter="today")
    for t in today_tasks:
        print(f"  - {t.content}")
    print()

    # Complete the task
    print("Completing test task...")
    api.complete_task(task_id=task.id)
    print("Task completed!\n")


if __name__ == "__main__":
    main()
