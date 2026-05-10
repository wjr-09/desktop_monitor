from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QLineEdit, QPushButton, QMessageBox,
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
import psutil


class ProcessPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        header = QLabel("进程管理")
        header.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        header.setStyleSheet("color: #1e1e2e;")
        layout.addWidget(header)

        # 操作栏
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索进程名或 PID...")
        self.search_input.setStyleSheet("""
            QLineEdit { padding: 6px 12px; border: 1px solid #dce0e8; border-radius: 6px;
                       background: #ffffff; font-size: 13px; }
            QLineEdit:focus { border-color: #2196F3; }
        """)
        self.search_input.textChanged.connect(self._apply_filter)

        self.kill_btn = QPushButton("结束进程")
        self.kill_btn.setStyleSheet("""
            QPushButton { padding: 6px 16px; background: #F44336; color: white; border: none;
                         border-radius: 6px; font-size: 13px; font-weight: bold; }
            QPushButton:hover { background: #D32F2F; }
            QPushButton:disabled { background: #ccc; }
        """)
        self.kill_btn.clicked.connect(self._kill_process)

        self.refresh_label = QLabel("自动刷新: 2s")
        self.refresh_label.setStyleSheet("color: #6c6f85; font-size: 12px; margin-left: 10px;")

        bar.addWidget(self.search_input)
        bar.addWidget(self.kill_btn)
        bar.addStretch()
        bar.addWidget(self.refresh_label)
        layout.addLayout(bar)

        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["PID", "名称", "CPU %", "内存 %", "内存 MB"])
        self.table.setStyleSheet("""
            QTableWidget { background: #ffffff; border: 1px solid #dce0e8; border-radius: 6px;
                          gridline-color: #e6e9ef; font-size: 12px; }
            QTableWidget::item { padding: 4px 8px; }
            QTableWidget::item:selected { background: #e3f2fd; color: #1e1e2e; }
            QHeaderView::section { background: #f5f5f5; padding: 6px; border: none;
                                  border-bottom: 1px solid #dce0e8; font-weight: bold; }
        """)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table, 1)

        self.all_procs = []

    def update_data(self, data):
        self.all_procs = data["processes"]
        self._apply_filter()

    def _apply_filter(self):
        search = self.search_input.text().lower()
        filtered = []
        for p in self.all_procs:
            if search in str(p["pid"]) or search in p["name"].lower():
                filtered.append(p)

        self.table.setRowCount(len(filtered))
        for row, p in enumerate(filtered):
            self.table.setItem(row, 0, QTableWidgetItem(str(p["pid"])))
            self.table.setItem(row, 1, QTableWidgetItem(p["name"]))
            cpu_item = QTableWidgetItem(f"{p['cpu_percent']:.1f}")
            cpu_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 2, cpu_item)
            mem_item = QTableWidgetItem(f"{p['memory_percent']:.1f}")
            mem_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 3, mem_item)
            mb_item = QTableWidgetItem(f"{p['memory_mb']:.0f}")
            mb_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 4, mb_item)

    def _kill_process(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "提示", "请先选择要结束的进程")
            return

        pid_item = self.table.item(row, 0)
        name_item = self.table.item(row, 1)
        if not pid_item:
            return

        pid = int(pid_item.text())
        name = name_item.text() if name_item else ""

        reply = QMessageBox.warning(
            self, "确认", f"确定要结束进程 {name} (PID: {pid}) 吗？\n这可能导致数据丢失或系统不稳定。",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        try:
            p = psutil.Process(pid)
            p.terminate()
            QMessageBox.information(self, "成功", f"进程 {name} (PID: {pid}) 已终止")
        except psutil.NoSuchProcess:
            QMessageBox.warning(self, "错误", "该进程已不存在")
        except psutil.AccessDenied:
            QMessageBox.warning(self, "错误", f"权限不足，无法结束 {name} (PID: {pid})")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"终止进程失败: {e}")
