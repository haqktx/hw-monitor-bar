# 第三方组件许可

本项目打包分发时包含以下第三方开源组件，其版权与许可归各自作者所有：

## LibreHardwareMonitor 0.9.6
- 许可：**MPL-2.0**（Mozilla Public License 2.0）
- 项目：https://github.com/LibreHardwareMonitor/LibreHardwareMonitor
- 用途：底层传感器采集与本地 Web Server（127.0.0.1:8085）
- 说明：本软件按 MPL-2.0 要求随附其源码获取地址，未修改其源码。

## PawnIO
- 许可：**GPL-3.0**
- 项目：https://github.com/librehardwaremonitor/PawnIO
- 用途：AMD 平台功耗/频率传感器驱动（可选组件）
- 说明：安装包不包含 PawnIO 驱动本体，需用户按需自行安装。

## PySide6（源码版运行依赖）
- 许可：**LGPL-3.0 / GPL-3.0 / 商业许可**（Qt for Python）
- 项目：https://doc.qt.io/qtforpython/
- 用途：悬浮长条 UI（仅源码运行/打包时需要，最终用户无需安装）
- 说明：打包为 exe 时按 LGPL 动态链接方式使用。

## 其他
- 本项目 Python 标准库部分遵循 Python Software Foundation License。
- iexpress 为 Microsoft Windows 系统自带工具，仅用于生成安装包，不随软件分发。

如需合规分发第三方组件源码，请访问上述项目主页获取。
