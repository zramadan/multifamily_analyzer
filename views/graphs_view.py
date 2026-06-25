
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

class GraphsView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Financial Graphs"))

        # Embedded figure
        self.fig = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.fig)
        layout.addWidget(self.canvas)

        # Pop-up button
        popup_btn = QPushButton("Open Full-Screen Graphs")
        layout.addWidget(popup_btn)
        popup_btn.clicked.connect(self.open_popup)

    def plot_graphs(self, noi_list, cashflow_list, value_list):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.plot(noi_list, label="NOI")
        ax.plot(cashflow_list, label="Cash Flow")
        ax.plot(value_list, label="Property Value")
        ax.legend()
        self.canvas.draw()

    def open_popup(self):
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.set_title("Financial Graphs")
        plt.show()
