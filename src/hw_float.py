# -*- coding: utf-8 -*-
"""硬件监控原生悬浮窗 - 横向长条版 - PySide6 置顶，一行排开，不依赖浏览器.

两种显示模式（托盘菜单二选一，持久化到 hw_float_options.json）：
  - frameless          无边框模式：半透明无边框长条，全屏游戏时自动隐藏让路
  - fullscreen_visible 全屏显示模式：长条始终置顶，全屏游戏时也浮在画面上方
"""
import sys, os, json, re, ctypes, urllib.request
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QCursor, QIcon, QPainter, QColor, QPixmap, QGuiApplication
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QFrame,
                               QVBoxLayout, QHBoxLayout, QSystemTrayIcon, QMenu)

API = "http://127.0.0.1:8085/data.json"

MODE_FRAMELESS = "frameless"
MODE_FULLSCREEN = "fullscreen_visible"
MODE_LABELS = {MODE_FRAMELESS: "无边框模式（全屏时隐藏）",
               MODE_FULLSCREEN: "全屏显示模式（游戏时也置顶）"}

# ---- 选项持久化 ----
def opt_path():
    base = os.path.dirname(os.path.abspath(sys.argv[0]))
    if getattr(sys, "frozen", False):  # PyInstaller onefile
        base = os.path.dirname(sys.executable)
    return os.path.join(base, "hw_float_options.json")

DEFAULTS = {"mode": MODE_FULLSCREEN}

def load_opts():
    try:
        with open(opt_path(), "r", encoding="utf-8") as f:
            data = json.load(f)
        mode = data.get("mode", MODE_FRAMELESS)
        return {"mode": mode if mode in MODE_LABELS else MODE_FRAMELESS}
    except Exception:
        return dict(DEFAULTS)

def save_opts(opts):
    try:
        with open(opt_path(), "w", encoding="utf-8") as f:
            json.dump(opts, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

# ---- Win32 置顶增强（对抗全屏窗口抢占顶层）----
HWND_TOPMOST = -1
SWP_NOMOVE, SWP_NOSIZE, SWP_SHOWWINDOW, SWP_NOACTIVATE = 0x0001, 0x0002, 0x0040, 0x0010

def force_topmost(widget):
    """把窗口钉到最顶层，抵抗全屏游戏的置顶抢占。
    加 SWP_NOACTIVATE：只改 Z 序不抢键盘焦点，避免游戏失焦。"""
    try:
        u = ctypes.windll.user32
        hwnd = int(widget.winId())
        u.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                       SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW | SWP_NOACTIVATE)
    except Exception:
        pass

def foreground_is_fullscreen():
    """前台窗口是否覆盖整个屏幕（近似全屏独占/无边框窗口）。"""
    try:
        u = ctypes.windll.user32
        hwnd = u.GetForegroundWindow()
        if not hwnd:
            return False
        rect = ctypes.wintypes.RECT()
        if not u.GetWindowRect(hwnd, ctypes.byref(rect)):
            return False
        w, h = rect.right - rect.left, rect.bottom - rect.top
        for s in QGuiApplication.screens():
            g = s.geometry()
            if abs(w - g.width()) < 8 and abs(h - g.height()) < 8:
                return True
        return False
    except Exception:
        return False

def num(v):
    m = re.search(r"-?[\d.]+", str(v or ""))
    return float(m.group()) if m else None

def flat(node, m=None):
    if m is None: m = {}
    if node.get("SensorId"): m[node["SensorId"]] = node.get("Value")
    for c in node.get("Children", []): flat(c, m)
    return m

def hardware_names(root):
    """从 LHM 树里提取真实 CPU / GPU 型号名，避免写死型号在别人机器上显示错。
    LHM 路径形如 /Sensor/主机/AMD Ryzen 7 9800X3D/Temperatures/Core (Tctl/Tdie)，
    型号在目标传感器路径的倒数第三段，直接取路径段比按 Children 猜可靠。"""
    found = {"cpu": None, "gpu": None}
    for target, key in (("/amdcpu/0/load/0", "cpu"),
                        ("/intelcpu/0/load/0", "cpu"),
                        ("/gpu-nvidia/0/temperature/0", "gpu"),
                        ("/gpu-amd/0/temperature/0", "gpu")):
        segs = _sensor_path_segments(root, target)
        if not segs:
            continue  # 本机无此硬件（如无 Intel CPU / AMD GPU）
        # 路径形如 ['Sensor','主机','AMD Ryzen 7 9800X3D','Temperatures','Core (Tctl/Tdie)']
        for seg in segs:
            if any(kw in seg.lower() for kw in ("ryzen", "intel", "core", "geforce", "radeon", "nvidia", "threadripper")):
                if not found[key]:
                    found[key] = seg
                break
    return found

