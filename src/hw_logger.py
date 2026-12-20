# -*- coding: utf-8 -*-
"""硬件温度/状态日志采集器 —— 静默后台运行，定时从 LHM 拉数据写 CSV"""
import urllib.request, json, re, os, sys, time, datetime, ctypes

API = "http://127.0.0.1:8085/data.json"
# PyInstaller --onefile 下 __file__ 指向临时解压目录 %TEMP%\_MEIxxxx，
# 日志必须落在 exe 旁边，否则退出后 CSV 随临时目录一起蒸发。
if getattr(sys, "frozen", False):
    BASE = os.path.dirname(sys.executable)
else:
    BASE = os.path.dirname(os.path.abspath(__file__))
LOGDIR = os.path.join(BASE, "logs")
INTERVAL = 30  # 采样间隔（秒）

def num(v):
    m = re.search(r"-?[\d.]+", str(v or ""))
    return float(m.group()) if m else None

def flat(node, m=None):
    if m is None: m = {}
    if node.get("SensorId"): m[node["SensorId"]] = node.get("Value")
    for c in node.get("Children", []): flat(c, m)
    return m

def nic_speed(root):
    dl = ul = None
    def walk(n):
        nonlocal dl, ul
        sid = n.get("SensorId", "")
        if "/nic/" in sid and sid.endswith("/throughput/8"): dl = num(n.get("Value"))
        if "/nic/" in sid and sid.endswith("/throughput/7"): ul = num(n.get("Value"))
        for c in n.get("Children", []): walk(c)
    walk(root)
    return dl, ul

FIELDS = [
    "time", "CPU温度", "CCD温度", "CPU负载", "CPU频率", "CPU功耗",
    "GPU温度", "显存温度", "GPU负载", "GPU功耗",
    "内存温度", "内存占用", "主板温度",
    "SSD9100", "SSD990", "Intel480G",
    "下载KBs", "上传KBs", "总功耗",
]

def sample():
    with urllib.request.urlopen(API, timeout=4) as r:
        root = json.load(r)
    m = flat(root)
    g = lambda sid: num(m.get(sid))
    dl, ul = nic_speed(root)
    cpu_p = g("/amdcpu/0/power/0") or 0
    gpu_p = g("/gpu-nvidia/0/power/0") or 0
    return {
        "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "CPU温度": g("/amdcpu/0/temperature/2"),
        "CCD温度": g("/amdcpu/0/temperature/3"),
        "CPU负载": g("/amdcpu/0/load/0"),
        "CPU频率": g("/amdcpu/0/clock/1"),
        "CPU功耗": cpu_p,
        "GPU温度": g("/gpu-nvidia/0/temperature/0"),
        "显存温度": g("/gpu-nvidia/0/temperature/3"),
        "GPU负载": g("/gpu-nvidia/0/load/0"),
        "GPU功耗": gpu_p,
        "内存温度": g("/memory/dimm/1/temperature/0"),
        "内存占用": g("/ram/load/0"),
        "主板温度": g("/lpc/nct6701d/0/temperature/1"),
        "SSD9100": g("/nvme/1/temperature/0"),
        "SSD990": g("/nvme/2/temperature/0"),
        "Intel480G": g("/ssd/0/temperature/0"),
        "下载KBs": dl, "上传KBs": ul,
        "总功耗": round(cpu_p + gpu_p, 1),
    }

def acquire_single_instance(name):
    """Windows 单实例锁：已有实例返回 None；否则返回需保持引用的 mutex 句柄。"""
    if os.name != "nt":
        return True
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    k32.CreateMutexW.restype = ctypes.c_void_p
    h = k32.CreateMutexW(None, True, name)
    if not h or ctypes.get_last_error() == 183:  # ERROR_ALREADY_EXISTS
        if h:
            k32.CloseHandle(h)
        return None
    return h


def main():
    if acquire_single_instance("HWMonitorLogger_SingleInstance_v1") is None:
        return  # 已有日志实例在跑，避免多进程同时写坏 CSV
    os.makedirs(LOGDIR, exist_ok=True)
    while True:
        path = os.path.join(LOGDIR, "hw_%s.csv" % datetime.date.today().isoformat())
        new = not os.path.exists(path)
        try:
            row = sample()
            with open(path, "a", encoding="utf-8-sig", newline="") as f:
                if new:
                    f.write(",".join(FIELDS) + "\n")
                f.write(",".join("" if row[k] is None else str(row[k]) for k in FIELDS) + "\n")
        except Exception:
            pass  # LHM 没起来就跳过这一轮，不写坏数据
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
