from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QFormLayout, QMessageBox
)
from PySide6.QtCore import Qt
from app.repositories.user_repository import UserRepository
from argon2 import PasswordHasher

class CustomerProfilePage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.repo = UserRepository()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("My Profile")
        title.setObjectName("title")
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        
        self.name_input = QLineEdit(self.user.full_name)
        self.email_input = QLineEdit(self.user.email)
        self.email_input.setReadOnly(True) # Don't allow changing email for simplicity
        self.email_input.setStyleSheet("background-color: #F5F7F9; color: #667085;")
        self.phone_input = QLineEdit(self.user.phone if self.user.phone else "")
        self.address_input = QLineEdit(self.user.address if self.user.address else "")
        
        form_layout.addRow("<b>Full Name:</b>", self.name_input)
        form_layout.addRow("<b>Email (Read-Only):</b>", self.email_input)
        form_layout.addRow("<b>Phone Number:</b>", self.phone_input)
        form_layout.addRow("<b>Shipping Address:</b>", self.address_input)
        
        layout.addLayout(form_layout)
        
        layout.addSpacing(20)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save Changes")
        save_btn.setObjectName("success")
        save_btn.clicked.connect(self.save_profile)
        btn_layout.addWidget(save_btn)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Password Section
        layout.addSpacing(40)
        layout.addWidget(QLabel("<h2>Change Password</h2>"))
        
        pwd_form = QFormLayout()
        pwd_form.setSpacing(15)
        self.new_pwd_input = QLineEdit()
        self.new_pwd_input.setEchoMode(QLineEdit.Password)
        self.new_pwd_input.setPlaceholderText("Enter new password")
        
        pwd_form.addRow("<b>New Password:</b>", self.new_pwd_input)
        layout.addLayout(pwd_form)
        
        pwd_btn_layout = QHBoxLayout()
        pwd_btn = QPushButton("Update Password")
        pwd_btn.setObjectName("danger")
        pwd_btn.clicked.connect(self.update_password)
        pwd_btn_layout.addWidget(pwd_btn)
        pwd_btn_layout.addStretch()
        
        layout.addLayout(pwd_btn_layout)
        layout.addStretch()

    def save_profile(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Name is required.")
            return
            
        self.user.full_name = name
        self.user.phone = self.phone_input.text().strip()
        self.user.address = self.address_input.text().strip()
        
        try:
            self.repo.update(self.user)
            QMessageBox.information(self, "Success", "Profile updated successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update profile: {e}")

    def update_password(self):
        new_pwd = self.new_pwd_input.text()
        if not new_pwd:
            QMessageBox.warning(self, "Error", "Password cannot be empty.")
            return
            
        ph = PasswordHasher()
        self.user.password_hash = ph.hash(new_pwd)
        
        try:
            self.repo.update(self.user)
            self.new_pwd_input.clear()
            QMessageBox.information(self, "Success", "Password updated successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update password: {e}")
