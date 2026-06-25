from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFormLayout, QDoubleSpinBox, QSpinBox

class RenovationView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Renovation & Rent Lift"))

        form = QFormLayout()
        layout.addLayout(form)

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
