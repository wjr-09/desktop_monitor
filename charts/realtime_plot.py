from collections import deque
import pyqtgraph as pg


class RealtimePlot(pg.PlotWidget):
    """实时滚动折线图，支持多条曲线"""

    def __init__(self, title="", ylabel="", max_points=300, lines=None, parent=None):
        super().__init__(parent=parent)
        self.max_points = max_points
        self.setLabel("left", ylabel)
        self.setLabel("bottom", "Time (s)")
        self.setTitle(title)
        self.showGrid(x=True, y=True, alpha=0.3)
        self.setBackground("w")
        self.buffers = {}
        self.curves = {}
        line_colors = ["#2196F3", "#F44336", "#4CAF50", "#FF9800", "#9C27B0", "#00BCD4"]
        line_specs = lines or [("value", "Value")]
        self.x_data = deque(maxlen=max_points)
        self.counter = 0

        for i, (key, label) in enumerate(line_specs):
            color = line_colors[i % len(line_colors)]
            pen = pg.mkPen(color=color, width=1.5)
            self.buffers[key] = deque(maxlen=max_points)
            self.curves[key] = self.plot(pen=pen, name=label)

        if len(line_specs) > 1:
            self.addLegend()

    def update(self, **values):
        self.counter += 1
        self.x_data.append(self.counter)

        for key, val in values.items():
            if key in self.buffers:
                self.buffers[key].append(val)
                self.curves[key].setData(list(self.x_data), list(self.buffers[key]))
