import sys
from PyQt5.QtWidgets import QApplication
from views.main_window import MainWindow

def main():
    app = QApplication(sys.argv)

    # Load stylesheet
    with open("assets/styles.qss", "r") as f:
        style = f.read()
        app.setStyleSheet(style)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
