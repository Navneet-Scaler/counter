from mcp.server.fastmcp import FastMCP
import json
import os

TASKS_FILE = os.path.join(os.path.dirname(__file__), "tasks.json")

mcp = FastMCP("AI Task Manager")


def load_tasks():
    with open(TASKS_FILE, "r") as f:
        return json.load(f)


def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=2)


if __name__ == "__main__":
    mcp.run()
