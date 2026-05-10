from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QFrame, QScrollArea
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from charts.realtime_plot import RealtimePlot


class CoreWidget(QFrame):
    def __init__(self, core_id):
        super().__init__()
        self.setStyleSheet("background: #ffffff; border-radius: 6px; border: 1px solid #dce0e8;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(2)

        self.label = QLabel(f"Core {core_id}")
        self.label.setStyleSheet("color: #6c6f85; font-size: 10px; border: none; background: transparent;")
        self.pct_label = QLabel("--")
        self.pct_label.setFont(QFont("Consolas", 13, QFont.Bold))
        self.pct_label.setStyleSheet("color: #1e1e2e; border: none; background: transparent;")
        layout.addWidget(self.label)
        layout.addWidget(self.pct_label)

    def set_value(self, pct):
        self.pct_label.setText(f"{pct:.1f}%")


class CpuPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("CPU 详情")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        info_row = QHBoxLayout()
        self.percent_label = QLabel("使用率: --%")
        self.percent_label.setFont(QFont("Consolas", 28, QFont.Bold))
        self.percent_label.setStyleSheet("color: #1e1e2e;")
        self.freq_label = QLabel("频率: -- MHz")
        self.freq_label.setStyleSheet("color: #6c6f85; font-size: 13px; margin-left: 20px;")
        self.core_count_label = QLabel("核心数: --")
        self.core_count_label.setStyleSheet("color: #6c6f85; font-size: 13px;")
        info_row.addWidget(self.percent_label)
        info_row.addWidget(self.freq_label)
        info_row.addWidget(self.core_count_label)
        info_row.addStretch()
        layout.addLayout(info_row)

        self.overall_plot = RealtimePlot("整体使用率 %", "%", lines=[("cpu", "CPU %")])
        layout.addWidget(self.overall_plot, 1)

        # 每核心网格
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        core_container = QWidget()
        self.core_grid = QGridLayout(core_container)
        self.core_grid.setSpacing(6)
        scroll.setWidget(core_container)
        layout.addWidget(scroll, 1)

        self.core_widgets = []

    def update_data(self, data):
        cpu = data["cpu"]
        self.percent_label.setText(f"使用率: {cpu['percent']:.1f}%")
        self.freq_label.setText(f"频率: {cpu['freq_current']:.0f} / {cpu['freq_max']:.0f} MHz")
        self.core_count_label.setText(f"核心数: {cpu['physical_core_count']}核/{cpu['core_count']}线程")
        self.overall_plot.update(cpu=cpu["percent"])

        # 动态创建核心 widget
        per_core = cpu["per_core"]
        while len(self.core_widgets) < len(per_core):
            w = CoreWidget(len(self.core_widgets))
            self.core_widgets.append(w)
            row = len(self.core_widgets) - 1
            self.core_grid.addWidget(w, row // 8, row % 8)

        for i, pct in enumerate(per_core[:len(self.core_widgets)]):
            self.core_widgets[i].set_value(pct)
