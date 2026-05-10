@echo off
REM ==============================================
REM Desktop Monitor — Windows 构建脚本
REM 用法: build_windows.bat
REM 要求: Python 3.10+, pip
REM ==============================================
cd /d "%~dp0"

echo === 安装依赖 ===
pip install psutil GPUtil PySide6 pyqtgraph pyinstaller -q

echo === 清理旧构建 ===
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo === 开始构建 ===
python -m PyInstaller DesktopMonitor.spec --clean --noconfirm

echo.
echo === 构建完成 ===
dir dist\DesktopMonitor.exe
echo.
echo 运行方式: dist\DesktopMonitor.exe
pause
