# README.md 完整版（可直接丢到 GitHub 用）
```markdown
# DesktopMonitor 桌面资源监控工具

基于 **PySide6** 开发的 Windows 轻量级桌面硬件资源监控平台，
实时监控 CPU、内存、磁盘、网络、GPU、系统进程，支持数据持久化、历史记录、系统托盘后台驻留、Windows 开机自启，界面现代化、低占用、纯本地离线运行。

## ✨ 功能特性

### 🖥️ 实时监控
- CPU 使用率、负载状态实时刷新
- 内存总容量、可用容量、占用率监控
- 各磁盘分区容量、使用率、读写状态
- 网络实时上行/下行速度、流量统计
- GPU 利用率、显存占用、基础状态监控
- 系统全部进程列表、资源占用排行

### 📊 界面与页面
采用 **左侧导航 + 右侧多页面栈** 布局：
- 概览仪表盘：整机所有资源一站式总览
- CPU 独立监控页
- 内存独立监控页
- 磁盘独立监控页
- 网络独立监控页
- GPU 独立监控页
- 进程管理页面
- 历史数据查询页面

### 🛠️ 增强能力
- 1 秒级自动刷新监控数据
- 本地 SQLite 数据库持久化存储
- 自动清理过期历史数据
- 关闭窗口最小化到系统托盘，后台常驻
- 托盘悬浮提示实时硬件状态
- 双击托盘图标唤醒主窗口
- 支持 Windows 注册表 **开机自启** 一键开关
- 全局深色主题，适配中文显示
- 可一键打包为独立 EXE，无需安装 Python

## 🧰 技术栈
- GUI 框架：PySide6
- 硬件采集：psutil、GPUtil
- 图表可视化：pyqtgraph
- 本地数据库：SQLite3
- 打包工具：PyInstaller
- 系统适配：Windows 注册表、系统托盘、自启管理

## 📁 项目结构
```
desktop_monitor/
├── main.py                 # 程序入口、全局样式初始化
├── main_window.py          # 主窗口核心、导航切换、定时器、托盘、开机自启
├── collector.py            # 全硬件数据采集模块
├── database.py             # 数据库初始化、数据保存、旧数据清理
├── ui/                     # 各监控子页面 UI
│   ├── dashboard_page.py
│   ├── cpu_page.py
│   ├── memory_page.py
│   ├── disk_page.py
│   ├── network_page.py
│   ├── gpu_page.py
│   ├── process_page.py
│   └── history_page.py
├── build_windows.bat       # Windows 一键打包脚本
├── DesktopMonitor.spec     # PyInstaller 打包配置
└── requirements.txt        # 依赖列表
```

## 🚀 运行方式

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 源码直接运行
```bash
python main.py
```

### 3. 打包为 Windows 独立 EXE
直接双击运行：
```
build_windows.bat
```
打包完成后在 `dist/` 目录生成：
```
DesktopMonitor.exe
```
可直接在任意 Windows 电脑双击运行，**无需装 Python 环境**。

## 💡 使用说明
1. 启动后默认进入概览仪表盘，自动 1 秒刷新硬件数据
2. 左侧导航可切换 CPU/内存/磁盘/网络/GPU/进程/历史页面
3. 点击窗口关闭按钮**不会退出**，自动最小化到系统托盘
4. 双击托盘图标可重新打开主窗口
5. 托盘右键菜单：显示窗口、开关开机自启、完全退出
6. 每 60 秒自动保存一次资源快照，可在历史页面查看

## 🔧 适配系统
- 支持 Windows 10 / Windows 11
- 纯本地离线运行，不上传任何隐私数据
- 低 CPU 占用，适合后台长期挂机监控

## 📄 开源协议
MIT License
免费开源，可自用、二次修改、二次分发。
```
