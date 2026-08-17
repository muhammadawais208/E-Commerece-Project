import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from app.ui.login_window import LoginWindow
from app.ui.main_window import MainWindow
from app.services.auth_service import AuthService
from database.connection import test_connection

class Application:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.apply_global_style()
        self.auth_service = AuthService()
        self.login_window = None
        self.main_window = None

    def apply_global_style(self):
        style = """
        QMainWindow {
            background-color: #F5F7F9;
        }
        QWidget {
            font-family: "Segoe UI", "Inter", Arial, sans-serif;
            font-size: 10pt;
            color: #1F2933;
        }
        
        /* Buttons */
        QPushButton {
            background-color: #29465B;
            color: white;
            border: none;
            padding: 10px 18px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #35617D;
        }
        QPushButton:pressed {
            background-color: #1a2f3d;
        }
        QPushButton:disabled {
            background-color: #D9E0E6;
            color: #667085;
        }
        
        QPushButton#secondary {
            background-color: transparent;
            color: #29465B;
            border: 1px solid #29465B;
        }
        QPushButton#secondary:hover {
            background-color: #F5F7F9;
        }
        
        QPushButton#danger {
            background-color: #C0392B;
        }
        QPushButton#danger:hover {
            background-color: #e74c3c;
        }
        
        QPushButton#success {
            background-color: #2E7D5B;
        }
        QPushButton#success:hover {
            background-color: #27ae60;
        }
        
        /* Inputs - Fixed height/padding to prevent clipping */
        QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
            padding: 8px 12px;
            min-height: 24px; /* Total height ~40px */
            border: 1px solid #D9E0E6;
            border-radius: 6px;
            background-color: white;
            selection-background-color: #29465B;
        }
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus {
            border: 1px solid #35617D;
            background-color: #ffffff;
        }
        
        /* Tables */
        QTableWidget {
            background-color: white;
            border: 1px solid #D9E0E6;
            border-radius: 8px;
            gridline-color: #F1F5F9;
            selection-background-color: #E2E8F0;
            selection-color: #1F2933;
            alternate-background-color: #FAFCFF;
        }
        QHeaderView::section {
            background-color: #F8FAFC;
            padding: 10px;
            border: none;
            border-bottom: 2px solid #D9E0E6;
            border-right: 1px solid #F1F5F9;
            font-weight: bold;
            color: #667085;
            text-transform: uppercase;
            font-size: 8pt;
        }
        QTableWidget::item {
            padding: 5px;
            border-bottom: 1px solid #F1F5F9;
            color: #1F2933;
        }
        
        /* Labels */
        QLabel#title {
            font-size: 20pt;
            font-weight: bold;
            color: #29465B;
        }
        QLabel#subtitle {
            font-size: 14pt;
            color: #667085;
        }
        
        /* Scrollbars */
        QScrollBar:vertical {
            border: none;
            background: #F5F7F9;
            width: 10px;
            margin: 0px 0px 0px 0px;
        }
        QScrollBar::handle:vertical {
            background: #CBD5E1;
            min-height: 20px;
            border-radius: 5px;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        """
        self.app.setStyleSheet(style)

    def start(self):
        if not test_connection():
            msg = QMessageBox()
            msg.setIcon(QMessageBox.Critical)
            msg.setText("Database Connection Failed")
            msg.setInformativeText("Could not connect to the MySQL database. Please ensure XAMPP MySQL is running and .env is configured correctly.")
            msg.setWindowTitle("Error")
            msg.exec()
            return

        self.show_login()
        sys.exit(self.app.exec())

    def show_login(self):
        if self.main_window:
            self.main_window.close()
        self.login_window = LoginWindow(self.auth_service)
        self.login_window.login_successful.connect(self.show_main_window)
        self.login_window.show()

    def show_main_window(self):
        if self.login_window:
            self.login_window.close()
        self.main_window = MainWindow(self.auth_service)
        self.main_window.logout_requested.connect(self.show_login)
        self.main_window.show()

if __name__ == "__main__":
    app = Application()
    app.start()
