from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import sys
import json
import math
import tempfile
from dataclasses import dataclass, asdict
from PyQt5.QtGui import QFont

from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLabel, QFormLayout,
    QDoubleSpinBox, QSpinBox, QTextEdit, QFileDialog, QStackedWidget
)


# ---------- Simple Data Models ----------

@dataclass
class UnitRow:
    unit_number: int
    current_rent: float
    market_rent: float


@dataclass
class RenovationData:
    total_budget: float
    cost_per_unit: float
    rent_lift: float
    timeline_months: int


@dataclass
class FinancingData:
    ltv: float
    interest_rate: float
    amort_years: int
    exit_cap_rate: float


@dataclass
class DealData:
    purchase_price: float
    vacancy_rate: float
    expense_ratio: float
    units: list
    renovation: RenovationData
    financing: FinancingData


# ---------- Financial Engine ----------

def annual_gpr(units):
    return sum(u.current_rent for u in units) * 12


def annual_egi(gpr, vacancy_rate):
    return gpr * (1 - vacancy_rate)


def annual_expenses(egi, expense_ratio):
    return egi * expense_ratio


def noi(egi, expenses):
    return egi - expenses


def loan_amount(purchase_price, ltv):
    return purchase_price * ltv


def annual_debt_service(purchase_price, ltv, rate, years):
    loan = loan_amount(purchase_price, ltv)
    r = rate / 12
    n = years * 12
    if r == 0:
        return loan / years
    m = loan * (r * (1 + r) ** n) / ((1 + r) ** n - 1)
    return m * 12


def dscr(noi_val, ads):
    return noi_val / ads if ads else 0


def cash_flow(noi_val, ads):
    return noi_val - ads


def project_noi_5y(noi_y1, rent_growth=0.03, expense_growth=0.02):
    vals = [noi_y1]
    noi_val = noi_y1
    for _ in range(4):
        noi_val = noi_val * (1 + rent_growth - expense_growth)
        vals.append(noi_val)
    return vals


def exit_value(noi_y5, exit_cap):
    return noi_y5 / exit_cap if exit_cap else 0


# ---------- Views ----------

class UnitTableView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Unit-by-Unit Rent Roll")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(
            ["Unit #", "Current Rent", "Market Rent"])
        layout.addWidget(self.table)

        btns = QHBoxLayout()
        add_btn = QPushButton("Add Unit")
        rem_btn = QPushButton("Remove Selected")
        btns.addWidget(add_btn)
        btns.addWidget(rem_btn)
        layout.addLayout(btns)

        add_btn.clicked.connect(self.add_row)
        rem_btn.clicked.connect(self.remove_row)

    def add_row(self):
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(str(r + 1)))
        self.table.setItem(r, 1, QTableWidgetItem("0"))
        self.table.setItem(r, 2, QTableWidgetItem("0"))

    def remove_row(self):
        r = self.table.currentRow()
        if r >= 0:
            self.table.removeRow(r)

    def get_units(self):
        units = []
        for r in range(self.table.rowCount()):
            try:
                unit_number = int(self.table.item(r, 0).text())
                current_rent = float(self.table.item(r, 1).text())
                market_rent = float(self.table.item(r, 2).text())
                units.append(UnitRow(unit_number, current_rent, market_rent))
            except Exception:
                continue
        return units

    def set_units(self, units):
        self.table.setRowCount(0)
        for u in units:
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(u["unit_number"])))
            self.table.setItem(r, 1, QTableWidgetItem(str(u["current_rent"])))
            self.table.setItem(r, 2, QTableWidgetItem(str(u["market_rent"])))


