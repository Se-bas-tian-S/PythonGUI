from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QCheckBox, QComboBox
from PyQt5.QtCore import pyqtSignal


class Sidebar(QWidget):
    filters_changed = pyqtSignal()
    plot_mode_changed = pyqtSignal(str)
    x_axis_mode_changed = pyqtSignal(str)
    plot_columns_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(250)
        self.setStyleSheet("background-color: #403e3e; color: white;")
        self.layout = QVBoxLayout(self)

        self._add_comment_filter()
        self._add_plot_modes()
        self._add_plot_column_selectors()
        self._add_x_axis_combobox()
        self._add_direction_filter()

        self.layout.addStretch()

    def _add_comment_filter(self):
        filter_label = QLabel("Filter:")
        self.filter_input = QLineEdit()
        self.filter_checkbox = QCheckBox("Enable Filter")
        self.filter_input.setStyleSheet("background-color: white; color: black;")
        self.filter_input.setPlaceholderText("Comment filter...")
        self.layout.addWidget(filter_label)
        self.layout.addWidget(self.filter_input)
        self.layout.addWidget(self.filter_checkbox)
        self.filter_input.textChanged.connect(self.filters_changed)
        self.filter_checkbox.stateChanged.connect(self.filters_changed)

    def _add_plot_modes(self):
        plot_mode_label = QLabel("Plot Mode:")
        self.plot_mode_combo = QComboBox()
        self.plot_mode_combo.addItems(["Individual", "Cumulative"])
        self.plot_mode_combo.setStyleSheet("background-color: white; color: black;")
        self.layout.addWidget(plot_mode_label)
        self.layout.addWidget(self.plot_mode_combo)
        self.plot_mode_combo.currentTextChanged.connect(self.plot_mode_changed)

    def _add_plot_column_selectors(self):
        plot_column_label = QLabel("Plot Columns:")
        self.balance_checkbox = QCheckBox("Balance")
        self.swap_checkbox = QCheckBox("Swap")
        self.commission_checkbox = QCheckBox("Commission")
        self.balance_checkbox.setChecked(True)
        self.swap_checkbox.setChecked(True)
        self.commission_checkbox.setChecked(True)
        self.layout.addWidget(plot_column_label)
        self.layout.addWidget(self.balance_checkbox)
        self.layout.addWidget(self.swap_checkbox)
        self.layout.addWidget(self.commission_checkbox)
        self.balance_checkbox.stateChanged.connect(self.plot_columns_changed)
        self.swap_checkbox.stateChanged.connect(self.plot_columns_changed)
        self.commission_checkbox.stateChanged.connect(self.plot_columns_changed)

    def _add_x_axis_combobox(self):
        label = QLabel("X-Axis Mode:")
        self.x_axis_mode_combo = QComboBox()
        self.x_axis_mode_combo.addItems(["consecutive", "opening time", "closing time"])
        self.x_axis_mode_combo.setStyleSheet("background-color: white; color: black;")
        self.layout.addWidget(label)
        self.layout.addWidget(self.x_axis_mode_combo)
        self.x_axis_mode_combo.currentTextChanged.connect(self.x_axis_mode_changed)

    def _add_direction_filter(self):
        direction_filter_label = QLabel("Directions:")
        self.long_checkbox = QCheckBox("Long")
        self.short_checkbox = QCheckBox("Short")
        self.long_checkbox.setChecked(True)
        self.short_checkbox.setChecked(True)
        self.layout.addWidget(direction_filter_label)
        self.layout.addWidget(self.long_checkbox)
        self.layout.addWidget(self.short_checkbox)
        self.long_checkbox.stateChanged.connect(self.filters_changed)
        self.short_checkbox.stateChanged.connect(self.filters_changed)

    def get_comment_filter(self):
        return self.filter_input.text(), self.filter_checkbox.isChecked()

    def get_direction_filter(self):
        return self.long_checkbox.isChecked(), self.short_checkbox.isChecked()

    def get_plot_columns(self):
        return {
            "balance": self.balance_checkbox.isChecked(),
            "swap": self.swap_checkbox.isChecked(),
            "commission": self.commission_checkbox.isChecked()
        }