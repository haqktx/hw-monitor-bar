# -*- coding: utf-8 -*-
"""Create a GitHub Release and upload the installer. Token via GH_TOKEN env."""
import json
import os
import ssl
import urllib.request

TOKEN = os.environ["GH_TOKEN"]
REPO = "haqktx/hw-monitor-bar"
EXE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "HWMonitor-Setup.exe")
CTX = ssl._create_unverified_context()  # Watt Toolkit MITM cert workaround
HEADERS = {
    "Authorization": "token " + TOKEN,
    "Accept": "application/vnd.github+json",
    "User-Agent": "hw-monitor-bar-publisher",
}

NOTES = """## 硬件温度监控长条 v1.0.1（修复版）

桌面顶部一条半透明长条，实时显示 CPU / 显卡 / 内存 / 主板 / 硬盘 / 网卡温度与负载，
每 30 秒写一次 CSV 日志。纯本地运行，不联网、不上传。

> 署名：清科通信-杜
> 鸣谢：workbuddy-Hy4 flash · LibreHardwareMonitor 开源项目（底层传感器采集核心）

### v1.0.1 修复内容
- 修复打包版 CSV 日志误写入临时目录导致丢失的问题
- 修复重复启动导致双悬浮窗 / 多日志进程（加单实例锁）
- 修复"控制面板卸载"无效（补卸载注册表项）
- 安装前自动结束旧进程，避免升级时文件占用
- CPU / 显卡 / 硬盘型号改为动态读取真实硬件名（不再写死）
- 卸载脚本一并清理禁用启动项

### 系统要求
**Windows 10 / 11（64 位）**。界面基于 PySide6 / Qt6，不支持 Win7 / 8 / 8.1；
在 Win7 上会直接启动失败，并非安装包损坏。

### 安装
下载下方 `HWMonitor-Setup.exe`，双击运行即可。安装到 `%LOCALAPPDATA%\\HWMonitor`，
自动写开机启动项。卸载：运行安装目录里的 `uninstall.bat`。

SmartScreen 提示"未知发布者"属正常（未购买代码签名证书），选"更多信息 → 仍要运行"。

### 两种显示模式（右键长条或托盘图标切换，自动记忆）
- **全屏显示模式**（默认）：长条持续置顶，每 300ms 重钉顶层、不抢游戏焦点
- **无边框模式**：全屏游戏时自动隐藏让路，退出全屏恢复

### 重要说明
真·DX 独占全屏属于系统级限制，任何普通窗口都无法置顶其上。
本工具坚持不注入游戏进程（不碰反作弊兼容风险），请在游戏显示设置里改用
**无边框窗口化 / Borderless Windowed**，画面同样铺满屏幕，长条即可正常显示。

详见仓库 README.md / DEVELOPMENT.md / DISCLAIMER.md。
"""


def request(url, method="GET", data=None, headers=None):
    h = dict(HEADERS)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    with urllib.request.urlopen(req, context=CTX, timeout=300) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def main():
    payload = {
        "tag_name": "v1.0.1",
        "name": "v1.0.1 - 修复版",
        "body": NOTES,
        "draft": False,
        "prerelease": False,
    }
    status, rel = request(
        "https://api.github.com/repos/%s/releases" % REPO,
        "POST", json.dumps(payload).encode("utf-8"),
        {"Content-Type": "application/json"},
    )
    print("Release created: HTTP %s" % status)
    print("HTML URL: %s" % rel.get("html_url"))
    upload_url = rel["upload_url"].split("{")[0] + "?name=HWMonitor-Setup.exe"
    print("Uploading installer (%.1f MB) ..." % (os.path.getsize(EXE) / 1024 / 1024))
    with open(EXE, "rb") as f:
        data = f.read()
    st, asset = request(
        upload_url, "POST", data,
        {"Content-Type": "application/octet-stream",
         "Content-Length": str(len(data))},
    )
    print("Asset uploaded: HTTP %s" % st)
    print("Asset name: %s, size: %s, downloads: %s" % (
        asset.get("name"), asset.get("size"), asset.get("download_count")))
    print("DONE: %s" % rel.get("html_url"))


if __name__ == "__main__":
    main()
