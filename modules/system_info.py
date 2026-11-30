# Read-only computer information
import platform
import shutil
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None


# Collects basic system details
def get_info():
    disk = shutil.disk_usage(Path.home().anchor or str(Path.home()))
    rows = [
        ("Operating system", f"{platform.system()} {platform.release()}"),
        ("Computer name", platform.node()),
        ("Processor", platform.processor() or "Not reported"),
        ("Python version", platform.python_version()),
        ("Home folder", str(Path.home())),
        ("Disk total", f"{disk.total / 1024**3:.1f} GB"),
        ("Disk used", f"{disk.used / 1024**3:.1f} GB"),
        ("Disk free", f"{disk.free / 1024**3:.1f} GB"),
    ]
    if psutil:
        memory = psutil.virtual_memory()
        rows += [("RAM total", f"{memory.total / 1024**3:.1f} GB"),
                 ("RAM usage", f"{memory.percent:.0f}%"),
                 ("CPU usage", f"{psutil.cpu_percent(interval=0.2):.0f}%")]
    return rows
