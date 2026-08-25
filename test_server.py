import json
import pytest

import server


@pytest.fixture(autouse=True)
def isolated_tasks_file(tmp_path, monkeypatch):
    tasks_file = tmp_path / "tasks.json"
    tasks_file.write_text("[]")
    monkeypatch.setattr(server, "TASKS_FILE", str(tasks_file))
    yield tasks_file


def test_add_task():
    result = server.add_task("Study Python", "high", "2026-08-28")
    assert "Added task 1" in result

    tasks = server.load_tasks()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Study Python"
    assert tasks[0]["priority"] == "high"
    assert tasks[0]["completed"] is False


def test_add_task_empty_title():
    result = server.add_task("   ")
    assert "cannot be empty" in result
    assert server.load_tasks() == []


def test_add_task_invalid_priority():
    result = server.add_task("Buy groceries", "urgent")
    assert "Invalid priority" in result
    assert server.load_tasks() == []


def test_list_tasks_empty():
    assert server.list_tasks() == "No tasks yet."


def test_list_tasks_with_data():
    server.add_task("Study Python", "high")
    server.add_task("Buy groceries", "medium")
    result = server.list_tasks()
    assert "1. Study Python - high - Pending" in result
    assert "2. Buy groceries - medium - Pending" in result


def test_complete_task():
    server.add_task("Study Python")
    result = server.complete_task(1)
    assert "marked as completed" in result
    assert server.load_tasks()[0]["completed"] is True


def test_complete_task_already_completed():
    server.add_task("Study Python")
    server.complete_task(1)
    result = server.complete_task(1)
    assert "already completed" in result


def test_complete_task_not_found():
    result = server.complete_task(99)
    assert result == "Task 99 was not found."


def test_delete_task():
    server.add_task("Study Python")
    result = server.delete_task(1)
    assert "deleted" in result
    assert server.load_tasks() == []


def test_delete_task_not_found():
    result = server.delete_task(99)
    assert result == "Task 99 was not found."


def test_search_tasks():
    server.add_task("Study Python")
    server.add_task("Buy groceries")
    result = server.search_tasks("python")
    assert "Study Python" in result
    assert "Buy groceries" not in result


def test_search_tasks_no_match():
    server.add_task("Study Python")
    result = server.search_tasks("java")
    assert "No tasks matching" in result


def test_search_tasks_empty_keyword():
    result = server.search_tasks("  ")
    assert "cannot be empty" in result


def test_update_task_title_only():
    server.add_task("Study Python", "medium")
    server.update_task(1, title="Study Python deeply")
    task = server.load_tasks()[0]
    assert task["title"] == "Study Python deeply"
    assert task["priority"] == "medium"


def test_update_task_invalid_priority():
    server.add_task("Study Python", "medium")
    result = server.update_task(1, priority="urgent")
    assert "Invalid priority" in result
    assert server.load_tasks()[0]["priority"] == "medium"


def test_update_task_not_found():
    result = server.update_task(99, title="Anything")
    assert result == "Task 99 was not found."
