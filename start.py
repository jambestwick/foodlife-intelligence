"""Launch the offline V1.0 workbench with Python 3.11+."""
import argparse
import shutil
import sys
from pathlib import Path

def main():
    if sys.version_info < (3,11):
        raise SystemExit("Python 3.11 or later is required.")
    root=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser()
    parser.add_argument("--install-dir",type=Path)
    parser.add_argument("--install-only",action="store_true")
    args,remaining=parser.parse_known_args()
    if args.install_only and args.install_dir is None:
        parser.error("--install-only requires --install-dir")
    if args.install_dir:
        target=args.install_dir.expanduser().resolve()
        if target==root or root in target.parents or target in root.parents:
            parser.error("Choose an installation folder outside the source folder")
        if target.exists() and any(target.iterdir()):
            parser.error("Choose an empty or new installation folder")
        target.mkdir(parents=True,exist_ok=True)
        for name in ("src","start.py","start_advanced.py","pyproject.toml","offline.html","README.md","start.bat","start.sh"):
            source=root/name
            if source.is_dir():
                shutil.copytree(source,target/name,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
            elif source.is_file():
                shutil.copy2(source,target/name)
        print("Installed:",target,flush=True)
        if args.install_only:
            return
        root=target
    sys.path.insert(0,str(root/"src"))
    from foodlife.workbench import main as launch
    if "--db" not in remaining:
        remaining.extend(["--db",str(root/"data"/"workbench.sqlite3")])
    launch(remaining)

if __name__=="__main__":
    main()
