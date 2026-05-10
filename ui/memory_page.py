from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from charts.realtime_plot import RealtimePlot
import pyqtgraph as pg


class MemoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("内存详情")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        info_row = QHBoxLayout()
        self.percent_label = QLabel("使用率: --%")
        self.percent_label.setFont(QFont("Consolas", 28, QFont.Bold))
        self.percent_label.setStyleSheet("color: #1e1e2e;")

        self.detail_label = QLabel("已用: -- GB / 总量: -- GB")
        self.detail_label.setStyleSheet("color: #6c6f85; font-size: 13px; margin-left: 20px;")

        info_row.addWidget(self.percent_label)
        info_row.addWidget(self.detail_label)
        info_row.addStretch()
        layout.addLayout(info_row)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(12)

        self.usage_plot = RealtimePlot("内存使用率 %", "%", lines=[("percent", "Percent")])
        self.gb_plot = RealtimePlot("内存使用量 (GB)", "GB", lines=[("used", "Used"), ("available", "Available")])
        charts_row.addWidget(self.usage_plot)
        charts_row.addWidget(self.gb_plot)
        layout.addLayout(charts_row, 1)

        # 虚拟内存
        swap_row = QHBoxLayout()
        self.swap_plot = RealtimePlot("虚拟内存使用率 %", "%", lines=[("swap", "Swap %")])
        self.swap_gb_plot = RealtimePlot("虚拟内存使用量 (GB)", "GB", lines=[("swap_used", "Swap Used")])
        swap_row.addWidget(self.swap_plot)
        swap_row.addWidget(self.swap_gb_plot)
        layout.addLayout(swap_row, 1)

    def update_data(self, data):
        mem = data["memory"]
        self.percent_label.setText(f"使用率: {mem['percent']:.1f}%")
        self.detail_label.setText(f"已用: {mem['used_gb']:.1f} GB / 总量: {mem['total_gb']:.1f} GB  |  可用: {mem['available_gb']:.1f} GB")

        self.usage_plot.update(percent=mem["percent"])
        self.gb_plot.update(used=mem["used_gb"], available=mem["available_gb"])
        self.swap_plot.update(swap=mem["swap_percent"])
        self.swap_gb_plot.update(swap_used=mem["swap_used_gb"])
