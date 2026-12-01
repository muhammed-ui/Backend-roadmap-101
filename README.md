# Backend-roadmap-101
Training
Task Tracker CLI

A simple, fast, and dependency-free command-line interface (CLI) application to track your tasks. It stores your tasks in a local tasks.json file so you never lose your progress.

Features

No external libraries required: Built entirely with Python's standard library.

Persistent storage: Tasks are saved locally in a tasks.json file.

Full lifecycle management: Add, update, delete, and mark tasks as complete.

Filtering: Easily list all tasks, or filter by their current status.

Automatic timestamps: Tracks exactly when a task was created and last updated.

Prerequisites

Python 3.6 or higher installed on your system. You can verify your installation by running "python --version" in your terminal.

Setup

Save the application code to a file named "task-cli.py" in your desired directory.

Open your terminal (Command Prompt, PowerShell, or macOS/Linux Terminal).

Navigate to the directory where you saved the file. Example: cd path/to/your/folder

Note for Windows Users: Do not include spaces in the .py filename. Always wrap file paths containing spaces in double quotes (e.g., "C:\Users\My Name\task-cli.py").

Usage
The basic syntax is: python task-cli.py [command] [arguments]

1. Add a Task
Adds a new task with the default status of "todo".
Command: python task-cli.py add "Buy groceries"
Output: Task added successfully (ID: 1)

2. Update a Task
Update the description of an existing task using its ID.
Command: python task-cli.py update 1 "Buy groceries and cook dinner"

3. Delete a Task
Remove a task permanently by its ID.
Command: python task-cli.py delete 1

4. Mark a Task
Change the status of a task to "in-progress" or "done".
Command: python task-cli.py mark-in-progress 1
Command: python task-cli.py mark-done 1

5. List Tasks
You can view your tasks with different filters:

List all tasks:
Command: python task-cli.py list

List tasks by specific status:
Command: python task-cli.py list todo
Command: python task-cli.py list in-progress
Command: python task-cli.py list done

List tasks that are not done yet (includes todo and in-progress):
Command: python task-cli.py list not-done

Data Storage
All tasks are automatically saved in a file named tasks.json in the same directory as the script. If the file doesn't exist, the script will create it for you.

Every task in the JSON file contains the following properties:

id: Unique integer identifier.

description: The text of the task.

status: todo, in-progress, or done.

createdAt: ISO-8601 timestamp of when the task was added.

updatedAt: ISO-8601 timestamp of the last modification.

Project URL is here https://github.com/muhammed-ui/Backend-roadmap-101
