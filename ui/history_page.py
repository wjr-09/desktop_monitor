from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QDateTimeEdit,
    QPushButton,
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QFont
from charts.static_plot import StaticPlot
from database import query
import time


COLORS = {
    "cpu": "#2196F3",
    "memory": "#4CAF50",
    "disk": "#FF9800",
    "network": "#9C27B0",
    "gpu": "#F44336",
}


class HistoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("历史数据")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        # 控制栏
        bar = QHBoxLayout()
        bar.setSpacing(10)

        bar.addWidget(QLabel("指标:"))
        self.metric_combo = QComboBox()
        self.metric_combo.addItems(["CPU", "Memory", "Disk", "Network", "GPU"])
        self.metric_combo.setStyleSheet("""
            QComboBox { padding: 6px 12px; border: 1px solid #dce0e8; border-radius: 6px;
                       background: #ffffff; font-size: 13px; }
        """)
        bar.addWidget(self.metric_combo)

        bar.addWidget(QLabel("开始:"))
        self.start_dt = QDateTimeEdit(QDateTime.currentDateTime().addSecs(-3600))
        self.start_dt.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.start_dt.setStyleSheet("""
            QDateTimeEdit { padding: 6px 12px; border: 1px solid #dce0e8; border-radius: 6px;
                           background: #ffffff; font-size: 13px; }
        """)
        bar.addWidget(self.start_dt)

        bar.addWidget(QLabel("结束:"))
        self.end_dt = QDateTimeEdit(QDateTime.currentDateTime())
        self.end_dt.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.end_dt.setStyleSheet("""
            QDateTimeEdit { padding: 6px 12px; border: 1px solid #dce0e8; border-radius: 6px;
                           background: #ffffff; font-size: 13px; }
        """)
        bar.addWidget(self.end_dt)

        self.query_btn = QPushButton("查询")
        self.query_btn.setStyleSheet("""
            QPushButton { padding: 6px 20px; background: #2196F3; color: white; border: none;
                         border-radius: 6px; font-size: 13px; font-weight: bold; }
            QPushButton:hover { background: #1976D2; }
        """)
        self.query_btn.clicked.connect(self._do_query)
        bar.addWidget(self.query_btn)

        bar.addStretch()
        layout.addLayout(bar)

        # 图表区域
        self.plot = StaticPlot("CPU 使用率 %", "%")
        layout.addWidget(self.plot, 1)

        self.info_label = QLabel("选择指标和时间范围后点击「查询」")
        self.info_label.setStyleSheet("color: #6c6f85; font-size: 13px; padding: 8px;")
        layout.addWidget(self.info_label)

    def _do_query(self):
        metric_map = {"CPU": "cpu", "Memory": "memory", "Disk": "disk", "Network": "network", "GPU": "gpu"}
        metric = metric_map[self.metric_combo.currentText()]

        start_ts = self.start_dt.dateTime().toSecsSinceEpoch()
        end_ts = self.end_dt.dateTime().toSecsSinceEpoch()

        data = query(metric, start_ts, end_ts)

        if not data:
            self.info_label.setText("无数据。请确保系统已运行一段时间以采集历史数据。")
            self.plot.clear()
            return

        colors_list = ["#2196F3", "#F44336", "#4CAF50", "#FF9800", "#9C27B0", "#00BCD4"]
        self.plot.clear()
        legend_added = False

        if metric == "cpu":
            ts = data.get("timestamps", [])
            ts_rel = [(t - ts[0]) / 60 if ts else 0 for t in ts] if ts else []
            self.plot.set_multi([
                (ts_rel, data.get("percent", []), "CPU %", "#2196F3"),
            ])
            if data.get("percent"):
                avg = sum(data["percent"]) / len(data["percent"])
                self.info_label.setText(f"CPU — 数据点: {len(ts)}  均值: {avg:.1f}%")
            self.plot.setLabel("bottom", "Time (min)")
            self.plot.setLabel("left", "%")

        elif metric == "memory":
            ts = data.get("timestamps", [])
            ts_rel = [(t - ts[0]) / 60 if ts else 0 for t in ts] if ts else []
            self.plot.set_multi([
                (ts_rel, data.get("percent", []), "Mem %", "#4CAF50"),
            ])
            if data.get("percent"):
                avg = sum(data["percent"]) / len(data["percent"])
                self.info_label.setText(f"内存 — 数据点: {len(ts)}  均值: {avg:.1f}%")
            self.plot.setLabel("bottom", "Time (min)")
            self.plot.setLabel("left", "%")

        elif metric == "disk":
            datasets = []
            for i, (mp, d) in enumerate(data.items()):
                ts = d["timestamps"]
                ts_rel = [(t - ts[0]) / 60 if ts else 0 for t in ts] if ts else []
                color = colors_list[i % len(colors_list)]
                datasets.append((ts_rel, d.get("percent", []), mp, color))
            self.plot.set_multi(datasets)
            self.plot.setLabel("bottom", "Time (min)")
            self.plot.setLabel("left", "%")
            total = sum(len(d["timestamps"]) for d in data.values())
            self.info_label.setText(f"磁盘 — 分区数: {len(data)}  总数据点: {total}")

        elif metric == "network":
            datasets = []
            for iface, d in data.items():
                ts = d["timestamps"]
                ts_rel = [(t - ts[0]) / 60 if ts else 0 for t in ts] if ts else []
                color_idx = list(data.keys()).index(iface) * 2
                color_sent = colors_list[color_idx % len(colors_list)]
                color_recv = colors_list[(color_idx + 1) % len(colors_list)]
                recv_kb = [v / 1024 for v in d.get("speed_recv", [])]
                sent_kb = [v / 1024 for v in d.get("speed_sent", [])]
                datasets.append((ts_rel, recv_kb, f"{iface} ↓KB/s", color_recv))
                datasets.append((ts_rel, sent_kb, f"{iface} ↑KB/s", color_sent))
            if datasets:
                self.plot.set_multi(datasets)
            self.plot.setLabel("bottom", "Time (min)")
            self.plot.setLabel("left", "KB/s")
            total = sum(len(d["timestamps"]) for d in data.values())
            self.info_label.setText(f"网络 — 网卡数: {len(data)}  总数据点: {total}")

        elif metric == "gpu":
            datasets = []
            for i, (name, d) in enumerate(data.items()):
                ts = d["timestamps"]
                ts_rel = [(t - ts[0]) / 60 if ts else 0 for t in ts] if ts else []
                color = colors_list[i % len(colors_list)]
                datasets.append((ts_rel, d.get("load", []), f"{name} Load %", color))
            if datasets:
                self.plot.set_multi(datasets)
            self.plot.setLabel("bottom", "Time (min)")
            self.plot.setLabel("left", "%")
            total = sum(len(d["timestamps"]) for d in data.values())
            self.info_label.setText(f"GPU — 数量: {len(data)}  总数据点: {total}")