class RenovationView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Renovation & Rent Lift")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        form = QFormLayout()
        self.total_budget = QDoubleSpinBox()
        self.total_budget.setMaximum(1e9)
        self.total_budget.setValue(200000)

        self.cost_per_unit = QDoubleSpinBox()
        self.cost_per_unit.setMaximum(1e9)
        self.cost_per_unit.setValue(20000)

        self.rent_lift = QDoubleSpinBox()
        self.rent_lift.setMaximum(5000)
        self.rent_lift.setValue(200)

        self.timeline = QSpinBox()
        self.timeline.setMaximum(60)
        self.timeline.setValue(12)

        form.addRow("Total Renovation Budget:", self.total_budget)
        form.addRow("Cost per Unit:", self.cost_per_unit)
        form.addRow("Rent Lift per Unit:", self.rent_lift)
        form.addRow("Timeline (months):", self.timeline)
        layout.addLayout(form)

    def get_data(self):
        return RenovationData(
            total_budget=self.total_budget.value(),
            cost_per_unit=self.cost_per_unit.value(),
            rent_lift=self.rent_lift.value(),
            timeline_months=self.timeline.value()
        )

    def set_data(self, d):
        self.total_budget.setValue(d["total_budget"])
        self.cost_per_unit.setValue(d["cost_per_unit"])
        self.rent_lift.setValue(d["rent_lift"])
        self.timeline.setValue(d["timeline_months"])


class FinancingView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Financing Inputs")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        form = QFormLayout()
        self.purchase_price = QDoubleSpinBox()
        self.purchase_price.setMaximum(1e9)
        self.purchase_price.setValue(1650000)

        self.vacancy = QDoubleSpinBox()
        self.vacancy.setSuffix(" %")
        self.vacancy.setValue(5)

        self.expense_ratio = QDoubleSpinBox()
        self.expense_ratio.setSuffix(" %")
        self.expense_ratio.setValue(45)

        self.ltv = QDoubleSpinBox()
        self.ltv.setSuffix(" %")
        self.ltv.setValue(75)

        self.rate = QDoubleSpinBox()
        self.rate.setSuffix(" %")
        self.rate.setValue(6)

        self.amort = QSpinBox()
        self.amort.setValue(30)

        self.exit_cap = QDoubleSpinBox()
        self.exit_cap.setSuffix(" %")
        self.exit_cap.setValue(6)

        form.addRow("Purchase Price:", self.purchase_price)
        form.addRow("Vacancy Rate:", self.vacancy)
        form.addRow("Expense Ratio:", self.expense_ratio)
        form.addRow("Loan-to-Value:", self.ltv)
        form.addRow("Interest Rate:", self.rate)
        form.addRow("Amortization (years):", self.amort)
        form.addRow("Exit Cap Rate:", self.exit_cap)
        layout.addLayout(form)

    def get_data(self):
        return {
            "purchase_price": self.purchase_price.value(),
            "vacancy_rate": self.vacancy.value() / 100.0,
            "expense_ratio": self.expense_ratio.value() / 100.0,
            "ltv": self.ltv.value() / 100.0,
            "interest_rate": self.rate.value() / 100.0,
            "amort_years": self.amort.value(),
            "exit_cap_rate": self.exit_cap.value() / 100.0
        }

    def set_data(self, d):
        self.purchase_price.setValue(d["purchase_price"])
        self.vacancy.setValue(d["vacancy_rate"] * 100)
        self.expense_ratio.setValue(d["expense_ratio"] * 100)
        self.ltv.setValue(d["ltv"] * 100)
        self.rate.setValue(d["interest_rate"] * 100)
        self.amort.setValue(d["amort_years"])
        self.exit_cap.setValue(d["exit_cap_rate"] * 100)


class ResultsView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Results Summary")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text)

    def set_text(self, txt):
        self.text.setPlainText(txt)


class GraphsView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("Graphs (NOI, Cash Flow, Value)")
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        self.fig, self.ax = plt.subplots(figsize=(5, 3))
        self.canvas = FigureCanvas(self.fig)
        layout.addWidget(self.canvas)

        self.popup_btn = QPushButton("Open Full-Screen Graphs")
        layout.addWidget(self.popup_btn)
        self.popup_btn.clicked.connect(self.open_popup)

        self.noi_list = []
        self.cf_list = []
        self.val_list = []

    def update_graphs(self, noi_list, cf_list, val_list):
        self.noi_list = noi_list
        self.cf_list = cf_list
        self.val_list = val_list

        self.ax.clear()
        years = list(range(1, len(noi_list) + 1))
        self.ax.plot(years, noi_list, label="NOI")
        self.ax.plot(years, cf_list, label="Cash Flow")
        self.ax.plot(years, val_list, label="Property Value")
        self.ax.set_xlabel("Year")
        self.ax.legend()
        self.canvas.draw()

    def open_popup(self):
        if not self.noi_list:
            return
        fig, ax = plt.subplots(figsize=(10, 6))
        years = list(range(1, len(self.noi_list) + 1))
        ax.plot(years, self.noi_list, label="NOI")
        ax.plot(years, self.cf_list, label="Cash Flow")
        ax.plot(years, self.val_list, label="Property Value")
        ax.set_xlabel("Year")
        ax.set_title("Financial Graphs")
        ax.legend()
        plt.show()


