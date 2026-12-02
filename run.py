"""Create an isolated local environment and launch Campusflow. Python 3.11+ required."""
"""Create an isolated local environment and launch Campusflow."""
from pathlib import Path
import subprocess
import sys
import os
import threading
import webbrowser

ROOT = Path(__file__).resolve().parent

if sys.version_info < (3, 11):
    raise SystemExit("Install Python 3.11 or newer, then run this file again.")

ENV = ROOT / ".venv"
PY = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

if not PY.exists():
    subprocess.check_call([sys.executable, "-m", "venv", str(ENV)])

subprocess.check_call([
    str(PY), "-m", "pip", "install",
    "-r", str(ROOT / "requirements.txt")
])

for command in ["migrate", "seed"]:
    subprocess.check_call(
        [str(PY), "manage.py", command],
        cwd=ROOT / "server"
    )

threading.Timer(
    2,
    lambda: webbrowser.open("http://127.0.0.1:8000")
).start()

print(
    "\nCampusflow: http://127.0.0.1:8000"
    "\nKeep this terminal open. Ctrl+C stops it.\n"
)

try:
    subprocess.call(
        [str(PY), "manage.py", "runserver", "0.0.0.0:8000"],
        cwd=ROOT / "server"
    )
except KeyboardInterrupt:
    pass