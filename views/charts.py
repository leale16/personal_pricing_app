# Визуализация
# views/charts.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from PyQt5.QtCore import Qt
import pyqtgraph as pg
import numpy as np


class _FrozenPlotWidget(pg.PlotWidget):
    """График без перетаскивания, масштабирования колёсиком и меню."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setMouseEnabled(x=False, y=False)
        self.setMenuEnabled(False)
        self.hideButtons()
        vb = self.plotItem.getViewBox()
        vb.setMouseEnabled(x=False, y=False)
        vb.setMouseMode(pg.ViewBox.PanMode)

    def wheelEvent(self, ev):
        ev.ignore()


class PriceDistributionChart(QWidget):
    """Виджет графика распределения цен"""

    # Комфортная высота графика (px); при маленьком окне вкладка прокручивается целиком
    PLOT_MIN_HEIGHT = 320

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.plot_widget = _FrozenPlotWidget()
        self.plot_widget.setBackground("#f5f0f8")
        self.plot_widget.setLabel("left", "Количество клиентов")
        self.plot_widget.setLabel("bottom", "Цена, руб")
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setMinimumHeight(self.PLOT_MIN_HEIGHT)
        self.plot_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        layout.addWidget(self.plot_widget)

        self.setMinimumHeight(self.PLOT_MIN_HEIGHT + 4)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

    def update_chart(self, prices_data, base_price=None):
        """Обновление графика"""
        self.plot_widget.clear()

        if prices_data is None or len(prices_data) == 0:
            return

        y, x = np.histogram(prices_data, bins=20)

        bargraph = pg.BarGraphItem(
            x=x[:-1], height=y, width=x[1] - x[0], brush="#cbb9e0"
        )
        self.plot_widget.addItem(bargraph)

        if base_price:
            line = pg.InfiniteLine(
                pos=base_price,
                angle=90,
                pen=pg.mkPen("#d4a8a0", width=2, style=Qt.DashLine),
            )
            self.plot_widget.addItem(line)

            text = pg.TextItem(
                f"Базовая цена: {base_price:,.0f} руб", color="#7a5a58"
            )
            text.setPos(base_price, max(y) * 0.9)
            self.plot_widget.addItem(text)

        self.plot_widget.setTitle(f"Распределение цен (n={len(prices_data)})", size="14pt")
        self.plot_widget.autoRange()
