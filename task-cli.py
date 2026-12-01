#!/usr/bin/env python3
"""Simple CLI task tracker. Stores tasks in ./tasks.json (no external deps).

Each task is persisted with exactly these properties:
    id          - unique integer identifier
    description - short text description
    status      - one of: "todo", "in-progress", "done"
    createdAt   - ISO-8601 timestamp of creation (immutable)
    updatedAt   - ISO-8601 timestamp of last modification
"""

import json
import os
import sys
from datetime import datetime

TASKS_FILE = "tasks.json"

STATUS_TODO = "todo"
STATUS_IN_PROGRESS = "in-progress"
STATUS_DONE = "done"
VALID_STATUSES = {STATUS_TODO, STATUS_IN_PROGRESS, STATUS_DONE}


# ----------------------------- storage helpers -----------------------------

def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def save_tasks(tasks):
    try:
        with open(TASKS_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
    except OSError as e:
        print(f"Error: cannot write {TASKS_FILE}: {e}", file=sys.stderr)
        sys.exit(1)


def _normalize_task(task, fallback_id):
    """Ensure every task has exactly the five required properties.

    Returns a normalized dict, or None if the entry is not a usable object.
    This protects against hand-edited or partially-corrupted JSON.
    """
    if not isinstance(task, dict):
        return None

    ts = now_iso()

    status = task.get("status")
    if status not in VALID_STATUSES:
        status = STATUS_TODO

    created = task.get("createdAt") or ts
    description = task.get("description")
    if not isinstance(description, str):
        description = ""

    return {
        "id": task.get("id", fallback_id),
        "description": description,
        "status": status,
        "createdAt": created,
        "updatedAt": task.get("updatedAt") or created,
    }


def load_tasks():
    """Load tasks. Creates an empty JSON file if it doesn't exist."""
    if not os.path.exists(TASKS_FILE):
        save_tasks([])
        return []

    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            raw = f.read()
    except OSError as e:
        print(f"Error: cannot read {TASKS_FILE}: {e}", file=sys.stderr)
        sys.exit(1)

    if not raw.strip():
        return []

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"Error: {TASKS_FILE} is not valid JSON: {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(data, list):
        print(f"Error: {TASKS_FILE} must contain a JSON array.", file=sys.stderr)
        sys.exit(1)

    normalized = []
    for i, item in enumerate(data, start=1):
        fixed = _normalize_task(item, fallback_id=i)
        if fixed is not None:
            normalized.append(fixed)
    return normalized


# ----------------------------- small helpers -------------------------------

def next_id(tasks):
    return max((t.get("id", 0) for t in tasks), default=0) + 1


def find_task(tasks, task_id):
    for t in tasks:
        if t.get("id") == task_id:
            return t
    return None


def parse_task_id(raw):
    try:
        return int(raw)
    except (TypeError, ValueError):
        print(f"Error: '{raw}' is not a valid task id.", file=sys.stderr)
        sys.exit(1)


def print_task(task):
    status = task.get("status", "?")
    print(f"  [{task.get('id')}] {status:<12} {task.get('description')}")


# ----------------------------- commands ------------------------------------

def cmd_add(args):
    if not args:
        print("Error: 'add' requires a description.", file=sys.stderr)
        sys.exit(1)
    description = " ".join(args).strip()
    if not description:
        print("Error: description cannot be empty.", file=sys.stderr)
        sys.exit(1)

    tasks = load_tasks()
    ts = now_iso()
    task = {
        "id": next_id(tasks),
        "description": description,
        "status": STATUS_TODO,
        "createdAt": ts,
        "updatedAt": ts,
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"Task added successfully (ID: {task['id']})")


def cmd_update(args):
    if len(args) < 2:
        print("Error: 'update' requires <id> <description>.", file=sys.stderr)
        sys.exit(1)

    task_id = parse_task_id(args[0])
    description = " ".join(args[1:]).strip()
    if not description:
        print("Error: description cannot be empty.", file=sys.stderr)
        sys.exit(1)

    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: task {task_id} not found.", file=sys.stderr)
        sys.exit(1)

    task["description"] = description
    task["updatedAt"] = now_iso()
    save_tasks(tasks)
    print(f"Task {task_id} updated.")


def cmd_delete(args):
    if len(args) != 1:
        print("Error: 'delete' requires <id>.", file=sys.stderr)
        sys.exit(1)

    task_id = parse_task_id(args[0])
    tasks = load_tasks()
    if find_task(tasks, task_id) is None:
        print(f"Error: task {task_id} not found.", file=sys.stderr)
        sys.exit(1)

    save_tasks([t for t in tasks if t.get("id") != task_id])
    print(f"Task {task_id} deleted.")


def mark_status(args, status):
    if len(args) != 1:
        print(f"Error: 'mark-{status}' requires <id>.", file=sys.stderr)
        sys.exit(1)

    task_id = parse_task_id(args[0])
    tasks = load_tasks()
    task = find_task(tasks, task_id)
    if task is None:
        print(f"Error: task {task_id} not found.", file=sys.stderr)
        sys.exit(1)

    task["status"] = status
    task["updatedAt"] = now_iso()
    save_tasks(tasks)
    print(f"Task {task_id} marked as {status}.")


def cmd_list(args):
    if len(args) > 1:
        print("Error: 'list' takes at most one filter.", file=sys.stderr)
        sys.exit(1)

    tasks = load_tasks()
    if args:
        flt = args[0]
        if flt == "not-done":
            tasks = [t for t in tasks if t.get("status") != STATUS_DONE]
        elif flt in VALID_STATUSES:
            tasks = [t for t in tasks if t.get("status") == flt]
        else:
            print(
                f"Error: unknown filter '{flt}'. "
                f"Use: todo | in-progress | done | not-done",
                file=sys.stderr,
            )
            sys.exit(1)

    if not tasks:
        print("No tasks found.")
        return
    for task in tasks:
        print_task(task)


# ----------------------------- entry point ---------------------------------

USAGE = """Usage:
  task-cli add <description>
  task-cli update <id> <description>
  task-cli delete <id>
  task-cli mark-in-progress <id>
  task-cli mark-done <id>
  task-cli list
  task-cli list todo
  task-cli list in-progress
  task-cli list done
  task-cli list not-done
"""


def main(argv):
    if len(argv) < 2:
        print(USAGE, end="")
        return 1

    command, args = argv[1], argv[2:]

    handlers = {
        "add": cmd_add,
        "update": cmd_update,
        "delete": cmd_delete,
        "list": cmd_list,
        "mark-in-progress": lambda a: mark_status(a, STATUS_IN_PROGRESS),
        "mark-done": lambda a: mark_status(a, STATUS_DONE),
    }

    handler = handlers.get(command)
    if handler is None:
        print(f"Error: unknown command '{command}'.", file=sys.stderr)
        print(USAGE, file=sys.stderr, end="")
        return 1

    handler(args)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))