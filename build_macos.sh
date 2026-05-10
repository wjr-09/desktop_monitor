#!/usr/bin/env bash
# ==============================================
# Desktop Monitor — macOS 构建脚本
# 用法: bash build_macos.sh
# 要求: Python 3.10+, pip (建议 brew install python)
# ==============================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== 安装依赖 ==="
pip3 install psutil PySide6 pyqtgraph pyinstaller -q

# GPUtil 在 macOS 上通常不可用
pip3 install GPUtil -q 2>/dev/null || echo "跳过 GPUtil（macOS 无 NVIDIA GPU 支持）"

echo "=== 清理旧构建 ==="
rm -rf build dist

echo "=== 开始构建 ==="
python3 -m PyInstaller DesktopMonitor.spec --clean --noconfirm

echo ""
echo "=== 构建完成 ==="
ls -lh dist/
echo ""
echo ".app 位置: dist/DesktopMonitor.app"
echo "运行方式: open dist/DesktopMonitor.app"
echo "或: ./dist/DesktopMonitor.app/Contents/MacOS/DesktopMonitor"