# ---------- PDF Export ----------

def export_pdf(filename, deal: DealData, noi_list, cf_list, val_list):
    c = canvas.Canvas(filename, pagesize=letter)
    w, h = letter

    # Cover
    c.setFont("Helvetica-Bold", 24)
    c.drawString(1 * inch, 10 * inch, "Multifamily Underwriting Report")
    c.setFont("Helvetica", 12)
    c.drawString(1 * inch, 9.5 * inch,
                 "Generated by Multifamily Analyzer — Enterprise Edition")
    c.showPage()

    # Summary
    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, 10.5 * inch, "Executive Summary")
    c.setFont("Helvetica", 12)
    c.drawString(1 * inch, 10 * inch,
                 f"Purchase Price: {deal.purchase_price:,.0f}")
    c.drawString(1 * inch, 9.7 * inch,
                 f"Vacancy: {deal.vacancy_rate*100:.1f}%")
    c.drawString(1 * inch, 9.4 * inch,
                 f"Expense Ratio: {deal.expense_ratio*100:.1f}%")
    c.showPage()

    # Rent roll
    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, 10.5 * inch, "Unit Rent Roll")
    c.setFont("Helvetica", 12)
    y = 10 * inch
    for u in deal.units:
        c.drawString(
            1 * inch, y, f"Unit {u.unit_number}: Current {u.current_rent:,.0f}, Market {u.market_rent:,.0f}")
        y -= 0.25 * inch
        if y < 1 * inch:
            c.showPage()
            y = 10 * inch
    c.showPage()

    # Renovation
    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, 10.5 * inch, "Renovation Summary")
    c.setFont("Helvetica", 12)
    ren = deal.renovation
    c.drawString(1 * inch, 10 * inch, f"Total Budget: {ren.total_budget:,.0f}")
    c.drawString(1 * inch, 9.7 * inch,
                 f"Cost per Unit: {ren.cost_per_unit:,.0f}")
    c.drawString(1 * inch, 9.4 * inch,
                 f"Rent Lift per Unit: {ren.rent_lift:,.0f}")
    c.drawString(1 * inch, 9.1 * inch,
                 f"Timeline: {ren.timeline_months} months")
    c.showPage()

    # Financing
    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, 10.5 * inch, "Financing Summary")
    fin = deal.financing
    c.setFont("Helvetica", 12)
    c.drawString(1 * inch, 10 * inch, f"LTV: {fin.ltv*100:.1f}%")
    c.drawString(1 * inch, 9.7 * inch,
                 f"Interest Rate: {fin.interest_rate*100:.2f}%")
    c.drawString(1 * inch, 9.4 * inch,
                 f"Amortization: {fin.amort_years} years")
    c.drawString(1 * inch, 9.1 * inch,
                 f"Exit Cap Rate: {fin.exit_cap_rate*100:.2f}%")
    c.showPage()

    # Pro forma
    c.setFont("Helvetica-Bold", 18)
    c.drawString(1 * inch, 10.5 * inch, "5-Year Pro Forma (NOI)")
    c.setFont("Helvetica", 12)
    y = 10 * inch
    for i, n in enumerate(noi_list, start=1):
        c.drawString(1 * inch, y, f"Year {i}: NOI = {n:,.0f}")
        y -= 0.25 * inch
    c.showPage()

    # Graphs
    with tempfile.TemporaryDirectory() as tmpdir:
        # NOI
        fig, ax = plt.subplots()
        years = list(range(1, len(noi_list) + 1))
        ax.plot(years, noi_list)
        ax.set_title("NOI Over Time")
        graph_path = f"{tmpdir}/noi.png"
        fig.savefig(graph_path, dpi=150)
        plt.close(fig)
        c.drawImage(graph_path, 1 * inch, 4 * inch,
                    width=5.5 * inch, preserveAspectRatio=True)
        c.showPage()

        # Cash Flow
        fig, ax = plt.subplots()
        ax.plot(years, cf_list)
        ax.set_title("Cash Flow Over Time")
        graph_path = f"{tmpdir}/cf.png"
        fig.savefig(graph_path, dpi=150)
        plt.close(fig)
        c.drawImage(graph_path, 1 * inch, 4 * inch,
                    width=5.5 * inch, preserveAspectRatio=True)
        c.showPage()

        # Value
        fig, ax = plt.subplots()
        ax.plot(years, val_list)
        ax.set_title("Property Value Over Time")
        graph_path = f"{tmpdir}/val.png"
        fig.savefig(graph_path, dpi=150)
        plt.close(fig)
        c.drawImage(graph_path, 1 * inch, 4 * inch,
                    width=5.5 * inch, preserveAspectRatio=True)
        c.showPage()

    c.save()


