from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QTextEdit

class ResultsView(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout()
        self.setLayout(layout)

        layout.addWidget(QLabel("Results Summary"))

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        layout.addWidget(self.text)

    def display_results(self, results_text):
        self.text.setText(results_text)
