from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import pyqtSignal


class Toolbar(QWidget):
    load_csv_clicked = pyqtSignal()
    toggle_sidebar_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout(self)

        self.toggle_button = QPushButton("Toggle Sidebar")
        self.load_button = QPushButton("Load CSV")

        self.layout.addWidget(self.toggle_button)
        self.layout.addWidget(self.load_button)
        self.layout.addStretch()

        self.load_button.clicked.connect(self.load_csv_clicked)
        self.toggle_button.clicked.connect(self.toggle_sidebar_clicked)