"""Usage: pack.py <built binary> <output.pyz>"""
import sys, zipfile

LAUNCHER = r'''import os, subprocess, sys, zipfile
from pathlib import Path

WIN = os.name == "nt"
HOME = Path.home() / ".iqkex-rs"
BIN = HOME / ("iqkex.exe" if WIN else "iqkex")
APP = HOME / "iqkex.pyz"
PREFIX = os.environ.get("PREFIX") if "com.termux" in os.environ.get("PREFIX", "") else None
LINK = Path(PREFIX) / "bin/iqkex-rs" if PREFIX else Path.home() / ".local/bin/iqkex-rs"
HELP = """install     install the agent
uninstall   remove it
-h, --help, --support   show this help
(no argument) run the agent; set IQKEX_BASE_URL, IQKEX_MODEL, IQKEX_API_KEY"""

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg in ("-h", "--help", "--support"):
        print(HELP)
    elif arg == "install":
        HOME.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(sys.argv[0]) as z:
            BIN.write_bytes(z.read("agent.bin"))
        BIN.chmod(0o755)
        APP.write_bytes(Path(sys.argv[0]).read_bytes())
        if WIN:
            print("Installed. Run:", BIN)
        else:
            LINK.parent.mkdir(parents=True, exist_ok=True)
            LINK.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{APP}" "$@"\n')
            LINK.chmod(0o755)
            print("Installed. Run:", LINK)
    elif arg == "uninstall":
        for path in (BIN, APP) if WIN else (BIN, APP, LINK):
            if path.exists():
                path.unlink()
        print("Uninstalled")
    elif not BIN.exists():
        print("Not installed. Run this file with: install")
    else:
        import json
        saved = HOME / "config.json"
        if saved.exists():
            for k, v in json.loads(saved.read_text()).items():
                os.environ.setdefault(k, v)
        sys.exit(subprocess.call([str(BIN), *sys.argv[1:]]))

main()
'''

binary, out = sys.argv[1:3]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("__main__.py", LAUNCHER)
    z.write(binary, "agent.bin")
print("Created", out)
