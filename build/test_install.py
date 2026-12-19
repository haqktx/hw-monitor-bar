# -*- coding: utf-8 -*-
"""Isolated smoke test for HWMonitor-Setup.exe: fake LOCALAPPDATA/APPDATA so
nothing touches the real user profile; feed Enter to the installer's prompt."""
import os
import subprocess
import sys
import tempfile
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.dirname(HERE)
SETUP = os.path.join(REL, "HWMonitor-Setup.exe")

if not os.path.exists(SETUP):
    raise SystemExit("setup exe missing: " + SETUP)

sandbox = os.path.join(tempfile.gettempdir(), "hwmonitor_install_test")
shutil.rmtree(sandbox, ignore_errors=True)
fake_local = os.path.join(sandbox, "Local")
fake_roam = os.path.join(sandbox, "Roaming")
os.makedirs(fake_local, exist_ok=True)
os.makedirs(fake_roam, exist_ok=True)

env = os.environ.copy()
env["LOCALAPPDATA"] = fake_local
env["APPDATA"] = fake_roam

print("Sandbox:", sandbox)
print("Running installer (isolated) ...")
proc = subprocess.run([SETUP], env=env, input="\r\n", text=True,
                      capture_output=True, timeout=180)
print("exit:", proc.returncode)
print("--- installer stdout ---")
print(proc.stdout)
if proc.stderr:
    print("--- stderr ---")
    print(proc.stderr)

installed = os.path.join(fake_local, "HWMonitor")
startup = os.path.join(fake_roam, "Microsoft", "Windows", "Start Menu",
                       "Programs", "Startup", "HWMonitor.bat")
print("=== verification ===")
print("install folder exists:", os.path.isdir(installed))
if os.path.isdir(installed):
    files = sorted(os.listdir(installed))
    print("file count:", len(files))
    for key in ["LibreHardwareMonitor.exe", "hw_float.exe", "hw_logger.exe",
                "README.md", "DEVELOPMENT.md", "uninstall.bat"]:
        print("  %-28s %s" % (key, "OK" if key in files else "MISSING"))
print("startup entry exists:", os.path.exists(startup))
print("sandbox kept at:", sandbox)
