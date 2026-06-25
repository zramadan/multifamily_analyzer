from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QLabel, QSpinBox, QDoubleSpinBox

class UnitTableView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        # Title
        layout.addWidget(QLabel("Unit-by-Unit Rent Roll"))

        # Table
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Unit #", "Current Rent", "Market Rent"])
        layout.addWidget(self.table)

        # Buttons
        btn_layout = QHBoxLayout()
        layout.addLayout(btn_layout)

        add_btn = QPushButton("Add Unit")
        remove_btn = QPushButton("Remove Selected")
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(remove_btn)

        add_btn.clicked.connect(self.add_unit_row)
        remove_btn.clicked.connect(self.remove_selected_row)

    def add_unit_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.setItem(row, 1, QTableWidgetItem("0"))
        self.table.setItem(row, 2, QTableWidgetItem("0"))

    def remove_selected_row(self):
        selected = self.table.currentRow()
        if selected >= 0:
            self.table.removeRow(selected)

    def get_units(self):
        units = []
        for row in range(self.table.rowCount()):
            unit_number = int(self.table.item(row, 0).text())
            current_rent = float(self.table.item(row, 1).text())
            market_rent = float(self.table.item(row, 2).text())
            units.append((unit_number, current_rent, market_rent))
        return units
