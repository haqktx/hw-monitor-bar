# -*- coding: utf-8 -*-
"""
HW Monitor Bar - self-extracting installer.
PyInstaller --onefile bundles build/staging/* as data. On run, this script
copies them to the per-user HWMonitor folder, registers autostart, launches the app.
All strings are ASCII-only to avoid codepage issues; author/thanks kept.
"""
import os
import sys
import shutil
import subprocess

APP_NAME = "HW Monitor Bar"
AUTHOR = "qingke-tongxin-du (qingke communication - Du)"
THANKS = "workbuddy-Hy4 flash"


def resource_path():
    """PyInstaller unpacks bundled data into _MEIPASS at runtime."""
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def banner():
    print("=" * 58)
    print("  %s - Installer" % APP_NAME)
    print("  Author : %s" % AUTHOR)
    print("  Thanks : %s" % THANKS)
    print("=" * 58)
    print()


def main():
    banner()
    src = resource_path()
    dest = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "HWMonitor")
    startup = os.path.join(
        os.environ.get("APPDATA", os.path.join(os.path.expanduser("~"), "AppData", "Roaming")),
        "Microsoft", "Windows", "Start Menu", "Programs", "Startup",
    )

    print("[1/6] Stop old processes (avoid file-in-use on upgrade) ...")
    for exe in ("hw_float.exe", "hw_logger.exe"):
        subprocess.run(["taskkill", "/IM", exe, "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("      Old float/logger stopped (if any).")

    print("[2/6] Prepare target folder: %s" % dest)
    os.makedirs(os.path.join(dest, "logs"), exist_ok=True)

    print("[3/6] Copy application files ...")
    # Bundled files live under _payload inside _MEIPASS (see make_setup.py).
    # When running from source, fall back to the staging folder next to this script.
    payload = os.path.join(src, "_payload")
    if not os.path.isdir(payload):
        alt = os.path.join(os.path.dirname(os.path.abspath(__file__)), "staging")
        if os.path.isdir(alt):
            payload = alt
    copied = 0
    for name in os.listdir(payload):
        s = os.path.join(payload, name)
        d = os.path.join(dest, name)
        if os.path.isdir(s):
            if os.path.exists(d):
                shutil.rmtree(d)
            shutil.copytree(s, d)
        else:
            shutil.copy2(s, d)
        copied += 1
    print("      %d items copied." % copied)

    print("[4/6] Register autostart entry ...")
    os.makedirs(startup, exist_ok=True)
    autostart_src = os.path.join(payload, "autostart.bat")
    if os.path.exists(autostart_src):
        shutil.copy2(autostart_src, os.path.join(startup, "HWMonitor.bat"))
        print("      Startup entry installed.")
    else:
        print("      (autostart.bat not found, skipped)")

    print("[5/6] Register uninstall entry (Settings / Control Panel) ...")
    try:
        import winreg
        key = winreg.CreateKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Uninstall\HWMonitorBar",
        )
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.1")
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, AUTHOR)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, dest)
        winreg.SetValueEx(
            key, "UninstallString", 0, winreg.REG_SZ,
            '"%s"' % os.path.join(dest, "uninstall.bat"),
        )
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
        winreg.CloseKey(key)
        print("      Uninstall entry registered.")
    except Exception as exc:
        print("      (uninstall entry skipped: %s)" % exc)

    print("[6/6] Launch %s ..." % APP_NAME)
    for exe in ("LibreHardwareMonitor.exe", "hw_logger.exe", "hw_float.exe"):
        path = os.path.join(dest, exe)
        if os.path.exists(path):
            try:
                subprocess.Popen([path], cwd=dest,
                                 creationflags=0x00000008)  # DETACHED_PROCESS
            except Exception as exc:
                print("      failed to start %s: %s" % (exe, exc))
    print()
    print("Done! Look at the top of your desktop for the temperature bar.")
    print("Tray icon: double-click = show/hide, right-click = menu.")
    print("Uninstall: run uninstall.bat in the install folder.")
    print()
    input("Press Enter to close ...")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("INSTALL FAILED: %s" % exc)
        import traceback
        traceback.print_exc()
        input("Press Enter to close ...")
