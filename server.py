from mcp.server.mcpserver import MCPServer
import json
import os

TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")
PRIORITIES = ("low", "medium", "high")

mcp = MCPServer("AI Task Manager")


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


def find_task(tasks, task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task
    return None


@mcp.tool()
def complete_task(task_id: int) -> str:
    """Mark a task as completed by its id."""
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        return f"Task {task_id} was not found."

    if task["completed"]:
        return f"Task {task_id} is already completed."

    task["completed"] = True
    save_tasks(tasks)
    return f"Task {task_id} ({task['title']}) marked as completed."


@mcp.tool()
def delete_task(task_id: int) -> str:
    """Delete a task by its id."""
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        return f"Task {task_id} was not found."

    tasks.remove(task)
    save_tasks(tasks)
    return f"Task {task_id} ({task['title']}) deleted."


@mcp.tool()
def search_tasks(keyword: str) -> str:
    """Search tasks by a keyword in the title."""
    keyword = keyword.strip().lower()
    if not keyword:
        return "Search keyword cannot be empty."

    tasks = load_tasks()
    matches = [t for t in tasks if keyword in t["title"].lower()]
    if not matches:
        return f"No tasks matching '{keyword}'."

    lines = []
    for task in matches:
        status = "Completed" if task["completed"] else "Pending"
        lines.append(f"{task['id']}. {task['title']} - {task['priority']} - {status}")

    return "\n".join(lines)


@mcp.tool()
def update_task(task_id: int, title: str = "", priority: str = "", due_date: str = "") -> str:
    """Update a task's title, priority and/or due date. Only non-empty fields are changed."""
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        return f"Task {task_id} was not found."

    if title.strip():
        task["title"] = title.strip()

    if priority.strip():
        priority = priority.strip().lower()
        if priority not in PRIORITIES:
            return f"Invalid priority '{priority}'. Use low, medium, or high."
        task["priority"] = priority

    if due_date.strip():
        task["due_date"] = due_date.strip()

    save_tasks(tasks)
    return f"Task {task_id} updated."


if __name__ == "__main__":
    mcp.run()
