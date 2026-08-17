from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QFrame, QSpacerItem, QSizePolicy, QFormLayout
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon, QAction
from app.services.auth_service import AuthService

class LoginWindow(QWidget):
    login_successful = Signal()

    def __init__(self, auth_service: AuthService):
        super().__init__()
        self.auth_service = auth_service
        self.setWindowTitle("E-Commerce Management System - Login")
        self.resize(1024, 768) # Larger default window
        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Background wrapper
        bg_wrapper = QWidget()
        bg_wrapper.setStyleSheet("background-color: #F5F7F9;")
        bg_layout = QVBoxLayout(bg_wrapper)
        bg_layout.setAlignment(Qt.AlignCenter)

        # The Login Panel Box
        container = QFrame()
        container.setObjectName("loginContainer")
        container.setStyleSheet("""
            #loginContainer {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #D9E0E6;
            }
        """)
        container.setFixedWidth(400)
        # We don't set fixed height, let it adapt to content padding naturally
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(40, 50, 40, 50)
        layout.setSpacing(25)

        # Title
        title_label = QLabel("E-COMMERCE")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24pt; font-weight: 900; letter-spacing: 2px;")
        
        subtitle_label = QLabel("Management System")
        subtitle_label.setObjectName("subtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)

        header_layout = QVBoxLayout()
        header_layout.setSpacing(5)
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)

        # Inputs using QVBoxLayout for full control
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email address")
        self.email_input.setClearButtonEnabled(True)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.handle_login)
        
        # Toggle password visibility action
        self.toggle_pwd_action = self.password_input.addAction(
            QIcon(), QLineEdit.TrailingPosition
        )
        self.toggle_pwd_action.setText("👁")
        self.toggle_pwd_action.triggered.connect(self.toggle_password_visibility)

        form_layout.addWidget(QLabel("<b>Email</b>"))
        form_layout.addWidget(self.email_input)
        form_layout.addWidget(QLabel("<b>Password</b>"))
        form_layout.addWidget(self.password_input)

        # Buttons and Error Label
        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #C0392B; font-weight: bold;")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        self.error_label.setMinimumHeight(20)

        self.login_btn = QPushButton("SIGN IN")
        self.login_btn.clicked.connect(self.handle_login)

        # Assembly
        layout.addLayout(header_layout)
        layout.addSpacing(10)
        layout.addLayout(form_layout)
        layout.addSpacing(10)
        layout.addWidget(self.error_label)
        layout.addWidget(self.login_btn)

        bg_layout.addWidget(container)
        main_layout.addWidget(bg_wrapper)

    def toggle_password_visibility(self):
        if self.password_input.echoMode() == QLineEdit.Password:
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_pwd_action.setText("🔒")
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_pwd_action.setText("👁")

    def handle_login(self):
        email = self.email_input.text().strip()
        password = self.password_input.text()

        if not email or not password:
            self.error_label.setText("Please enter email and password.")
            return

        self.login_btn.setEnabled(False)
        self.login_btn.setText("Signing In...")

        # Process events to show text change immediately
        from PySide6.QtWidgets import QApplication
        QApplication.processEvents()

        success = self.auth_service.login(email, password)
        
        if success:
            self.error_label.setText("")
            self.login_successful.emit()
        else:
            self.error_label.setText("Invalid email or password.")
            self.password_input.clear()
            self.login_btn.setEnabled(True)
            self.login_btn.setText("SIGN IN")

