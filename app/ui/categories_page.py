from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QLineEdit, QDialog, QFormLayout, QMessageBox
)
from PySide6.QtCore import Qt
from app.repositories.category_repository import CategoryRepository
from app.models import Category

class CategoriesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = CategoryRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        title = QLabel("Categories Management")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add Category")
        add_btn.setObjectName("success")
        add_btn.clicked.connect(self.show_add_dialog)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Description", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

    def load_data(self):
        cats = self.repo.get_all()
        
        self.table.setRowCount(0)
        if not cats:
            self.table.setRowCount(1)
            item = QTableWidgetItem("No categories found.")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(0, 0, item)
            self.table.setSpan(0, 0, 1, 4)
            return

        self.table.setRowCount(len(cats))
        for row, c in enumerate(cats):
            self.table.setItem(row, 0, QTableWidgetItem(str(c.id)))
            self.table.setItem(row, 1, QTableWidgetItem(c.name))
            self.table.setItem(row, 2, QTableWidgetItem(c.description if c.description else ""))
            
            btn_layout = QHBoxLayout()
            btn_widget = QWidget()
            btn_widget.setLayout(btn_layout)
            btn_layout.setContentsMargins(0, 0, 0, 0)
            
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda checked, cat=c: self.show_edit_dialog(cat))
            del_btn = QPushButton("Delete")
            del_btn.setObjectName("danger")
            del_btn.clicked.connect(lambda checked, cat_id=c.id: self.delete_category(cat_id))
            
            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(del_btn)
            
            self.table.setCellWidget(row, 3, btn_widget)

    def show_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Category")
        dialog.resize(300, 200)
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        name_input = QLineEdit()
        desc_input = QLineEdit()
        form_layout.addRow("Name:", name_input)
        form_layout.addRow("Description:", desc_input)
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
            if not name:
                QMessageBox.warning(dialog, "Error", "Category name is required.")
                return
            
            cat = Category(id=None, name=name, description=desc_input.text().strip())
            try:
                self.repo.create(cat)
                self.load_data()
                dialog.accept()
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to add category (Name might be duplicate): {e}")
                
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def show_edit_dialog(self, category):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit Category - {category.name}")
        dialog.resize(300, 200)
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        name_input = QLineEdit(category.name)
        desc_input = QLineEdit(category.description if category.description else "")
        form_layout.addRow("Name:", name_input)
        form_layout.addRow("Description:", desc_input)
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
                QMessageBox.warning(dialog, "Error", "Category name is required.")
                return
            
            category.name = name
            category.description = desc_input.text().strip()
            try:
                self.repo.update(category)
                self.load_data()
                dialog.accept()
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to update category: {e}")
                
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def delete_category(self, cat_id):
        confirm = QMessageBox.question(self, "Confirm Delete", "Are you sure you want to delete this category? This will fail if there are products assigned to it.")
        if confirm == QMessageBox.Yes:
            try:
                self.repo.delete(cat_id)
                self.load_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not delete category. Please ensure no products are associated with it.\nError: {e}")
