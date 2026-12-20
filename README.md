# 硬件温度监控条（HW Monitor Bar）

> **署名 / Author**：清科通信-杜
> **鸣谢 / Thanks**：workbuddy-Hy4 flash · LibreHardwareMonitor 开源项目（底层传感器采集核心）

> **接定制 / Custom Work**：承接 Windows 小工具定制开发，**免费咨询**。国内扫下方微信二维码，或发邮件至 **280061918@qq.com**（全球通用）。
> *Open for custom Windows utility projects. **Free consultation** — scan the WeChat QR below (China) or email 280061918@qq.com (worldwide).*

一个常驻桌面的**硬件温度监控小工具**：顶部一条横向长条，实时显示 CPU / 显卡 / 内存 / 主板 / 硬盘 / 网卡六大项的温度与负载，同时每 30 秒把数据写入 CSV 日志。开机自启，纯本地运行，不联网、不上传。

![长条预览](docs/preview.png)

<details>
<summary>微信二维码（点击展开 / WeChat QR — click to expand）</summary>

![微信二维码](docs/wechat-qr.png)

</details>

## 更新日志

### v1.0.1（修复版）
本次为稳定性修复版，针对实际使用中发现的问题：

- **修复日志丢失**：打包版 CSV 日志原先误写入临时目录，退出后消失；现在固定写到安装目录 `logs\`
- **修复双悬浮窗 / 多日志进程**：加入单实例锁，重复启动只保留一个实例
- **修复卸载入口**：补齐卸载注册表项，现在可在「设置 → 应用」里正常卸载
- **升级更稳**：安装前自动结束旧进程，避免文件占用导致升级失败
- **硬件型号动态识别**：CPU / 显卡 / 硬盘不再写死型号，改为读取真实硬件名称（如 `9100PRO / 990PRO / Intel`）
- **托盘菜单刷新**：切换显示模式后勾选状态实时更新
- 卸载脚本同步清理被禁用的旧启动项

> v1.0.0 为首发版；如需从旧版升级，直接运行新安装包即可，会自动结束旧进程并覆盖。

## 功能

- **桌面悬浮长条**：半透明、置顶、可拖动；不进任务栏、不进 Alt+Tab，只在系统托盘留一个图标
- **两种显示模式**（右键长条或托盘图标 → 显示模式 → 二选一，自动保存；两种模式外观相同，都是无边框长条，只在全屏时行为不同）：
  - `全屏显示模式`（默认）：长条持续置顶，游戏全屏时也浮在画面上方，边玩边看温度；每 300ms 重钉一次顶层、不抢游戏焦点
  - `无边框模式`：全屏游戏时自动隐藏让路，退出全屏恢复（想要这个就在菜单里切过去）
  - 注（重要）：真·DX 独占全屏（Exclusive Fullscreen）时游戏绕过桌面合成器，任何普通窗口都盖不住——这不是本工具的 bug。**解法：在游戏的显示设置里把全屏模式改成「无边框窗口化 / Borderless Windowed」**，画面照样铺满整屏，长条即可正常置顶显示。本工具坚持不注入游戏进程、不挂钩渲染层，兼容反作弊。
- **温度为主**：CPU、CCD、显卡、显存、内存、主板、三块硬盘温度一目了然
  - `< 50°C` 绿色 · `50~70°C` 黄色 · `> 70°C` 红色
- **自动日志**：每 30 秒采样，写入 `logs\hw_YYYY-MM-DD.csv`（CSV 共 19 列 = 时间戳 + 18 项指标）
- **开机自启**：安装后自动加入启动项，无需手动开
- **低资源占用**：后端 LibreHardwareMonitor 空闲占用极低，不录屏、不截图、不影响游戏帧率

## 系统要求

- **Windows 10 / 11（仅 64 位）**。界面基于 PySide6 / Qt6，官方明确不支持 Windows 7 / 8 / 8.1；Python 3.13 亦不支持 Win7。在 Win7 上运行会直接启动失败，这不是安装包损坏。若必须支持 Win7，需将界面层改用 PySide2 / Qt5.15 并把 Python 降到 3.8 重新打包（属于另立项目）。
- 依赖 PawnIO 驱动读取 CPU/主板传感器（安装后首次运行可能需要管理员权限初始化一次）。

## 数据来源与依赖

本工具是"壳"，真正读传感器的是开源项目 **LibreHardwareMonitor**（随安装包附带，绿色版无需单独安装）：

| 组件 | 版本 | 许可 | 作用 |
|---|---|---|---|
| LibreHardwareMonitor | 0.9.6 | MPL-2.0 | 传感器采集 + 本地 Web Server (8085) |
| PawnIO | - | GPL-3.0 | AMD 平台功耗/频率读取驱动（可选，需单独安装） |
| hw_float | - | MIT（本项目） | 悬浮长条显示 |
| hw_logger | - | MIT（本项目） | CSV 日志采集 |

> AMD 平台若功耗/频率显示为 0，需安装 [PawnIO](https://github.com/librehardwaremonitor/PawnIO) 并以管理员身份重启一次。Intel 或仅看温度可忽略。

## 安装

1. 下载 `HWMonitor-Setup.exe`，双击运行（如被 SmartScreen 拦截，选"更多信息 → 仍要运行"）
2. 安装器会把程序解压到 `%LOCALAPPDATA%\HWMonitor` 并注册开机自启，完成后自动启动
3. 桌面顶部出现长条，右下角托盘出现图标；长条始终置顶
4. 程序为绿色安装，不写系统目录、不需要管理员权限

**卸载**：`设置 → 应用 → 安装的应用 → HW Monitor Bar → 卸载`（或控制面板 → 程序和功能），也可直接运行安装目录下的 `uninstall.bat`。

## 使用

- **拖动**：鼠标左键按住长条拖到任意位置
- **显隐**：双击右下角托盘图标
- **菜单**：右键长条 / 右键托盘图标 → 显示长条 / 显示模式（二选一）/ 退出
- **模式持久化**：选择写入安装目录的 `hw_float_options.json`，下次启动自动恢复
- **看日志**：`安装目录\logs\hw_YYYY-MM-DD.csv`，Excel 直接打开
- **自定义**：修改传感器映射见 `src\hw_float.py` / `src\hw_logger.py`

## 传感器适配（重要）

不同主板的传感器 ID 不同。本版本预设针对以下平台：

- CPU：AMD Ryzen（`/amdcpu/0/temperature/2`）
- 显卡：NVIDIA（`/gpu-nvidia/0/temperature/0`）
- 内存：`/memory/dimm/1/temperature/0`
- 主板：`/lpc/nct6701d/0/temperature/1`
- 硬盘：`/nvme/1`、`/nvme/2`、`/ssd/0`
- 网卡：`/nic/.../throughput/7`、`/8`

若你的机器某项显示 `--`，说明传感器 ID 不匹配。打开浏览器访问 `http://127.0.0.1:8085/data.json`，搜索对应关键词找到真实 ID，改 `src` 里对应路径即可（改源码版需要 Python 环境；exe 版需重新打包）。