def _sensor_path_segments(node, target_sid, path=None):
    """返回目标传感器从根到叶的 Text 段列表。"""
    if path is None:
        path = []
    path = path + [str(node.get("Text") or "")]
    if str(node.get("SensorId") or "") == target_sid:
        return path
    for c in node.get("Children", []):
        r = _sensor_path_segments(c, target_sid, path)
        if r:
            return r
    return None

def sensor_parent_name(node, target_sid, path=""):
    """按 SensorId 找到其所在硬件节点的名称（如 Samsung SSD 990 PRO 1TB）。"""
    p = path or str(node.get("Text") or "")
    sid = str(node.get("SensorId") or "")
    if sid == target_sid:
        return p.strip().split("/")[-1].strip()
    for c in node.get("Children", []):
        found = sensor_parent_name(c, target_sid, p + "/" + str(c.get("Text") or ""))
        if found:
            return found
    return None

def tcolor(t):
    if t is None: return "#8f9bb5"
    if t >= 70: return "#f87171"
    if t >= 50: return "#facc15"
    return "#4ade80"

def fmt(n, d=0):
    if n is None: return "--"
    return str(int(n)) if abs(n - int(n)) < 1e-9 else f"{n:.{d}f}"

class Cell(QFrame):
    """长条中的一格：名称(小) / 大数值 / 指标(小)"""
    def __init__(self, icon, name):
        super().__init__()
        self.setStyleSheet("QFrame{background:transparent;border:0;}")
        v = QVBoxLayout(self); v.setContentsMargins(2, 0, 2, 0); v.setSpacing(1)
        self.name = QLabel(f"{icon} {name}")
        self.name.setStyleSheet("color:#8f9bb5;font-size:10.5px;border:0;")
        self.val = QLabel("--")
        self.val.setFont(QFont("Microsoft YaHei", 17, QFont.Bold))
        self.meta = QLabel("")
        self.meta.setStyleSheet("color:#6f7b96;font-size:9.5px;border:0;")
        v.addWidget(self.name); v.addWidget(self.val); v.addWidget(self.meta)

    def setVal(self, v, suffix="°C", color=None):
        self.val.setText(f"{fmt(v,1)}{suffix}")
        self.val.setStyleSheet(f"color:{color or tcolor(v)};")

