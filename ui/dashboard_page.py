from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from charts.realtime_plot import RealtimePlot
import psutil


class StatCard(QFrame):
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame { background: #ffffff; border-radius: 10px; border: 1px solid #dce0e8; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("color: #6c6f85; font-size: 11px; border: none; background: transparent;")
        self.value_label = QLabel("--")
        self.value_label.setFont(QFont("Consolas", 20, QFont.Bold))
        self.value_label.setStyleSheet("color: #1e1e2e; border: none; background: transparent;")
        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

    def set_value(self, text):
        self.value_label.setText(text)


class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("系统概览")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        # 统计卡片行
        card_grid = QGridLayout()
        card_grid.setSpacing(12)
        self.cpu_card = StatCard("CPU 使用率")
        self.mem_card = StatCard("内存使用率")
        self.disk_card = StatCard("磁盘使用率 (/)")
        self.net_card = StatCard("网络速率")
        self.uptime_card = StatCard("系统运行时间")
        self.proc_card = StatCard("进程总数")
        card_grid.addWidget(self.cpu_card, 0, 0)
        card_grid.addWidget(self.mem_card, 0, 1)
        card_grid.addWidget(self.disk_card, 0, 2)
        self._primary_mp = "/"
        card_grid.addWidget(self.net_card, 1, 0)
        card_grid.addWidget(self.uptime_card, 1, 1)
        card_grid.addWidget(self.proc_card, 1, 2)
        layout.addLayout(card_grid)

        # 图表行
        chart_grid = QGridLayout()
        chart_grid.setSpacing(12)

        self.cpu_plot = RealtimePlot("CPU 使用率 %", "%", lines=[("cpu", "CPU %")])
        self.mem_plot = RealtimePlot("内存使用率 %", "%", lines=[("mem", "Mem %")])
        self.disk_plot = RealtimePlot("磁盘使用率 % (/)", "%", lines=[("disk", "Disk %")])
        self.net_plot = RealtimePlot("网络速率 (KB/s)", "KB/s", lines=[("sent", "Upload"), ("recv", "Download")])

        chart_grid.addWidget(self.cpu_plot, 0, 0)
        chart_grid.addWidget(self.mem_plot, 0, 1)
        chart_grid.addWidget(self.disk_plot, 1, 0)
        chart_grid.addWidget(self.net_plot, 1, 1)
        layout.addLayout(chart_grid, 1)

    def update_data(self, data):
        cpu = data["cpu"]
        mem = data["memory"]
        disk = data["disk"]
        net = data["network"]

        self.cpu_card.set_value(f"{cpu['percent']:.1f}%")
        self.mem_card.set_value(f"{mem['percent']:.1f}%")

        # 找根分区（Windows: C:\, Linux: /, macOS: /）
        c_pct = 0
        for part in disk["partitions"]:
            mp = part["mountpoint"]
            if mp in ("C:\\", "C:", "/"):
                c_pct = part["percent"]
                self._primary_mp = mp.rstrip("\\")
                break
        if c_pct == 0 and disk["partitions"]:
            c_pct = disk["partitions"][0]["percent"]
            self._primary_mp = disk["partitions"][0]["mountpoint"].rstrip("\\")
        self.disk_card.title_label.setText(f"磁盘使用率 ({self._primary_mp})")
        self.disk_card.set_value(f"{c_pct:.1f}%")

        total_sent = sum(s["speed_sent"] for s in net.values())
        total_recv = sum(s["speed_recv"] for s in net.values())
        self.net_card.set_value(f"↓{self._fmt(total_recv)} ↑{self._fmt(total_sent)}")

        uptime_sec = psutil.boot_time()
        import time
        uptime = time.time() - uptime_sec
        h, m = divmod(int(uptime) // 60, 60)
        d, h = divmod(h, 24)
        self.uptime_card.set_value(f"{d}d {h}h {m}m")
        self.proc_card.set_value(str(len(data["processes"])))

        self.cpu_plot.update(cpu=cpu["percent"])
        self.mem_plot.update(mem=mem["percent"])
        self.disk_plot.update(disk=c_pct)
        self.net_plot.update(sent=total_sent / 1024, recv=total_recv / 1024)

    def _fmt(self, bps):
        if bps >= 1024 * 1024:
            return f"{bps / 1024 / 1024:.1f}M/s"
        elif bps >= 1024:
            return f"{bps / 1024:.0f}K/s"
        return f"{bps:.0f}B/s"
