from mcp.server.fastmcp import FastMCP
import json
import os

TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")
PRIORITIES = ("low", "medium", "high")

mcp = FastMCP("AI Task Manager")


def load_tasks():
    with open(TASKS_FILE, "r") as f:
        return json.load(f)


def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


def next_id(tasks):
    if not tasks:
        return 1
    return max(task["id"] for task in tasks) + 1


@mcp.tool()
def add_task(title: str, priority: str = "medium", due_date: str = "") -> str:
    """Add a new task with a title, priority (low/medium/high) and optional due date."""
    title = title.strip()
    if not title:
        return "Task title cannot be empty."

    priority = priority.strip().lower()
    if priority not in PRIORITIES:
        return f"Invalid priority '{priority}'. Use low, medium, or high."

    tasks = load_tasks()
    task = {
        "id": next_id(tasks),
        "title": title,
        "priority": priority,
        "due_date": due_date.strip(),
        "completed": False,
    }
    tasks.append(task)
    save_tasks(tasks)

    return f"Added task {task['id']}: {task['title']} ({priority})"


@mcp.tool()
def list_tasks() -> str:
    """List all tasks with their id, title, priority and status."""
    tasks = load_tasks()
    if not tasks:
        return "No tasks yet."

    lines = []
    for task in tasks:
        status = "Completed" if task["completed"] else "Pending"
        due = f" - due {task['due_date']}" if task["due_date"] else ""
        lines.append(f"{task['id']}. {task['title']} - {task['priority']} - {status}{due}")

    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
