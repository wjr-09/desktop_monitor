from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QScrollArea, QGridLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from charts.realtime_plot import RealtimePlot
from collections import deque


class DiskPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._prev_io = None
        self._read_buf = deque(maxlen=300)
        self._write_buf = deque(maxlen=300)
        self._counter = 0
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("磁盘详情")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.part_container = QWidget()
        self.part_grid = QGridLayout(self.part_container)
        self.part_grid.setSpacing(10)
        scroll.setWidget(self.part_container)
        layout.addWidget(scroll, 1)

        io_header = QLabel("磁盘 IO")
        io_header.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        io_header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(io_header)

        io_row = QHBoxLayout()
        self.read_plot = RealtimePlot("读取速率 (MB/s)", "MB/s", lines=[("read", "Read")])
        self.write_plot = RealtimePlot("写入速率 (MB/s)", "MB/s", lines=[("write", "Write")])
        io_row.addWidget(self.read_plot)
        io_row.addWidget(self.write_plot)
        layout.addLayout(io_row, 1)

        self.part_widgets = []

    def update_data(self, data):
        disk = data["disk"]

        # 动态创建分区卡片
        partitions = disk["partitions"]
        while len(self.part_widgets) < len(partitions):
            card = PartitionCard()
            self.part_widgets.append(card)
            idx = len(self.part_widgets) - 1
            self.part_grid.addWidget(card, idx // 3, idx % 3)

        for i, (w, p) in enumerate(zip(self.part_widgets, partitions)):
            w.update_info(p)

        # IO 速率
        io = disk.get("io", {})
        self._counter += 1
        read_bytes = io.get("read_bytes", 0)
        write_bytes = io.get("write_bytes", 0)

        if self._prev_io:
            read_speed = (read_bytes - self._prev_io[0]) / 1024 / 1024
            write_speed = (write_bytes - self._prev_io[1]) / 1024 / 1024
            self._read_buf.append(read_speed)
            self._write_buf.append(write_speed)
            self.read_plot.curves["read"].setData(list(range(len(self._read_buf))), list(self._read_buf))
            self.write_plot.curves["write"].setData(list(range(len(self._write_buf))), list(self._write_buf))

        self._prev_io = (read_bytes, write_bytes)


class PartitionCard(QFrame):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background: #ffffff; border-radius: 10px; border: 1px solid #dce0e8;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(6)

        self.name_label = QLabel()
        self.name_label.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        self.name_label.setStyleSheet("color: #1e1e2e; border: none; background: transparent;")

        self.pct_label = QLabel()
        self.pct_label.setFont(QFont("Consolas", 18, QFont.Bold))
        self.pct_label.setStyleSheet("color: #2196F3; border: none; background: transparent;")

        self.detail_label = QLabel()
        self.detail_label.setStyleSheet("color: #6c6f85; font-size: 12px; border: none; background: transparent;")

        self.bar = QFrame()
        self.bar.setFixedHeight(8)
        self.bar.setStyleSheet("background: #e0e0e0; border-radius: 4px; border: none;")

        layout.addWidget(self.name_label)
        layout.addWidget(self.pct_label)
        layout.addWidget(self.bar)
        layout.addWidget(self.detail_label)

    def update_info(self, part):
        self.name_label.setText(f"{part['device']}  ({part['mountpoint']})")
        self.pct_label.setText(f"{part['percent']:.1f}%")
        self.detail_label.setText(f"已用 {part['used_gb']:.1f}G / 总量 {part['total_gb']:.1f}G  |  可用 {part['free_gb']:.1f}G")

        pct = part["percent"] / 100
        if pct > 0.9:
            color = "#F44336"
        elif pct > 0.7:
            color = "#FF9800"
        else:
            color = "#4CAF50"
        self.pct_label.setStyleSheet(f"color: {color}; border: none; background: transparent; font-size: 18px; font-weight: bold;")
