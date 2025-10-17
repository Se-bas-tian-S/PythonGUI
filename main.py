import sys
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QFileDialog, QSplitter, QTableView, QHeaderView
)
from data.data_manager import DataManager
from widgets.sidebar import Sidebar
from widgets.plot_widget import PlotWidget
from widgets.toolbar import Toolbar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("CSV Table Viewer with Filtering & Visualization")
        self.resize(1000, 600)
        self.showMaximized()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        self.data_manager = DataManager()

        self.sidebar = Sidebar()
        main_layout.addWidget(self.sidebar)

        main_content_widget = QWidget()
        main_content_layout = QVBoxLayout(main_content_widget)
        main_layout.addWidget(main_content_widget)

        self.toolbar = Toolbar()
        main_content_layout.addWidget(self.toolbar)

        table_view_canvas_splitter = QSplitter(Qt.Vertical)
        self.table_view = QTableView()
        self.table_view.setSortingEnabled(True)
        self.table_view.setModel(self.data_manager.proxy_model)

        self.plot_widget = PlotWidget(self)
        table_view_canvas_splitter.addWidget(self.table_view)
        table_view_canvas_splitter.addWidget(self.plot_widget)
        main_content_layout.addWidget(table_view_canvas_splitter)

        table_view_canvas_splitter.setSizes([100, 80])

        self.plot_mode = "Individual"
        self.x_axis_mode = "consecutive"

        self.data_manager.model.data_updated.connect(self.plot_data)
        self.data_manager.data_loaded.connect(self.on_data_loaded)
        self.sidebar.filters_changed.connect(self.update_filters)
        self.sidebar.plot_mode_changed.connect(self.update_plot_mode)
        self.sidebar.x_axis_mode_changed.connect(self.update_x_axis_mode)
        self.sidebar.plot_columns_changed.connect(self.plot_data)
        self.toolbar.load_csv_clicked.connect(self.load_csv)
        self.toolbar.toggle_sidebar_clicked.connect(self.toggle_sidebar)

    def on_data_loaded(self):
        self.table_view.resizeColumnsToContents()
        header = self.table_view.horizontalHeader()
        last_col_index = self.data_manager.model.columnCount() - 1
        if last_col_index > 0:
            header.setSectionResizeMode(last_col_index, QHeaderView.Stretch)
        self.plot_data()

    def load_csv(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open CSV File", "", "CSV files (*.csv)")
        if file_name:
            self.data_manager.load_csv(file_name)

    def toggle_sidebar(self):
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def update_filters(self):
        comment_text, comment_enabled = self.sidebar.get_comment_filter()
        self.data_manager.update_comment_filter(comment_text, comment_enabled)

        long_checked, short_checked = self.sidebar.get_direction_filter()
        self.data_manager.update_direction_filter(long_checked, short_checked)
        self.plot_data()

    def update_plot_mode(self, mode):
        self.plot_mode = mode
        self.plot_data()

    def update_x_axis_mode(self, mode):
        self.x_axis_mode = mode
        self.plot_data()

    def plot_data(self):
        plot_columns = self.sidebar.get_plot_columns()
        self.plot_widget.plot_data(
            self.data_manager.df,
            self.data_manager.proxy_model,
            self.data_manager.model,
            plot_columns,
            self.x_axis_mode,
            self.plot_mode
        )

    def showEvent(self, event):
        self.setFocus()
        super().showEvent(event)


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()