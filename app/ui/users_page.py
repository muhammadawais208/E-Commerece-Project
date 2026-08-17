from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QLineEdit, QDialog, QFormLayout, QMessageBox, QComboBox
)
from PySide6.QtCore import Qt
from app.repositories.user_repository import UserRepository
from argon2 import PasswordHasher

class UsersPage(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = UserRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        title = QLabel("User Management")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by email or name...")
        self.search_input.textChanged.connect(self.load_data)
        self.search_input.setFixedWidth(250)
        header_layout.addWidget(self.search_input)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add User")
        add_btn.setObjectName("success")
        add_btn.clicked.connect(self.show_add_dialog)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Email", "Role", "Status", "Joined", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

    def load_data(self):
        search = self.search_input.text().strip()
        users = self.repo.get_all(search=search if search else None)
        
        self.table.setRowCount(0)
        if not users:
            self.table.setRowCount(1)
            item = QTableWidgetItem("No users found.")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(0, 0, item)
            self.table.setSpan(0, 0, 1, 7)
            return

        self.table.setRowCount(len(users))
        for row, u in enumerate(users):
            self.table.setItem(row, 0, QTableWidgetItem(str(u.id)))
            self.table.setItem(row, 1, QTableWidgetItem(u.full_name))
            self.table.setItem(row, 2, QTableWidgetItem(u.email))
            self.table.setItem(row, 3, QTableWidgetItem(u.role))
            self.table.setItem(row, 4, QTableWidgetItem("Active" if u.is_active else "Inactive"))
            date_str = u.created_at.strftime("%Y-%m-%d") if u.created_at else "N/A"
            self.table.setItem(row, 5, QTableWidgetItem(date_str))
            
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda checked, user=u: self.show_edit_dialog(user))
            self.table.setCellWidget(row, 6, edit_btn)

    def show_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add User")
        dialog.resize(400, 300)
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        name_input = QLineEdit()
        email_input = QLineEdit()
        pass_input = QLineEdit()
        pass_input.setEchoMode(QLineEdit.Password)
        phone_input = QLineEdit()
        address_input = QLineEdit()
        role_combo = QComboBox()
        role_combo.addItems(["CUSTOMER", "ADMIN"])
        
        form_layout.addRow("Full Name:", name_input)
        form_layout.addRow("Email:", email_input)
        form_layout.addRow("Password:", pass_input)
        form_layout.addRow("Phone:", phone_input)
        form_layout.addRow("Address:", address_input)
        form_layout.addRow("Role:", role_combo)
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setObjectName("success")
        cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        def on_save():
            name = name_input.text().strip()
            email = email_input.text().strip()
            password = pass_input.text()
            
            if not name or not email or not password:
                QMessageBox.warning(dialog, "Error", "Name, email and password are required.")
                return
                
            from app.models import User
            ph = PasswordHasher()
            pwd_hash = ph.hash(password)
            
            new_user = User(
                id=None,
                full_name=name,
                email=email,
                password_hash=pwd_hash,
                phone=phone_input.text().strip(),
                address=address_input.text().strip(),
                role=role_combo.currentText(),
                is_active=True
            )
            
            try:
                self.repo.create(new_user)
                self.load_data()
                dialog.accept()
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to add user: {e}")
                
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        
        dialog.exec()

    def show_edit_dialog(self, user):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit User - {user.full_name}")
        dialog.resize(400, 300)
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        name_input = QLineEdit(user.full_name)
        phone_input = QLineEdit(user.phone if user.phone else "")
        address_input = QLineEdit(user.address if user.address else "")
        
        role_combo = QComboBox()
        role_combo.addItems(["CUSTOMER", "ADMIN"])
        role_combo.setCurrentText(user.role)
        
        status_combo = QComboBox()
        status_combo.addItems(["Active", "Inactive"])
        status_combo.setCurrentText("Active" if user.is_active else "Inactive")
        
        form_layout.addRow("Full Name:", name_input)
        form_layout.addRow("Phone:", phone_input)
        form_layout.addRow("Address:", address_input)
        form_layout.addRow("Role:", role_combo)
        form_layout.addRow("Status:", status_combo)
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Update")
        save_btn.setObjectName("success")
        cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        def on_save():
            name = name_input.text().strip()
            if not name:
                QMessageBox.warning(dialog, "Error", "Name is required.")
                return
                
            user.full_name = name
            user.phone = phone_input.text().strip()
            user.address = address_input.text().strip()
            user.role = role_combo.currentText()
            user.is_active = (status_combo.currentText() == "Active")
            
            try:
                self.repo.update(user)
                self.load_data()
                dialog.accept()
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to update user: {e}")
                
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        
        dialog.exec()
