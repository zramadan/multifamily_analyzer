from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QFormLayout, QDoubleSpinBox, QSpinBox

class FinancingView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Financing Inputs"))

        form = QFormLayout()
        layout.addLayout(form)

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

        form.addRow("Loan-to-Value:", self.ltv)
        form.addRow("Interest Rate:", self.rate)
        form.addRow("Amortization (years):", self.amort)
        form.addRow("Exit Cap Rate:", self.exit_cap)