class Win(QWidget):
    def __init__(self):
        super().__init__()
        self.opts = load_opts()
        # 两种模式统一无边框长条外观；区别只在全屏时隐藏(frameless)还是置顶(fullscreen_visible)
        # Qt.Tool: 只驻托盘，不进任务栏 / Alt+Tab，避免多出一个 pythonw 图标
        flags = Qt.WindowStaysOnTopHint | Qt.Tool | Qt.FramelessWindowHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(1270, 78)
        self.setStyleSheet("""
            QWidget{background:rgba(18,20,28,0.94);
                    border:1px solid rgba(120,140,190,0.28);border-radius:12px;}
        """)
        self.drag = None
        self.user_hidden = False   # 用户主动隐藏（模式切换时不擅自恢复）
        self.was_fullscreen = False

        root = QHBoxLayout(self); root.setContentsMargins(16, 6, 16, 6); root.setSpacing(0)

        self.cpu  = Cell("🔧", "处理器")
        self.gpu  = Cell("🎮", "显卡")
        self.ram  = Cell("📊", "内存")
        self.mb   = Cell("⚡", "主板/总功率")
        self.names_filled = False   # 真实型号名只填一次
        self.disk = Cell("💾", "硬盘")
        self.net  = Cell("🌐", "网卡")
        self.status = QLabel("●"); self.status.setStyleSheet("color:#4ade80;font-size:12px;border:0;")
        self.status.setAlignment(Qt.AlignCenter)

        for i, c in enumerate([self.cpu, self.gpu, self.ram, self.mb, self.disk, self.net]):
            c.setMinimumWidth(196)
            root.addWidget(c)
            if i < 5:
                sep = QFrame(); sep.setFrameShape(QFrame.VLine)
                sep.setStyleSheet("color:rgba(120,140,190,0.18);margin:6px 8px;")
                root.addWidget(sep)
        root.addWidget(self.status)

        # 托盘 + 菜单
        self.tray = QSystemTrayIcon(self.make_tray_icon(), self)
        self.tray.setToolTip("硬件温度监控（双击显隐 / 右键菜单）")
        self.tray.setContextMenu(self.build_menu())
        self.tray.activated.connect(self.on_tray)
        self.tray.show()

        self.timer = QTimer(self); self.timer.timeout.connect(self.refresh)
        self.timer.start(2000)
        self.fs_timer = QTimer(self); self.fs_timer.timeout.connect(self.check_fullscreen)
        self.fs_timer.start(300)   # 300ms 重钉一次，抢在全屏游戏置顶之前压回去
        self.refresh()

    def mode(self):
        return self.opts.get("mode", MODE_FRAMELESS)

    def build_menu(self):
        m = QMenu()
        m.setStyleSheet("QMenu{background:#1a1d28;color:#dfe4f0;border:1px solid #3a4160;border-radius:6px;padding:4px;}QMenu::item{padding:6px 18px;}QMenu::item:selected{background:#2a3350;}")
        m.addAction("显示长条", self.show_panel)
        m.addSeparator()
        mode_menu = m.addMenu("显示模式")
        self.mode_actions = {}
        for key in (MODE_FRAMELESS, MODE_FULLSCREEN):
            a = mode_menu.addAction(MODE_LABELS[key])
            a.setCheckable(True)
            a.setChecked(self.mode() == key)
            a.triggered.connect(lambda checked=False, k=key: self.set_mode(k))
            self.mode_actions[key] = a
        m.addSeparator()
        m.addAction("退出", self.quit_app)
        return m

    def set_mode(self, key):
        if key not in MODE_LABELS or key == self.mode():
            return
        self.opts["mode"] = key
        save_opts(self.opts)
        flags = Qt.WindowStaysOnTopHint | Qt.Tool | Qt.FramelessWindowHint
        was_visible = self.isVisible()
        self.setWindowFlags(flags)
        self.was_fullscreen = False
        if was_visible:
            self.show(); self.raise_(); force_topmost(self)
        elif not self.user_hidden:
            self.show_panel()
        # 重建托盘菜单，让"显示模式"的勾选状态跟着新模式刷新
        self.tray.setContextMenu(self.build_menu())

    def check_fullscreen(self):
        fs = foreground_is_fullscreen()
        if self.mode() == MODE_FULLSCREEN:
            # 全屏显示模式：窗口持续钉顶层，游戏全屏时也浮在画面上
            if self.isVisible():
                force_topmost(self)
            if fs and self.isHidden() and not self.user_hidden:
                self.show(); force_topmost(self)
            self.was_fullscreen = fs
            return
        # 无边框模式：全屏时自动隐藏让路，退出全屏恢复
        if fs and not self.was_fullscreen:
            self.was_fullscreen = True
            if self.isVisible():
                self.hide()
        elif not fs and self.was_fullscreen:
            self.was_fullscreen = False
            if not self.user_hidden:
                self.show_panel()

    def make_tray_icon(self):
        pix = QPixmap(32, 32); pix.fill(QColor(20, 22, 32))
        p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
        p.setBrush(QColor(74, 222, 128)); p.setPen(Qt.NoPen); p.drawEllipse(11, 6, 10, 10)
        p.setBrush(QColor(248, 113, 113)); p.drawPie(6, 14, 20, 14, 0, 180 * 16)
        p.end(); return QIcon(pix)

    def show_panel(self):
        self.user_hidden = False
        if self.mode() == MODE_FRAMELESS and foreground_is_fullscreen():
            return   # 无边框模式下正全屏，不强行显示挡游戏
        self.show(); self.raise_()
        if self.mode() == MODE_FULLSCREEN:
            force_topmost(self)

    def on_tray(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            if self.isHidden():
                self.show_panel()
            else:
                self.user_hidden = True
                self.hide()

    def quit_app(self):
        self.tray.hide(); QApplication.instance().quit()

    def contextMenuEvent(self, e):
        self.build_menu().exec(e.globalPos())

    def closeEvent(self, e):
        e.ignore(); self.user_hidden = True; self.hide()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag = e.globalPosition().toPoint() - self.pos()
            self.setCursor(QCursor(Qt.ClosedHandCursor))
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):
        if self.drag is not None:
            self.move(e.globalPosition().toPoint() - self.drag)
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):
        self.drag = None; self.unsetCursor(); super().mouseReleaseEvent(e)

    def refresh(self):
        try:
            req = urllib.request.Request(API, headers={"Cache-Control": "no-cache"})
            with urllib.request.urlopen(req, timeout=3) as r:
                root = json.load(r)
            m = flat(root); g = lambda sid: num(m.get(sid))
            self.status.setText("●"); self.status.setStyleSheet("color:#4ade80;font-size:12px;border:0;")

            # 首次刷新时用 LHM 报告的真实型号替换通用标签（避免写死型号在别人机器上显示错）
            if not self.names_filled:
                names = hardware_names(root)
                if names["cpu"]:
                    self.cpu.name.setText("🔧 " + names["cpu"])
                if names["gpu"]:
                    self.gpu.name.setText("🎮 " + names["gpu"])
                # 内存容量不动态算：LHM 报告的是可用容量（本机 61.7G），
                # 与标称 64G 有出入，写"内存"通用标签即可，避免显示奇怪数字。
                self.names_filled = True

            self.cpu.setVal(g("/amdcpu/0/temperature/2"))
            self.cpu.meta.setText(f"CCD {fmt(g('/amdcpu/0/temperature/3'))}° · {fmt(g('/amdcpu/0/load/0'),1)}% · {fmt(g('/amdcpu/0/power/0'),1)}W")

            self.gpu.setVal(g("/gpu-nvidia/0/temperature/0"))
            self.gpu.meta.setText(f"显存 {fmt(g('/gpu-nvidia/0/temperature/3'))}° · {fmt(g('/gpu-nvidia/0/load/0'))}% · {fmt(g('/gpu-nvidia/0/power/0'),1)}W")

            self.ram.setVal(g("/memory/dimm/1/temperature/0"))
            self.ram.meta.setText(f"占用 {fmt(g('/ram/load/0'),1)}% · 已用 {fmt(g('/ram/data/0'),1)}G")

            self.mb.setVal(g("/lpc/nct6701d/0/temperature/1"))
            cp = g("/amdcpu/0/power/0") or 0; gp = g("/gpu-nvidia/0/power/0") or 0
            self.mb.meta.setText(f"总功率 {fmt(cp+gp,1)}W")

            disk_sids = ["/nvme/1/temperature/0", "/nvme/2/temperature/0", "/ssd/0/temperature/0"]
            ds = []
            for i, sid in enumerate(disk_sids):
                # 优先用 LHM 路径里的真实盘名（含 SSD/HDD 的那段），取不到用通用名，
                # 杜绝写死品牌型号在别人机器上显示错。
                segs = _sensor_path_segments(root, sid) or []
                real = next((s for s in segs if any(k in s.lower()
                              for k in ("ssd", "hdd", "nvme", "disk"))), None)
                label = f"硬盘{i+1}"
                if real:
                    low = real.lower()
                    if "intel" in low:
                        label = "Intel"  # INTEL SSDSC2KB480G8 里的 480 是容量不是型号
                    else:
                        # 连型号后缀一起取：9100 PRO -> 9100PRO、990 PRO -> 990PRO
                        model = re.search(r"\d{3,4}\s*(?:PRO|EVO|PLUS|QVO|MAX)?", real, re.I)
                        label = re.sub(r"\s+", "", model.group()).upper() if model else real.split()[0][:8]
                ds.append((label, g(sid)))
            hottest = max((v for _, v in ds if v is not None), default=None)
            self.disk.setVal(hottest)
            self.disk.meta.setText(" ".join(f"{n} {fmt(v)}°" for n, v in ds))

            dl = ul = None
            def walk(n):
                nonlocal dl, ul
                sid = n.get("SensorId", "")
                if "/nic/" in sid and sid.endswith("/throughput/8"): dl = num(n.get("Value"))
                if "/nic/" in sid and sid.endswith("/throughput/7"): ul = num(n.get("Value"))
                for c in n.get("Children", []): walk(c)
            walk(root)
            self.net.setVal(dl, "KB/s", color="#4ade80")
            self.net.meta.setText(f"↑{fmt(ul,1)} KB/s · 无温度传感器")
        except Exception:
            self.status.setText("●"); self.status.setStyleSheet("color:#f87171;font-size:12px;border:0;")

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
    return h  # 保持引用，防止句柄被 GC 释放后锁失效


if __name__ == "__main__":
    _mutex = acquire_single_instance("HWMonitorFloat_SingleInstance_v1")
    if _mutex is None:
        sys.exit(0)  # 已有实例在跑，静默退出，避免双窗口
    app = QApplication(sys.argv)
    w = Win()
    scr = QGuiApplication.primaryScreen().availableGeometry()
    w.move((scr.width() - w.width()) // 2, 12)  # 顶部居中
    w.show()
    sys.exit(app.exec())
