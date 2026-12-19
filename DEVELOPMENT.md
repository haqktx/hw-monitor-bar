# 开发交接文档（给后来者与 AI 接续开发）

> **署名 / Author**：清科通信-杜
> **鸣谢 / Thanks**：workbuddy-Hy4 flash

> 本文是本项目的技术上下文存档。若要扩展功能，把这份文档提供给 AI 即可快速接续，
> 无需重新考古。文中已做脱敏处理，不含任何网络地址、账号凭据、个人路径与无关项目信息。

---

## 1. 一句话定位

一个 Windows 桌面**只读硬件温度监控工具**：后端 LibreHardwareMonitor（下称 LHM）开本地
Web Server，前端一个 PySide6 悬浮长条 + 一个 CSV 日志器，均打包为独立 exe，再用
PyInstaller 把安装器封成自解压安装包（HWMonitor-Setup.exe），开机自启、零后台上传。

## 2. 架构与数据流

```
[LHM 绿色版] --(本机 HTTP 127.0.0.1:8085/data.json)-->  [hw_float.exe  悬浮长条]
                              |                          [hw_logger.exe CSV 日志]
                              +--> 两者都只做 HTTP GET，纯只读
```
- LHM 配置 `LibreHardwareMonitor.config` 中 `runWebServerMenuItem=true`，保证重启后 8085 常开。
- 前端**不用浏览器**：直接用 urllib 拉 JSON，PySide6 原生窗口渲染。
- 三个进程由启动文件夹的 `HWMonitor.bat` 依次拉起（LHM → 等 3 秒 → logger + float）。

## 3. 文件清单与职责

| 文件 | 职责 |
|---|---|
| `src/hw_float.py` | 悬浮长条 UI：1270×78、置顶、可拖动、托盘菜单、温度色阶、两种显示模式（见下） |
| `src/hw_logger.py` | 每 30 秒采样 19 项写 `logs/hw_YYYY-MM-DD.csv`（utf-8-sig，Excel 可直接开） |
| `app/LibreHardwareMonitor.*` | LHM 0.9.6 绿色版全部运行文件（含语言子目录 de/es/fr/... 勿删） |
| `app/hw_float.exe` / `hw_logger.exe` | 上两个脚本用 PyInstaller 打成，最终用户无需 Python |
| `build/install.bat` | 备用安装入口（ iexpress 方案遗留，现由 setup_app.py 内嵌逻辑取代；保留供参考） |
| `build/uninstall.bat` | 结束进程、删启动项、删安装目录 |
| `build/autostart.bat` | 启动项模板，安装时 copy 到Startup；用 `%LOCALAPPDATA%` 避免硬编码用户路径 |
| `build/setup_app.py` | 安装器逻辑：读 `_payload` 内嵌文件 → 装到 `%LOCALAPPDATA%\HWMonitor` → 注册启动项 → 启动 |
| `build/make_setup.py` | PyInstaller 把 setup_app.py + `_payload` 打成 `HWMonitor-Setup.exe`（自解压安装器） |
| `build/staging/` | 安装器内嵌载荷：app 全部文件 + bat + 文档，全部平铺（打包时塞进 `_payload`） |

## 4. 传感器 ID 映射（扩展/适配的关键）

LHM 的 `data.json` 里每个传感器有唯一 `SensorId`。当前预设（AMD 平台 + NVIDIA 显卡）：

| 指标 | SensorId | 显示在 |
|---|---|---|
| CPU 温度 | `/amdcpu/0/temperature/2` | 长条主数值 |
| CCD 温度 | `/amdcpu/0/temperature/3` | CPU 副行 |
| CPU 负载 / 功耗 / 频率 | `/amdcpu/0/load/0` `/power/0` `/clock/1` | CPU 副行 / 总功耗 |
| GPU 温度 | `/gpu-nvidia/0/temperature/0` | 显卡主数值 |
| 显存温度 | `/gpu-nvidia/0/temperature/3` | 显卡副行 |
| GPU 负载 / 功耗 | `/gpu-nvidia/0/load/0` `/power/0` | 显卡副行 / 总功耗 |
| 内存温度 | `/memory/dimm/1/temperature/0` | 内存主数值 |
| 内存占用 / 已用 | `/ram/load/0` `/data/0` | 内存副行 |
| 主板温度 | `/lpc/nct6701d/0/temperature/1` | 主板主数值 |
| 硬盘温度 | `/nvme/1/temperature/0`、`/nvme/2/...`、`/ssd/0/...` | 硬盘格取最高温 |
| 网卡吞吐 | `/nic/.../throughput/7`(上传)、`/8`(下载) | 网卡格 |

**适配其它机器**：浏览器打开 `http://127.0.0.1:8085/data.json`，搜关键词找真实 ID，
改上面两个脚本里的 ID 字符串即可。某格显示 `--` 就是 ID 不匹配。

## 5. 两种显示模式（用户要求，托盘菜单二选一）

`hw_float.py` 的 `hw_float_options.json` 只有一项 `mode`，取值二选一：

| 模式 | 默认 | 行为 |
|---|---|---|
| `fullscreen_visible` 全屏显示模式 | ✅ | 无边框半透明长条；`fs_timer` 每 300ms 调 Win32 `SetWindowPos(HWND_TOPMOST, ..., SWP_NOACTIVATE)` 把窗口钉到最顶层，游戏全屏时也浮在画面上方；`SWP_NOACTIVATE` 只改 Z 序不抢键盘焦点，避免游戏失焦 |
| `frameless` 无边框模式 | | 同为无边框半透明长条（外观与上面一致）；检测全屏后 hide 让路、退出恢复（用户主动隐藏过则不恢复） |

