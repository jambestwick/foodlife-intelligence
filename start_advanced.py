"""Run with Python 3.11+ from an extracted source distribution."""
import os
import subprocess
import sys
from pathlib import Path
import venv

def main():
    if sys.version_info < (3, 11):
        raise SystemExit("Python 3.11 or later is required.")
    root = Path(__file__).resolve().parent
    env = root / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.EnvBuilder(with_pip=True).create(env)
    subprocess.run([str(python), "-m", "pip", "install", "-e", ".[ui,vision]"], cwd=root, check=True)
    subprocess.run([str(python), "-m", "streamlit", "run", "src/foodlife/dashboard.py", "--server.address=127.0.0.1"], cwd=root, check=True)

if __name__ == "__main__":
    main()
