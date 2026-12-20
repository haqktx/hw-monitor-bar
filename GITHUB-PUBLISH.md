# 发布到 GitHub（照抄即可）

本项目已整理好，可直接发到 GitHub。按下面步骤操作。

## 1. 新建仓库

- 仓库名建议：`hw-monitor-bar`（或你喜欢的名字）
- 描述：`桌面硬件温度监控长条 - 开源、免费、零后台上传`
- 可见性：Public（开源）
- **不要**勾选 "Initialize this repository with a README"（本地已有）

## 2. 推送源码

在本机 Git Bash 里执行（把 `<你的用户名>` 和 `<仓库名>` 换掉）：

```bash
cd "C:/Users/Administrator/WorkBuddy/2026-12-19-13-29-36/release"
git init
git add README.md DEVELOPMENT.md LICENSE LICENSE-THIRD-PARTY.md DISCLAIMER.md src/ build/
git commit -m "Release: HW Monitor Bar v1.0.1"
git branch -M main
git remote add origin https://github.com/<你的用户名>/<仓库名>.git
git push -u origin main
```

> 注意：`app/`（LHM 运行时，12MB）和 `HWMonitor-Setup.exe`（68MB）不进 git，
> exe 放 Release，app 内容会随 exe 一起分发。如需源码运行也可用 LHM 官方包。
> 若想把 app 也进仓库，去掉上面 `git add` 里的排除即可，但仓库会变大。

## 3. 创建 Release（上传安装包）

1. 仓库页面右侧点 **Releases → Create a new release**
2. Tag：`v1.0.1`，Title：`HW Monitor Bar v1.0.1 修复版`（脚本化发布见 `build/release_publish.py`）
3. 描述里贴这段（署名鸣谢在最前）：

```
Author: 清科通信-杜
Thanks: workbuddy-Hy4 flash

桌面硬件温度监控长条，开源免费。
- 六大项温度实时显示 + CSV 日志 + 开机自启
- 双击 HWMonitor-Setup.exe 即安装，无需 Python
- 详见仓库 README / DEVELOPMENT / DISCLAIMER
```

4. 把 `HWMonitor-Setup.exe` 拖进 "Attach binaries" 上传
5. 点 **Publish release**

## 4. 建议加的 .gitignore

在 release 目录建 `.gitignore`：

```
build/pyinstaller_*/
build/pyinstaller_setup/
build/staging/
build/*.spec
build/hwmonitor.sed
~*.DDF
app/*.pdb
app/*.xml
logs/
```

（把这些中间产物排除，仓库只留源码和文档。）

## 5. 发布后可补充

- 截图：把桌面长条截个图放 README 顶部（更直观）
- Topics：加 `hardware-monitor` `temperature` `python` `pyside6` 便于搜索
- LICENSE 已用 MIT；第三方组件见 LICENSE-THIRD-PARTY.md，合规没问题

---

署名：清科通信-杜 · 鸣谢：workbuddy-Hy4 flash
