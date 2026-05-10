#!/usr/bin/env bash
# ==============================================
# Desktop Monitor — Linux 构建脚本
# 用法: bash build_linux.sh
# 要求: Python 3.10+, pip
# ==============================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== 安装依赖 ==="
pip install psutil PySide6 pyqtgraph pyinstaller -q

# GPUtil 是可选的（NVIDIA GPU）
pip install GPUtil -q 2>/dev/null || echo "跳过 GPUtil（非 NVIDIA 系统）"

echo "=== 清理旧构建 ==="
rm -rf build dist

echo "=== 开始构建 ==="
python -m PyInstaller DesktopMonitor.spec --clean --noconfirm

echo ""
echo "=== 构建完成 ==="
ls -lh dist/DesktopMonitor
echo ""
echo "运行方式: ./dist/DesktopMonitor"
