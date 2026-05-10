import pyqtgraph as pg


class StaticPlot(pg.PlotWidget):
    """静态图表，用于显示历史数据"""

    def __init__(self, title="", ylabel="", parent=None):
        super().__init__(parent=parent)
        self.setLabel("left", ylabel)
        self.setLabel("bottom", "Time")
        self.setTitle(title)
        self.showGrid(x=True, y=True, alpha=0.3)
        self.setBackground("w")

    def set_data(self, x, y, label="", color="#2196F3"):
        self.clear()
        pen = pg.mkPen(color=color, width=1.5)
        self.plot(x, y, pen=pen, name=label)

    def set_multi(self, datasets):
        """datasets: [(x, y, label, color), ...]"""
        self.clear()
        for x, y, label, color in datasets:
            pen = pg.mkPen(color=color, width=1.5)
            self.plot(x, y, pen=pen, name=label)
        if any(d[2] for d in datasets):
            self.addLegend()
