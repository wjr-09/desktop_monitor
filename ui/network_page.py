from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QFrame, QGridLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from charts.realtime_plot import RealtimePlot


class NetworkPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(14)

        header = QLabel("网络详情")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        self.speed_plot = RealtimePlot("总网络速率", "Speed", lines=[("sent", "Upload"), ("recv", "Download")])
        layout.addWidget(self.speed_plot, 1)

        self.bytes_plot = RealtimePlot("累计流量 (GB)", "GB", lines=[("sent_gb", "Sent GB"), ("recv_gb", "Recv GB")])
        layout.addWidget(self.bytes_plot, 1)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        container = QWidget()
        self.card_grid = QGridLayout(container)
        self.card_grid.setSpacing(8)
        scroll.setWidget(container)
        layout.addWidget(scroll, 1)

        self.iface_cards = []

    def update_data(self, data):
        net = data["network"]

        total_sent = 0
        total_recv = 0
        total_sent_bytes = 0
        total_recv_bytes = 0

        # 过滤有效网卡
        active = {k: v for k, v in net.items() if v["bytes_sent"] > 0 or v["bytes_recv"] > 0}

        for stats in active.values():
            total_sent += stats["speed_sent"]
            total_recv += stats["speed_recv"]
            total_sent_bytes += stats["bytes_sent"]
            total_recv_bytes += stats["bytes_recv"]

        self.speed_plot.update(sent=total_sent / 1024, recv=total_recv / 1024)
        self.bytes_plot.update(sent_gb=total_sent_bytes / 1024 / 1024 / 1024, recv_gb=total_recv_bytes / 1024 / 1024 / 1024)

        # 动态更新网卡卡片
        iface_list = list(active.items())
        while len(self.iface_cards) < len(iface_list):
            card = IfaceCard()
            self.iface_cards.append(card)
            idx = len(self.iface_cards) - 1
            self.card_grid.addWidget(card, idx // 3, idx % 3)

        for i, (name, stats) in enumerate(iface_list):
            self.iface_cards[i].update_info(name, stats)
            self.iface_cards[i].show()

        for i in range(len(iface_list), len(self.iface_cards)):
            self.iface_cards[i].hide()


class IfaceCard(QFrame):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background: #ffffff; border-radius: 10px; border: 1px solid #dce0e8;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        self.name_label = QLabel()
        self.name_label.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        self.name_label.setStyleSheet("color: #1e1e2e; border: none; background: transparent;")

        self.speed_label = QLabel()
        self.speed_label.setStyleSheet("color: #2196F3; font-size: 14px; font-weight: bold; border: none; background: transparent;")

        self.bytes_label = QLabel()
        self.bytes_label.setStyleSheet("color: #6c6f85; font-size: 11px; border: none; background: transparent;")

        layout.addWidget(self.name_label)
        layout.addWidget(self.speed_label)
        layout.addWidget(self.bytes_label)

    def update_info(self, name, stats):
        self.name_label.setText(name)

        recv = stats["speed_recv"]
        sent = stats["speed_sent"]
        self.speed_label.setText(f"↓ {fmt_speed(recv)}   ↑ {fmt_speed(sent)}")

        self.bytes_label.setText(f"累计 ↓ {fmt_bytes(stats['bytes_recv'])}  ↑ {fmt_bytes(stats['bytes_sent'])}")


def fmt_speed(bps):
    if bps >= 1024 * 1024:
        return f"{bps / 1024 / 1024:.1f} MB/s"
    elif bps >= 1024:
        return f"{bps / 1024:.0f} KB/s"
    return f"{bps:.0f} B/s"


def fmt_bytes(b):
    if b >= 1024**3:
        return f"{b / 1024**3:.1f} GB"
    elif b >= 1024**2:
        return f"{b / 1024**2:.1f} MB"
    return f"{b / 1024:.0f} KB"