# ---------- Main Window with Auto-Hide Sidebar ----------

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Multifamily Analyzer — Enterprise Edition")
        self.resize(1200, 800)

        self.sidebar_expanded_width = 220
        self.sidebar_collapsed_width = 40

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(self.sidebar_expanded_width)
        self.sidebar.setStyleSheet("background-color: #2c3e50; color: white;")
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(10, 10, 10, 10)
        self.sidebar_layout.setSpacing(8)

        def make_btn(text):
            b = QPushButton(text)
            b.setStyleSheet("QPushButton { color: white; background: transparent; text-align: left; padding: 6px; }"
                            "QPushButton:hover { background-color: #34495e; }")
            b.setFlat(True)
            return b

        self.btn_units = make_btn("Unit Rent Roll")
        self.btn_reno = make_btn("Renovation")
        self.btn_fin = make_btn("Financing")
        self.btn_results = make_btn("Results Summary")
        self.btn_graphs = make_btn("Graphs")
        self.btn_save = make_btn("Save Deal")
        self.btn_load = make_btn("Load Deal")
        self.btn_pdf = make_btn("Export PDF")

        for b in [self.btn_units, self.btn_reno, self.btn_fin, self.btn_results, self.btn_graphs]:
            self.sidebar_layout.addWidget(b)

        self.sidebar_layout.addStretch()
        for b in [self.btn_save, self.btn_load, self.btn_pdf]:
            self.sidebar_layout.addWidget(b)

        main_layout.addWidget(self.sidebar)

        # Stack
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        self.units_view = UnitTableView()
        self.reno_view = RenovationView()
        self.fin_view = FinancingView()
        self.results_view = ResultsView()
        self.graphs_view = GraphsView()

        self.stack.addWidget(self.units_view)
        self.stack.addWidget(self.reno_view)
        self.stack.addWidget(self.fin_view)
        self.stack.addWidget(self.results_view)
        self.stack.addWidget(self.graphs_view)

        # Connections
        self.btn_units.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.units_view))
        self.btn_reno.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.reno_view))
        self.btn_fin.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.fin_view))
        self.btn_results.clicked.connect(self.show_results)
        self.btn_graphs.clicked.connect(self.show_graphs)
        self.btn_save.clicked.connect(self.save_deal)
        self.btn_load.clicked.connect(self.load_deal)
        self.btn_pdf.clicked.connect(self.export_pdf)

        # Sidebar animation
        self.anim = QPropertyAnimation(self.sidebar, b"maximumWidth")
        self.anim.setDuration(200)
        self.anim.setEasingCurve(QEasingCurve.InOutQuad)
        self.sidebar.setMaximumWidth(self.sidebar_expanded_width)

        self.sidebar.enterEvent = self.sidebar_enter
        self.sidebar.leaveEvent = self.sidebar_leave

    def sidebar_enter(self, event):
        self.anim.stop()
        self.anim.setStartValue(self.sidebar.width())
        self.anim.setEndValue(self.sidebar_expanded_width)
        self.anim.start()

    def sidebar_leave(self, event):
        # Only collapse if mouse really left to the right
        if self.sidebar.mapFromGlobal(self.cursor().pos()).x() > self.sidebar.width():
            self.anim.stop()
            self.anim.setStartValue(self.sidebar.width())
            self.anim.setEndValue(self.sidebar_collapsed_width)
            self.anim.start()

    def collect_deal(self):
        units = self.units_view.get_units()
        fin = self.fin_view.get_data()
        ren = self.reno_view.get_data()

        deal = DealData(
            purchase_price=fin["purchase_price"],
            vacancy_rate=fin["vacancy_rate"],
            expense_ratio=fin["expense_ratio"],
            units=units,
            renovation=ren,
            financing=FinancingData(
                ltv=fin["ltv"],
                interest_rate=fin["interest_rate"],
                amort_years=fin["amort_years"],
                exit_cap_rate=fin["exit_cap_rate"]
            )
        )
        return deal

    def compute_core(self, deal: DealData):
        gpr = annual_gpr(deal.units)
        egi = annual_egi(gpr, deal.vacancy_rate)
        exp = annual_expenses(egi, deal.expense_ratio)
        noi_y1 = noi(egi, exp)
        ads = annual_debt_service(
            deal.purchase_price,
            deal.financing.ltv,
            deal.financing.interest_rate,
            deal.financing.amort_years
        )
        dscr_val = dscr(noi_y1, ads)
        cf_y1 = cash_flow(noi_y1, ads)
        noi_list = project_noi_5y(noi_y1)
        val_list = [exit_value(n, deal.financing.exit_cap_rate)
                    for n in noi_list]
        cf_list = [cash_flow(n, ads) for n in noi_list]
        return {
            "gpr": gpr,
            "egi": egi,
            "exp": exp,
            "noi_y1": noi_y1,
            "ads": ads,
            "dscr": dscr_val,
            "cf_y1": cf_y1,
            "noi_list": noi_list,
            "cf_list": cf_list,
            "val_list": val_list
        }

    def show_results(self):
        deal = self.collect_deal()
        res = self.compute_core(deal)
        txt = []
        txt.append("=== Year 1 Summary ===")
        txt.append(f"GPR: {res['gpr']:,.0f}")
        txt.append(f"EGI: {res['egi']:,.0f}")
        txt.append(f"Expenses: {res['exp']:,.0f}")
        txt.append(f"NOI (Year 1): {res['noi_y1']:,.0f}")
        txt.append(f"Annual Debt Service: {res['ads']:,.0f}")
        txt.append(f"DSCR: {res['dscr']:.2f}")
        txt.append(f"Cash Flow (Year 1): {res['cf_y1']:,.0f}")
        txt.append("")
        txt.append("=== 5-Year NOI Projection ===")
        for i, n in enumerate(res["noi_list"], start=1):
            txt.append(f"Year {i}: {n:,.0f}")
        self.results_view.set_text("\n".join(txt))
        self.stack.setCurrentWidget(self.results_view)

    def show_graphs(self):
        deal = self.collect_deal()
        res = self.compute_core(deal)
        self.graphs_view.update_graphs(
            res["noi_list"], res["cf_list"], res["val_list"])
        self.stack.setCurrentWidget(self.graphs_view)

    def save_deal(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save Deal", "", "JSON Files (*.json)")
        if not path:
            return
        deal = self.collect_deal()
        data = {
            "purchase_price": deal.purchase_price,
            "vacancy_rate": deal.vacancy_rate,
            "expense_ratio": deal.expense_ratio,
            "units": [asdict(u) for u in deal.units],
            "renovation": asdict(deal.renovation),
            "financing": asdict(deal.financing)
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=4)

    def load_deal(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Deal", "", "JSON Files (*.json)")
        if not path:
            return
        with open(path, "r") as f:
            data = json.load(f)

        # Units
        self.units_view.set_units(data["units"])
        # Renovation
        self.reno_view.set_data(data["renovation"])
        # Financing
        self.fin_view.set_data(data)

    def export_pdf(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export PDF", "", "PDF Files (*.pdf)")
        if not path:
            return
        deal = self.collect_deal()
        res = self.compute_core(deal)
        export_pdf(
            path,
            deal,
            res["noi_list"],
            res["cf_list"],
            res["val_list"]
        )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())
