# Non-destructive local folder browsing
from pathlib import Path


# Lists folders and files in a directory
def list_folder(path):
    folder = Path(path).expanduser()
    if not folder.is_dir():
        raise ValueError("Folder does not exist or cannot be opened.")
    result = []
    for item in sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        try:
            kind = "Folder" if item.is_dir() else "File"
            size = "" if item.is_dir() else f"{item.stat().st_size / 1024:.1f} KB"
            result.append((item.name, kind, size, str(item)))
        except OSError:
            result.append((item.name, "Unavailable", "", str(item)))
    return result
