from PyQt5.QtWidgets import QMainWindow, QTabWidget, QWidget, QVBoxLayout
from views.unit_table import UnitTableView
from views.renovation_view import RenovationView
from views.financing_view import FinancingView
from views.results_view import ResultsView
from views.graphs_view import GraphsView
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QSize
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Multifamily Analyzer — Enterprise Edition")
        self.setMinimumSize(1200, 800)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        # Create tabs
        self.unit_tab = UnitTableView()
        self.reno_tab = RenovationView()
        self.finance_tab = FinancingView()
        self.results_tab = ResultsView()
        self.graphs_tab = GraphsView()
        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(self.sidebar_expanded_width)
        self.sidebar.setStyleSheet("background-color: #2c3e50; color: white;")
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(10, 10, 10, 10)
        self.sidebar_layout.setSpacing(8)
# ---- Sidebar Buttons (Icons + Text) ----

        def make_btn(text, icon_path):
            btn = QPushButton(text)
            btn.setIcon(QIcon(icon_path))
            btn.setIconSize(QSize(24, 24))

            btn.setStyleSheet("""
                QPushButton {
                    color: white;
                    background-color: transparent;
                    text-align: left;
                    padding: 6px;
                }
                QPushButton:hover {
                    background-color: #34495e;
                }
            """)

            btn.setFlat(True)
            return btn

        self.btn_units = make_btn(
            "Unit Rent Roll",   "assets/icons/unit_rent_roll.png")
        self.btn_reno = make_btn(
            "Renovation",       "assets/icons/renovation.png")
        self.btn_fin = make_btn(
            "Financing",        "assets/icons/financing.png")
        self.btn_results = make_btn(
            "Results Summary",  "assets/icons/results.png")
        self.btn_graphs = make_btn(
            "Graphs",           "assets/icons/graphs.png")
        self.btn_save = make_btn("Save Deal",        "assets/icons/save.png")
        self.btn_load = make_btn("Load Deal",        "assets/icons/load.png")
        self.btn_pdf = make_btn(
            "Export PDF",       "assets/icons/export_pdf.png")
        for b in [self.btn_units, self.btn_reno, self.btn_fin, self.btn_results, self.btn_graphs]:
            self.sidebar_layout.addWidget(b)

        self.sidebar_layout.addStretch()

        for b in [self.btn_save, self.btn_load, self.btn_pdf]:
            self.sidebar_layout.addWidget(b)
