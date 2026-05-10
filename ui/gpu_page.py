from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QScrollArea, QGridLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from charts.realtime_plot import RealtimePlot


class GpuPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("GPU 详情")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        self.gpu_container = QWidget()
        self.gpu_layout = QVBoxLayout(self.gpu_container)
        self.gpu_layout.setContentsMargins(0, 0, 0, 0)
        self.gpu_layout.setSpacing(14)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll.setWidget(self.gpu_container)
        layout.addWidget(scroll, 1)

        self.gpu_widgets = []

    def update_data(self, data):
        gpus = data["gpu"]

        while len(self.gpu_widgets) < len(gpus):
            w = GpuCard()
            self.gpu_widgets.append(w)
            self.gpu_layout.addWidget(w)

        for w, gpu in zip(self.gpu_widgets, gpus):
            w.update_info(gpu)

        for i in range(len(gpus), len(self.gpu_widgets)):
            self.gpu_widgets[i].hide()

        if len(gpus) > 0:
            for i in range(len(gpus)):
                self.gpu_widgets[i].show()
        else:
            # 没有 GPU 时显示提示
            if not hasattr(self, '_no_gpu_label'):
                self._no_gpu_label = QLabel("未检测到 GPU（请确保已安装 NVIDIA 驱动和 GPU）")
                self._no_gpu_label.setStyleSheet("color: #6c6f85; font-size: 14px; padding: 20px;")
                self.gpu_layout.addWidget(self._no_gpu_label)
            self._no_gpu_label.show()


class GpuCard(QFrame):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background: #ffffff; border-radius: 10px; border: 1px solid #dce0e8;")
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 12, 14, 12)
        main_layout.setSpacing(8)

        self.name_label = QLabel()
        self.name_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        self.name_label.setStyleSheet("color: #1e1e2e; border: none; background: transparent;")
        main_layout.addWidget(self.name_label)

        info_row = QHBoxLayout()
        self.load_label = QLabel("使用率: --%")
        self.load_label.setFont(QFont("Consolas", 20, QFont.Bold))
        self.load_label.setStyleSheet("color: #2196F3; border: none; background: transparent;")
        self.temp_label = QLabel("温度: --°C")
        self.temp_label.setStyleSheet("color: #FF9800; font-size: 14px; font-weight: bold; border: none; background: transparent;")
        self.mem_label = QLabel("显存: --")
        self.mem_label.setStyleSheet("color: #6c6f85; font-size: 13px; border: none; background: transparent;")
        info_row.addWidget(self.load_label)
        info_row.addWidget(self.temp_label)
        info_row.addWidget(self.mem_label)
        info_row.addStretch()
        main_layout.addLayout(info_row)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(10)
        self.load_plot = RealtimePlot("GPU 使用率 %", "%", lines=[("load", "Load")])
        self.temp_plot = RealtimePlot("温度 °C", "°C", lines=[("temp", "Temp")])
        self.mem_plot = RealtimePlot("显存使用 (MB)", "MB", lines=[("mem", "Mem Used")])
        charts_row.addWidget(self.load_plot)
        charts_row.addWidget(self.temp_plot)
        charts_row.addWidget(self.mem_plot)
        main_layout.addLayout(charts_row)

    def update_info(self, gpu):
        self.name_label.setText(gpu["name"])
        self.load_label.setText(f"使用率: {gpu['load']:.1f}%")
        temp = gpu["temperature"]
        self.temp_label.setText(f"温度: {temp}°C" if temp else "温度: N/A")
        self.mem_label.setText(f"显存: {gpu['memory_used_mb']:.0f} / {gpu['memory_total_mb']:.0f} MB ({gpu['memory_percent']:.1f}%)")
        self.load_plot.update(load=gpu["load"])
        self.temp_plot.update(temp=gpu["temperature"] or 0)
        self.mem_plot.update(mem=gpu["memory_used_mb"])
