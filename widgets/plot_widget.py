import pandas as pd
import numpy as np
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.lines import Line2D
from matplotlib.dates import num2date, date2num
from typing import cast
from matplotlib.backend_bases import MouseEvent, Event


class PlotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ax = self.canvas.figure.add_subplot(111)
        self.annot = self.ax.annotate("", xy=(0, 0), xytext=(-20, 20), textcoords="offset points",
                                      bbox=dict(boxstyle="round", fc="w"),
                                      arrowprops=dict(arrowstyle="->"))
        self.annot.set_visible(False)
        self.line = Line2D([0], [0])
        self.canvas.mpl_connect("motion_notify_event", self.hover)

        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)

    def plot_data(self, df, proxy_model, model, plot_columns, x_axis_mode, plot_mode):
        self.ax.clear()
        self.annot = self.ax.annotate("", xy=(0, 0), xytext=(-20, 20), textcoords="offset points",
                                      bbox=dict(boxstyle="round", fc="w"),
                                      arrowprops=dict(arrowstyle="->"))
        self.annot.set_visible(False)

        if not df.empty:
            visible_source_indices = {proxy_model.mapToSource(proxy_model.index(row, 0)).row()
                                      for row in range(proxy_model.rowCount())}
            checked_mask = model.get_checked_rows_mask()
            indices_to_plot = [i for i, is_checked in enumerate(checked_mask) if
                               is_checked and i in visible_source_indices]
            plotted_df = df.iloc[indices_to_plot]

            if not plotted_df.empty:
                try:
                    y_values = pd.Series(np.zeros(len(plotted_df)), index=plotted_df.index)
                    selected_columns = []

                    if plot_columns["balance"]:
                        y_values += plotted_df['Profit'].fillna(0)
                        selected_columns.append('Balance')
                    if plot_columns["swap"]:
                        y_values += plotted_df['Swap'].fillna(0)
                        selected_columns.append('Swap')
                    if plot_columns["commission"]:
                        y_values += plotted_df['Commission'].fillna(0)
                        selected_columns.append('Commission')

                    if not selected_columns:
                        self.line = Line2D([0], [0])
                        self.ax.text(0.5, 0.5, "No data selected", ha="center", va="center",
                                     transform=self.ax.transAxes)
                        self.canvas.draw()
                        return

                    x_label = ""
                    x_values = ""
                    if x_axis_mode == "consecutive":
                        x_values = np.arange(len(plotted_df))
                        x_label = "Trade Number"
                    elif x_axis_mode == "opening time":
                        x_values = plotted_df['Open Time']
                        x_label = "Opening Time"
                    elif x_axis_mode == "closing time":
                        x_values = plotted_df['Close Time']
                        x_label = "Closing Time"

                    title = f"Plot of {', '.join(selected_columns)} vs {x_label}"

                    if plot_mode == "Cumulative":
                        y_values = y_values.cumsum()
                        title = f"Cumulative {title}"

                    self.line, = self.ax.plot(x_values,
                                              y_values,
                                              marker='o',
                                              markersize=3,
                                              linestyle='-',
                                              color='skyblue')
                    self.ax.set_title(title)
                    self.ax.grid(True)

                    if x_axis_mode in ["opening time", "closing time"]:
                        self.figure.autofmt_xdate()
                    else:
                        for text in self.ax.get_xticklabels()[1::2]:
                            text.set_y(-0.04)

                except KeyError as e:
                    self.ax.text(0.5, 0.5, f"Column not found: {e}\nPlease check your CSV file.",
                                 ha="center", va="center", transform=self.ax.transAxes)
                except Exception as e:
                    self.ax.text(0.5, 0.5, f"Could not plot Graph, Exception:\n{e}",
                                 ha="center", va="center", transform=self.ax.transAxes)
        else:
            self.ax.text(0.5, 0.5, "No data loaded", ha="center", va="center", transform=self.ax.transAxes)

        self.canvas.draw()

    def update_annot(self, ind, x_axis_mode):
        idx = ind["ind"][0]
        x, y = self.line.get_data()

        raw_x_val = x[idx]
        y_val = y[idx]

        numeric_x_val = raw_x_val
        if isinstance(raw_x_val, (np.datetime64, pd.Timestamp)):
            numeric_x_val = date2num(raw_x_val)

        self.annot.xy = (numeric_x_val, y_val)

        if x_axis_mode == "consecutive":
            x_label = "Trade Number"
            text = f"{x_label}: {int(raw_x_val)}\nValue: {y_val:.2f}"
        elif x_axis_mode in ["opening time", "closing time"]:
            if x_axis_mode == "opening time":
                x_label = "Opening Time"
            else:
                x_label = "Closing Time"
            date_str = num2date(numeric_x_val).strftime('%Y-%m-%d %H:%M:%S')
            text = f"{x_label}: {date_str}\nValue: {y_val:.2f}"
        else:
            text = f"X: {raw_x_val}\nValue: {y_val:.2f}"
        self.annot.set_text(text)
        self.annot.get_bbox_patch().set_alpha(0.4)

    def hover(self, mouse_event: Event):
        vis = self.annot.get_visible()
        event = cast(MouseEvent, mouse_event)

        if not event.inaxes:
            if vis:
                self.annot.set_visible(False)
                self.canvas.draw_idle()
            return

        x_data, y_data = self.line.get_data()
        if len(x_data) == 0:
            return

        x_data_numeric = x_data
        if isinstance(x_data[0], (np.datetime64, pd.Timestamp)):
            x_data_numeric = date2num(x_data)

        xy_pixels = self.ax.transData.transform(np.c_[x_data_numeric, y_data])
        distances_sq = np.sum((xy_pixels - (event.x, event.y)) ** 2, axis=1)
        min_dist_ind = np.argmin(distances_sq)
        pixel_threshold_sq = 10 ** 2

        if distances_sq[min_dist_ind] < pixel_threshold_sq:
            x_axis_mode = self.parent().x_axis_mode
            self.update_annot({"ind": [min_dist_ind]}, x_axis_mode)
            self.annot.set_visible(True)
            self.canvas.draw_idle()
        else:
            if vis:
                self.annot.set_visible(False)
                self.canvas.draw_idle()