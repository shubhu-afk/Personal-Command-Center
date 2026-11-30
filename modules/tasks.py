# Task management operations
from core.database import read, write


# Adds a task
def add(title, priority, due):
    write("INSERT INTO tasks(title, priority, due_date) VALUES(?,?,?)", (title, priority, due))


# Lists tasks, optionally filtered by search text
def all_tasks(search=""):
    return read("SELECT id,title,priority,due_date,completed FROM tasks WHERE title LIKE ? ORDER BY completed,id DESC", (f"%{search}%",))


# Updates task completion
def complete(task_id, value):
    write("UPDATE tasks SET completed=? WHERE id=?", (int(value), task_id))


# Deletes a task
def remove(task_id):
    write("DELETE FROM tasks WHERE id=?", (task_id,))


# Returns task counters for the dashboard
def summary():
    return read("SELECT COUNT(*),SUM(completed),COUNT(*)-SUM(completed) FROM tasks")[0]
