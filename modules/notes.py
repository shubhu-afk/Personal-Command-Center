# Notes management operations
from core.database import read, write


# Lists notes matching the search text
def all_notes(search=""):
    return read("SELECT id,title,content,updated_at FROM notes WHERE title LIKE ? OR content LIKE ? ORDER BY updated_at DESC,id DESC", (f"%{search}%", f"%{search}%"))


# Creates or updates a note
def save(note_id, title, content):
    if note_id is None:
        write("INSERT INTO notes(title,content) VALUES(?,?)", (title, content))
    else:
        write("UPDATE notes SET title=?,content=?,updated_at=CURRENT_TIMESTAMP WHERE id=?", (title, content, note_id))


# Deletes a note
def remove(note_id):
    write("DELETE FROM notes WHERE id=?", (note_id,))
