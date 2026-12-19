# -*- coding: utf-8 -*-
"""
Build the self-extracting installer HWMonitor-Setup.exe.

Uses PyInstaller to bundle setup_app.py (the installer logic) together with
build/staging/* placed under the _payload resource folder at runtime.

Usage:  python build/make_setup.py
Output: release/HWMonitor-Setup.exe
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # release/build
REL = os.path.dirname(HERE)                                  # release
STAGING = os.path.join(HERE, "staging")
OUT = os.path.join(REL, "HWMonitor-Setup.exe")
PY = sys.executable


def main():
    if not os.path.isdir(STAGING):
        raise SystemExit("staging folder missing: " + STAGING)

    # Ensure staging has all four docs + 3 bats + app files (sanity check)
    required = ["install.bat", "uninstall.bat", "autostart.bat",
                "LibreHardwareMonitor.exe", "hw_float.exe", "hw_logger.exe",
                "README.md", "LICENSE", "DISCLAIMER.md", "DEVELOPMENT.md"]
    missing = [f for f in required if not os.path.exists(os.path.join(STAGING, f))]
    if missing:
        raise SystemExit("staging missing required files: " + ", ".join(missing))

    # PyInstaller --add-data syntax (Windows uses ';' separator):
    #   source_path;destination_folder_inside_bundle
    add_data = "%s;_payload" % STAGING
    cmd = [
        PY, "-m", "PyInstaller",
        "--onefile",
        "--console",                       # show install progress / author banner
        "--name", "HWMonitor-Setup",
        "--distpath", REL,
        "--workpath", os.path.join(HERE, "pyinstaller_setup"),
        "--specpath", HERE,
        "--add-data", add_data,
        os.path.join(HERE, "setup_app.py"),
    ]
    print("Building installer ...")
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)

    if os.path.exists(OUT):
        print("OK -> %s (%.1f MB)" % (OUT, os.path.getsize(OUT) / 1024 / 1024))
    else:
        raise SystemExit("Build finished but output not found: " + OUT)


if __name__ == "__main__":
    main()
