from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QLineEdit, QComboBox, QMessageBox, QDialog, QFormLayout, QDoubleSpinBox, QSpinBox, QFileDialog
)
from PySide6.QtCore import Qt
import os
import shutil
from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.models import Product

class ProductsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = ProductRepository()
        self.cat_repo = CategoryRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Header Area
        header_layout = QHBoxLayout()
        title = QLabel("Products")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name or SKU...")
        self.search_input.textChanged.connect(self.load_data)
        self.search_input.setFixedWidth(250)
        header_layout.addWidget(self.search_input)
        
        self.cat_filter = QComboBox()
        self.cat_filter.addItem("All Categories", None)
        for c in self.cat_repo.get_all():
            self.cat_filter.addItem(c.name, c.id)
        self.cat_filter.currentIndexChanged.connect(self.load_data)
        header_layout.addWidget(self.cat_filter)
        
        header_layout.addStretch()
        
        add_btn = QPushButton("Add Product")
        add_btn.setObjectName("success")
        add_btn.clicked.connect(self.show_add_dialog)
        header_layout.addWidget(add_btn)
        
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "SKU", "Name", "Price", "Stock", "Status", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

    def load_data(self):
        search = self.search_input.text().strip()
        cat_id = self.cat_filter.currentData()
        
        products = self.repo.get_all(search=search if search else None, category_id=cat_id)
        
        self.table.setRowCount(0)
        if not products:
            self.table.setRowCount(1)
            item = QTableWidgetItem("No products found.")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(0, 2, item)
            self.table.setSpan(0, 0, 1, 7)
            return

        self.table.setRowCount(len(products))
        for row, p in enumerate(products):
            self.table.setItem(row, 0, QTableWidgetItem(str(p.id)))
            self.table.setItem(row, 1, QTableWidgetItem(p.sku))
            self.table.setItem(row, 2, QTableWidgetItem(p.name))
            self.table.setItem(row, 3, QTableWidgetItem(f"${p.price:,.2f}"))
            self.table.setItem(row, 4, QTableWidgetItem(str(p.stock_quantity)))
            self.table.setItem(row, 5, QTableWidgetItem("Active" if p.is_active else "Inactive"))
            
            # Action button
            edit_btn = QPushButton("Edit")
            edit_btn.clicked.connect(lambda checked, prod=p: self.show_edit_dialog(prod))
            self.table.setCellWidget(row, 6, edit_btn)

    def show_add_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Add Product")
        dialog.resize(400, 350)
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        name_input = QLineEdit()
        sku_input = QLineEdit()
        desc_input = QLineEdit()
        
        price_input = QDoubleSpinBox()
        price_input.setMaximum(999999.99)
        price_input.setDecimals(2)
        
        stock_input = QSpinBox()
        stock_input.setMaximum(99999)
        
        cat_combo = QComboBox()
        cats = self.cat_repo.get_all()
        for c in cats:
            cat_combo.addItem(c.name, c.id)
            
        form_layout.addRow("Name:", name_input)
        form_layout.addRow("SKU:", sku_input)
        form_layout.addRow("Category:", cat_combo)
        form_layout.addRow("Description:", desc_input)
        form_layout.addRow("Price:", price_input)
        form_layout.addRow("Stock:", stock_input)
        
        self.add_image_path = None
        img_btn = QPushButton("Browse...")
        img_lbl = QLabel("No image selected")
        def select_image():
            file_name, _ = QFileDialog.getOpenFileName(dialog, "Select Product Image", "", "Images (*.png *.jpg *.jpeg)")
            if file_name:
                self.add_image_path = file_name
                img_lbl.setText(os.path.basename(file_name))
        img_btn.clicked.connect(select_image)
        img_layout = QHBoxLayout()
        img_layout.addWidget(img_lbl)
        img_layout.addWidget(img_btn)
        form_layout.addRow("Image:", img_layout)
        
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
            sku = sku_input.text().strip()
            
            if not name or not sku:
                QMessageBox.warning(dialog, "Error", "Name and SKU are required.")
                return
                
            final_image_path = None
            if self.add_image_path:
                os.makedirs("assets/products", exist_ok=True)
                ext = os.path.splitext(self.add_image_path)[1]
                target_filename = f"{sku}{ext}"
                target_path = os.path.join("assets/products", target_filename)
                try:
                    shutil.copy2(self.add_image_path, target_path)
                    final_image_path = target_path.replace("\\", "/")
                except Exception as e:
                    print(f"Image copy failed: {e}")
                    
            p = Product(
                id=None,
                category_id=cat_combo.currentData(),
                name=name,
                description=desc_input.text().strip(),
                price=price_input.value(),
                stock_quantity=stock_input.value(),
                sku=sku,
                is_active=True,
                image_path=final_image_path
            )
            
            try:
                self.repo.create(p)
                self.load_data()
                dialog.accept()
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to add product: {e}")
                
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()

    def show_edit_dialog(self, product):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Edit Product - {product.name}")
        dialog.resize(400, 400)
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        name_input = QLineEdit(product.name)
        sku_input = QLineEdit(product.sku)
        desc_input = QLineEdit(product.description if product.description else "")
        
        price_input = QDoubleSpinBox()
        price_input.setMaximum(999999.99)
        price_input.setDecimals(2)
        price_input.setValue(float(product.price))
        
        stock_input = QSpinBox()
        stock_input.setMaximum(99999)
        stock_input.setValue(product.stock_quantity)
        
        status_combo = QComboBox()
        status_combo.addItems(["Active", "Inactive"])
        status_combo.setCurrentText("Active" if product.is_active else "Inactive")
        
        cat_combo = QComboBox()
        cats = self.cat_repo.get_all()
        for i, c in enumerate(cats):
            cat_combo.addItem(c.name, c.id)
            if c.id == product.category_id:
                cat_combo.setCurrentIndex(i)
            
        form_layout.addRow("Name:", name_input)
        form_layout.addRow("SKU:", sku_input)
        form_layout.addRow("Category:", cat_combo)
        form_layout.addRow("Description:", desc_input)
        form_layout.addRow("Price:", price_input)
        form_layout.addRow("Stock:", stock_input)
        form_layout.addRow("Status:", status_combo)
        
        self.edit_image_path = None
        img_btn = QPushButton("Browse...")
        current_img = os.path.basename(product.image_path) if getattr(product, 'image_path', None) else "No image selected"
        img_lbl = QLabel(current_img)
        def select_edit_image():
            file_name, _ = QFileDialog.getOpenFileName(dialog, "Select Product Image", "", "Images (*.png *.jpg *.jpeg)")
            if file_name:
                self.edit_image_path = file_name
                img_lbl.setText(os.path.basename(file_name))
        img_btn.clicked.connect(select_edit_image)
        img_layout = QHBoxLayout()
        img_layout.addWidget(img_lbl)
        img_layout.addWidget(img_btn)
        form_layout.addRow("Image:", img_layout)
        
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
            sku = sku_input.text().strip()
            
            if not name or not sku:
                QMessageBox.warning(dialog, "Error", "Name and SKU are required.")
                return
                
            product.name = name
            product.sku = sku
            product.category_id = cat_combo.currentData()
            product.description = desc_input.text().strip()
            product.price = price_input.value()
            product.stock_quantity = stock_input.value()
            product.is_active = (status_combo.currentText() == "Active")
            
            if self.edit_image_path:
                os.makedirs("assets/products", exist_ok=True)
                ext = os.path.splitext(self.edit_image_path)[1]
                target_filename = f"{sku}{ext}"
                target_path = os.path.join("assets/products", target_filename)
                try:
                    shutil.copy2(self.edit_image_path, target_path)
                    product.image_path = target_path.replace("\\", "/")
                except Exception as e:
                    print(f"Image copy failed: {e}")
            
            try:
                self.repo.update(product)
                self.load_data()
                dialog.accept()
            except Exception as e:
                QMessageBox.critical(dialog, "Error", f"Failed to update product: {e}")
                
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        dialog.exec()