> **坑：边框别跟模式绑一起**。早期把 `fullscreen_visible` 写成"去掉 Frameless（带系统边框）"，结果切到默认全屏显示模式后窗口顶上冒出一条系统标题栏（白边），跟"悬浮长条"的观感完全冲突。现已统一：**两种模式都带 `Qt.FramelessWindowHint`**，模式只控制全屏时的隐藏/置顶行为，与边框外观无关。

> **为什么默认是全屏显示模式**：早期默认是 `frameless`，结果全屏游戏时长条自动隐藏，用户以为坏了。改成默认全屏显示，开箱即见；想要全屏让路再去菜单切 `frameless`。

- 切换模式后 `setWindowFlags` 必须 `show()` 一次才生效。
- 真·DX 独占全屏仍可能压不住（系统级限制）：游戏绕过 DWM 直接写前台缓冲，普通窗口再怎么 topmost 都被刷掉。已明确决定**不采用 RTSS / MSI Afterburner 那类渲染层注入方案**（反作弊兼容风险，与"只读监控"定位冲突）。官方解法只有一条：让用户把游戏显示模式改成「无边框窗口化 / Borderless Windowed」，画面仍满屏但走 DWM 合成，长条即可置顶。文档对最终用户也如实写明这一点。
- 模式文件只在用户切换时才写盘，默认不生成，零残留（代码里 `DEFAULTS` 为 `fullscreen_visible`）。
- `show_panel()` 在 `frameless` 模式下也判断全屏，避免被强行唤出挡住游戏。

## 6. 关键实现细节（别踩过的坑别再踩）

1. **任务栏图标**：`hw_float.py` 的窗口标志必须是
   `Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool`。
   `Qt.Tool` 让窗口只驻托盘、不进任务栏和 Alt+Tab；漏了它任务栏会多一个 pythonw 图标。
2. **LHM Web Server 不接受 URL 查询参数**：`data.json?t=xxx` 会 404。
   用请求头 `Cache-Control: no-cache` 代替（`hw_float.py` 已这么写）。
3. **PyInstaller 打包 PySide6**：必须用 `--onefile --windowed`；Qt 平台插件 qwindows.dll
   会被 hook 自动收进去，产物约 46MB。别手动排除。打包命令见第 7 节。
4. **bat 编码**：`install.bat`/`autostart.bat`/`uninstall.bat` 全部纯 ASCII，避免中文
   乱码与 BOM 问题。需要中文提示就留给 README，别塞进 bat。
5. **启动项不要硬编码用户路径**：`autostart.bat` 用 `%LOCALAPPDATA%\HWMonitor`，
   安装时直接 copy，比 echo 逐行生成 bat 的转义（`^|`、`%%`）稳得多。
6. **GUI 进程不能用会等待的 shell 任务启动**：`pythonw hw_float.py` 永不退出，
   用后台 shell 跑会因超时报 exit 127（假失败，窗口其实起来了）。
   正确做法：PowerShell `Start-Process`，或交给启动项。
7. **AMD 功耗/频率为 0**：需装 PawnIO 驱动并以管理员重启一次；只读温度可忽略。

## 7. 已知限制

- 传感器 ID 硬编码，跨主板/Intel/其他显卡需手动适配（见第 4 节）。未来可扩展为按
  SensorId 前缀自动发现。
- 未做代码签名，SmartScreen 会提示"未知发布者"，属正常（购买证书可解）。
- LHM 语言子目录随包分发（de/es/fr/it/ja/pl/ru/sv/tr/zh-CN/zh-Hant），勿删。
- 悬浮条 win 定位：目前顶部居中，写死在 `hw_float.py` 末尾 `w.move(...)`。

## 8. 复现构建步骤

```bash
# 1) 装依赖（Python 3.10+）
pip install PySide6 pyinstaller

# 2) 打包两个脚本为 exe（输出到 app/）
pyinstaller --onefile --windowed --name hw_float  --distpath app --workpath build/pf --specpath build src/hw_float.py
pyinstaller --onefile --windowed --name hw_logger --distpath app --workpath build/pl --specpath build src/hw_logger.py

# 3) 组装 staging：app 全部 + build 的三个 bat + 四份文档，平铺到 build/staging/

# 4) 生成自解压安装包（PyInstaller 把 staging 内嵌为 _payload）
python build/make_setup.py        # 产出 HWMonitor-Setup.exe

# 5) 验证：双击 setup.exe -> 安装器把 _payload 复制到 %LOCALAPPDATA%\HWMonitor，
#    启动项写入，桌面顶部出现长条。卸载运行安装目录内 uninstall.bat。
```

## 9. 扩展方向（后来者可以从这里下手）

- **自动发现传感器**：遍历 data.json 按 `Temperature` 类型 + 关键词匹配，去掉硬编码 ID
- **多平台**：Intel CPU（`/intelcpu/...`）、AMD 显卡（`/gpu-amd/...`）的 ID 分支
- **阈值告警**：温度超阈值时托盘图标变色/桌面通知（复用已有 `tcolor()`）
- **历史曲线**：读 CSV 用 matplotlib 画图（可复用 hwmonitor 早期 HTML 面板的思路）
- **设置面板**：采样间隔、窗口位置、色阶阈值做成可配置项（目前写死在源码常量）
- **多语言**：README 现有中英混排，可抽 i18n

---

*文档随项目更新；改了架构/传感器/构建方式时请同步修订本文。*