## 从源码运行

```bash
# 需要 Python 3.10+
pip install PySide6
python hw_logger.py    # 另一个终端
python hw_float.py
# 同时启动 LHM（app\LibreHardwareMonitor.exe）并在配置里开启 Web Server 8085
```

## 目录结构

```
release/
├─ app/                    # LHM 运行时（随安装包安装）
├─ src/                    # 本项目 Python 源码
├─ build/                  # 打包脚本（PyInstaller；install.bat 为遗留文件，勿用）
├─ README.md               # 本说明
├─ LICENSE                 # MIT 许可
└─ DISCLAIMER.md           # 免责声明
```

## 许可与免责

本项目源码采用 **MIT License**，但附带的 LibreHardwareMonitor、PawnIO 等第三方组件遵循各自许可（见 `LICENSE-THIRD-PARTY.md`）。使用前请阅读 `DISCLAIMER.md`。

### 免费二次开发

源码完全开放，**免费 Fork / 修改 / 商用**，无需付费、无需单独授权，保留原署名即可。想改传感器映射、加功能、做自己的版本，随便拿去用。

*Free for fork / modification / commercial use under MIT. No fee, no separate permission needed — just keep the original credit.*

## 支持本项目 / Support

如果这个小工具帮到了你，欢迎**自愿赞助**——请我喝杯咖啡即可，完全自愿，不影响任何功能。

*If this tool helps you, feel free to **voluntarily support** the project — a coffee is enough. Totally optional; no feature is gated.*

**微信赞赏码 / WeChat Donation QR**（金额随意，付款时可点「其他金额」自定；单笔上限 200 元）

![微信赞赏码](docs/donate-qr.png)

> 海外朋友如无法使用微信，也可通过邮箱 280061918@qq.com 联系。
> *Overseas users who cannot use WeChat can reach me at 280061918@qq.com.*

---

Made with 摸鱼时间 & 一杯咖啡。温度看红了记得让风扇转快点。
