import sys
import os
import subprocess
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QStackedWidget, QListWidget, QListWidgetItem, QStatusBar, QLabel,
    QSplitter, QSystemTrayIcon, QMenu,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QIcon, QPixmap, QPainter, QColor, QBrush, QPen, QAction

from collector import collect_all
from database import init_db, save_snapshot, cleanup_old_data
from ui.dashboard_page import DashboardPage
from ui.cpu_page import CpuPage
from ui.memory_page import MemoryPage
from ui.disk_page import DiskPage
from ui.network_page import NetworkPage
from ui.gpu_page import GpuPage
from ui.process_page import ProcessPage
from ui.history_page import HistoryPage

if sys.platform == "win32":
    import winreg


APP_NAME = "DesktopMonitor"


def _get_app_path():
    """返回写入注册表的启动路径：exe 直接写路径，脚本用 pythonw.exe 无窗口启动"""
    if getattr(sys, "frozen", False):
        return sys.executable
    else:
        pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        script = os.path.abspath(sys.argv[0])
        return f'"{pythonw}" "{script}"'


def _create_tray_icon_pixmap():
    """程序化生成 32x32 托盘图标（绿色方块 + CPU 字样）"""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setBrush(QBrush(QColor("#10b981")))
    painter.setPen(QPen(QColor("#059669"), 2))
    painter.drawRoundedRect(2, 2, 28, 28, 6, 6)
    painter.setPen(QPen(QColor("#ffffff")))
    f = QFont("Microsoft YaHei", 10, QFont.Bold)
    painter.setFont(f)
    painter.drawText(pixmap.rect(), Qt.AlignCenter, "M")
    painter.end()
    return QIcon(pixmap)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("电脑资源监控平台")
        self.resize(1280, 820)

        init_db()
        cleanup_old_data()

        self.save_counter = 0
        self.data = None

        self._build_ui()
        self._start_timer()
        self._create_tray()

    # ── UI 构建 ────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 左侧导航
        nav = QWidget()
        nav.setFixedWidth(160)
        nav.setStyleSheet("background-color: #1e1e2e; color: #cdd6f4;")
        nav_layout = QVBoxLayout(nav)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(0)

        title = QLabel("  资源监控")
        title.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title.setStyleSheet("color: #89b4fa; padding: 16px 8px;")
        nav_layout.addWidget(title)

        self.nav_list = QListWidget()
        self.nav_list.setStyleSheet("""
            QListWidget { border: none; background: transparent; font-size: 13px; }
            QListWidget::item { padding: 10px 16px; color: #a6adc8; }
            QListWidget::item:selected { background-color: #313244; color: #cdd6f4; }
            QListWidget::item:hover { background-color: #45475a; }
        """)
        pages = [
            ("📊  概览仪表盘", 0),
            ("💻  CPU", 1),
            ("🧠  内存", 2),
            ("💾  磁盘", 3),
            ("🌐  网络", 4),
            ("🎮  GPU", 5),
            ("📋  进程管理", 6),
            ("📈  历史数据", 7),
        ]
        for label, idx in pages:
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, idx)
            self.nav_list.addItem(item)

        self.nav_list.currentRowChanged.connect(self._on_nav_change)
        nav_layout.addWidget(self.nav_list)
        nav_layout.addStretch()

        # 右侧页面栈
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background-color: #eff1f5;")

        self.dashboard_page = DashboardPage()
        self.cpu_page = CpuPage()
        self.memory_page = MemoryPage()
        self.disk_page = DiskPage()
        self.network_page = NetworkPage()
        self.gpu_page = GpuPage()
        self.process_page = ProcessPage()
        self.history_page = HistoryPage()

        self.stack.addWidget(self.dashboard_page)  # 0
        self.stack.addWidget(self.cpu_page)        # 1
        self.stack.addWidget(self.memory_page)     # 2
        self.stack.addWidget(self.disk_page)       # 3
        self.stack.addWidget(self.network_page)    # 4
        self.stack.addWidget(self.gpu_page)        # 5
        self.stack.addWidget(self.process_page)    # 6
        self.stack.addWidget(self.history_page)    # 7

        layout.addWidget(nav)
        layout.addWidget(self.stack, 1)

        # 状态栏
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("background-color: #1e1e2e; color: #a6adc8; font-size: 12px;")
        self.setStatusBar(self.status_bar)

        self.cpu_label = QLabel("CPU: --%")
        self.mem_label = QLabel("Mem: --%")
        self.net_label = QLabel("Net ↓-- ↑--")
        self.cpu_label.setStyleSheet("padding: 0 12px;")
        self.mem_label.setStyleSheet("padding: 0 12px;")
        self.net_label.setStyleSheet("padding: 0 12px;")
        self.status_bar.addWidget(self.cpu_label)
        self.status_bar.addWidget(self.mem_label)
        self.status_bar.addWidget(self.net_label)

        self.nav_list.setCurrentRow(0)

    def _on_nav_change(self, row):
        self.stack.setCurrentIndex(row)

    # ── 定时采集 ────────────────────────────────────────────────

    def _start_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
        self.timer.start(1000)

    def _tick(self):
        self.data = collect_all()
        page_idx = self.stack.currentIndex()

        if page_idx in (0, 1):
            self.cpu_page.update_data(self.data)
        if page_idx in (0, 2):
            self.memory_page.update_data(self.data)
        if page_idx in (0, 3):
            self.disk_page.update_data(self.data)
        if page_idx in (0, 4):
            self.network_page.update_data(self.data)
        if page_idx == 5:
            self.gpu_page.update_data(self.data)
        if page_idx == 6:
            self.process_page.update_data(self.data)
        if page_idx == 0:
            self.dashboard_page.update_data(self.data)

        # 状态栏
        cpu_pct = self.data["cpu"]["percent"]
        mem_pct = self.data["memory"]["percent"]
        net = self.data["network"]
        total_sent = sum(s["speed_sent"] for s in net.values())
        total_recv = sum(s["speed_recv"] for s in net.values())
        self.cpu_label.setText(f"CPU: {cpu_pct:.1f}%")
        self.mem_label.setText(f"Mem: {mem_pct:.1f}%")
        self.net_label.setText(f"Net ↓{self._fmt_speed(total_recv)} ↑{self._fmt_speed(total_sent)}")

        # 托盘提示（悬浮可见）
        if hasattr(self, "tray_icon") and self.tray_icon.isVisible():
            tooltip = f"CPU {cpu_pct:.0f}% | 内存 {mem_pct:.0f}% | ↓{self._fmt_speed(total_recv)} ↑{self._fmt_speed(total_sent)}"
            self.tray_icon.setToolTip(tooltip)

        # 每60秒存历史
        self.save_counter += 1
        if self.save_counter >= 60:
            self.save_counter = 0
            save_snapshot(self.data)
            cleanup_old_data()

    def _fmt_speed(self, bps):
        if bps >= 1024 * 1024:
            return f"{bps / 1024 / 1024:.1f}MB/s"
        elif bps >= 1024:
            return f"{bps / 1024:.1f}KB/s"
        return f"{bps:.0f}B/s"

    # ── 系统托盘 ─────────────────────────────────────────────────

    def _create_tray(self):
        """创建系统托盘图标与右键菜单"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(_create_tray_icon_pixmap())
        self.tray_icon.setToolTip("桌面资源监控 — 运行中")

        # 右键菜单
        menu = QMenu()

        show_action = menu.addAction("📊 显示主窗口")
        show_action.triggered.connect(self._show_window)

        menu.addSeparator()

        self.autostart_action = menu.addAction("🪟 开机自启")
        self.autostart_action.setCheckable(True)
        self.autostart_action.setChecked(self._check_autostart())
        self.autostart_action.triggered.connect(self._toggle_autostart)

        menu.addSeparator()

        quit_action = menu.addAction("❌ 退出")
        quit_action.triggered.connect(self._really_quit)

        self.tray_icon.setContextMenu(menu)

        # 左键双击托盘图标 → 显示窗口
        self.tray_icon.activated.connect(self._on_tray_activated)

        self.tray_icon.show()

    def _on_tray_activated(self, reason):
        """托盘图标双击/单击 → 显示主窗口"""
        if reason == QSystemTrayIcon.DoubleClick:
            self._show_window()

    def _show_window(self):
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def _really_quit(self):
        """真正退出程序"""
        self.tray_icon.hide()
        QApplication.instance().quit()

    def closeEvent(self, event):
        """点关闭按钮 → 最小化到托盘，不退出"""
        if hasattr(self, "tray_icon") and self.tray_icon.isVisible():
            self.hide()
            self.tray_icon.showMessage(
                "桌面资源监控",
                "程序已最小化到托盘，右键托盘图标可退出。",
                QSystemTrayIcon.Information,
                2000,
            )
            event.ignore()
        else:
            event.accept()

    # ── 开机自启（Windows 注册表） ───────────────────────────────

    def _check_autostart(self):
        """检查注册表 Run 键中是否已存在自启项"""
        if sys.platform != "win32":
            return False
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ,
            )
            winreg.QueryValueEx(key, APP_NAME)
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            return False

    def _toggle_autostart(self, enable):
        """写入或删除注册表 Run 键以实现/取消开机自启"""
        if sys.platform != "win32":
            return
        reg_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE
            )
            if enable:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, _get_app_path())
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
            self.autostart_action.setChecked(enable)
        except Exception:
            pass
