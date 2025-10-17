import pandas as pd
from PyQt5.QtCore import QObject, pyqtSignal, Qt
from data.pandas_data_model import PandasModel
from data.custom_proxy_model import CustomProxyModel


class DataManager(QObject):
    data_loaded = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.df = pd.DataFrame()
        self.model = PandasModel()
        self.proxy_model = CustomProxyModel()
        self.proxy_model.setSortRole(Qt.EditRole)
        self.proxy_model.setSourceModel(self.model)

    def load_csv(self, file_name):
        try:
            self.df = pd.read_csv(file_name, encoding="utf-16")
            if 'Open Time' in self.df.columns:
                self.df['Open Time'] = pd.to_datetime(self.df['Open Time'])
            if 'Close Time' in self.df.columns:
                self.df['Close Time'] = pd.to_datetime(self.df['Close Time'])
            self.model.set_data_frame(self.df)
            self.data_loaded.emit()
            return True
        except Exception as e:
            print(f"Failed to load CSV: {e}")
            return False

    def update_comment_filter(self, text, is_enabled):
        self.proxy_model.set_comment_filter(text, is_enabled)

    def update_direction_filter(self, long_checked, short_checked):
        if long_checked and short_checked:
            self.proxy_model.set_direction_filter("Both")
        elif short_checked:
            self.proxy_model.set_direction_filter("Short")
        elif long_checked:
            self.proxy_model.set_direction_filter("Long")
        else:
            self.proxy_model.set_direction_filter("")