from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QComboBox, QMessageBox, QDialog, 
    QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
import os

from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.review_repository import ReviewRepository
from app.ui.components import ProductCard
from app.ui.flow_layout import FlowLayout

class CustomerShopPage(QWidget):
    def __init__(self, user, global_cart, main_window):
        super().__init__()
        self.user = user
        self.cart = global_cart
        self.main_window = main_window # to update badge
        
        self.repo = ProductRepository()
        self.cat_repo = CategoryRepository()
        self.review_repo = ReviewRepository()
        
        # Build category map
        cats = self.cat_repo.get_all()
        self.category_map = {c.id: c.name for c in cats}
        
        self.search_term = ""
        self.initial_category = None
        
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 30, 30, 30)
        main_layout.setSpacing(20)
        
        # Toolbar (Filters & Sorting)
        toolbar = QHBoxLayout()
        title = QLabel("Browse Products")
        title.setObjectName("title")
        toolbar.addWidget(title)
        
        toolbar.addStretch()
        
        # Filters
        self.cat_filter = QComboBox()
        self.cat_filter.addItem("All Categories", None)
        for cat_id, cat_name in self.category_map.items():
            self.cat_filter.addItem(cat_name, cat_id)
        self.cat_filter.setFixedWidth(200)
        self.cat_filter.setFixedHeight(40)
        self.cat_filter.currentIndexChanged.connect(self.load_data)
        toolbar.addWidget(self.cat_filter)
        
        self.sort_filter = QComboBox()
        self.sort_filter.addItems(["Featured", "Price: Low to High", "Price: High to Low", "Name: A-Z"])
        self.sort_filter.setFixedWidth(200)
        self.sort_filter.setFixedHeight(40)
        self.sort_filter.currentIndexChanged.connect(self.load_data)
        toolbar.addWidget(self.sort_filter)
        
        main_layout.addLayout(toolbar)
        
        # Product Grid Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.grid_container = QWidget()
        self.grid_container.setStyleSheet("background-color: transparent;")
        
        # Apply True FlowLayout
        self.flow_layout = FlowLayout(self.grid_container, margin=0, spacing=25)
        
        self.scroll_area.setWidget(self.grid_container)
        main_layout.addWidget(self.scroll_area)

    def on_page_shown(self):
        # Refresh if necessary
        pass

    def set_category_filter(self, category_id):
        # Programmatically set the category filter
        index = self.cat_filter.findData(category_id)
        if index >= 0:
            self.cat_filter.setCurrentIndex(index)

    def delayed_search(self, text):
        self.search_term = text.strip()
        self.load_data()

    def clear_grid(self):
        while self.flow_layout.count():
            item = self.flow_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def load_data(self):
        cat_id = self.cat_filter.currentData()
        sort_mode = self.sort_filter.currentText()
        
        products = self.repo.get_all(search=self.search_term if self.search_term else None, category_id=cat_id, in_stock_only=False)
        products = [p for p in products if p.is_active]
        
        if sort_mode == "Price: Low to High":
            products.sort(key=lambda p: p.price)
        elif sort_mode == "Price: High to Low":
            products.sort(key=lambda p: p.price, reverse=True)
        elif sort_mode == "Name: A-Z":
            products.sort(key=lambda p: p.name.lower())
        
        self.clear_grid()
        
        if not products:
            lbl = QLabel("No products found matching your criteria.")
            lbl.setStyleSheet("color: #667085; font-size: 12pt; margin: 50px;")
            self.flow_layout.addWidget(lbl)
            return

        for p in products:
            cat_name = self.category_map.get(p.category_id, "Unknown")
            avg_rating, review_count = self.repo.get_product_stats(p.id)
            
            card = ProductCard(p, cat_name, avg_rating, review_count)
            card.add_to_cart_clicked.connect(self.add_to_cart)
            card.view_details_clicked.connect(self.view_product_details)
            self.flow_layout.addWidget(card)

    def view_product_details(self, product):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Product Details - {product.name}")
        dialog.resize(700, 500)
        layout = QHBoxLayout(dialog)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(30)
        
        # Left: Image
        img_lbl = QLabel()
        img_lbl.setFixedSize(300, 300)
        img_lbl.setAlignment(Qt.AlignCenter)
        img_lbl.setStyleSheet("background-color: #F8FAFC; border-radius: 8px; border: 1px solid #E2E8F0;")
        img_path = product.image_path if product.image_path else "assets/placeholder.png"
        if not os.path.exists(img_path): img_path = "assets/placeholder.png"
        
        pixmap = QPixmap(img_path).scaled(280, 280, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        img_lbl.setPixmap(pixmap)
        layout.addWidget(img_lbl)
        
        # Right: Info
        info_layout = QVBoxLayout()
        
        title = QLabel(product.name)
        title.setStyleSheet("font-size: 18pt; font-weight: bold; color: #1F2933;")
        title.setWordWrap(True)
        info_layout.addWidget(title)
        
        cat_name = self.category_map.get(product.category_id, "Unknown")
        info_layout.addWidget(QLabel(f"<span style='color:#667085; font-size:10pt;'>Category: {cat_name} | SKU: {product.sku}</span>"))
        
        avg_rating, review_count = self.repo.get_product_stats(product.id)
        stars_int = int(round(avg_rating))
        stars_text = "★" * stars_int + "☆" * (5 - stars_int)
        rating_lbl = QLabel(f"{stars_text} {avg_rating:.1f} ({review_count} reviews)")
        rating_lbl.setStyleSheet("color: #F59E0B; font-size: 12pt;")
        info_layout.addWidget(rating_lbl)
        
        info_layout.addSpacing(10)
        price_lbl = QLabel(f"${product.price:,.2f}")
        price_lbl.setStyleSheet("font-size: 22pt; font-weight: bold; color: #29465B;")
        info_layout.addWidget(price_lbl)
        
        stock_text = f"In Stock: {product.stock_quantity}" if product.stock_quantity > 0 else "Out of Stock"
        stock_color = "#2E7D32" if product.stock_quantity > 0 else "#C0392B"
        info_layout.addWidget(QLabel(f"<b style='color:{stock_color}'>{stock_text}</b>"))
        
        info_layout.addSpacing(15)
        
        desc = QLabel(product.description if product.description else "No description provided.")
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #475569; font-size: 10pt; line-height: 1.5;")
        info_layout.addWidget(desc)
        
        info_layout.addStretch()
        
        # Action Bar
        action_layout = QHBoxLayout()
        
        qty_layout = QHBoxLayout()
        qty_layout.setSpacing(5)
        
        dec_btn = QPushButton("-")
        dec_btn.setFixedSize(35, 35)
        dec_btn.setStyleSheet("font-size: 14pt; font-weight: bold; background-color: #F8FAFC; border: 1px solid #D9E0E6;")
        
        qty_lbl = QLabel("1")
        qty_lbl.setStyleSheet("font-size: 12pt; font-weight: bold;")
        qty_lbl.setAlignment(Qt.AlignCenter)
        qty_lbl.setFixedWidth(30)
        
        inc_btn = QPushButton("+")
        inc_btn.setFixedSize(35, 35)
        inc_btn.setStyleSheet("font-size: 14pt; font-weight: bold; background-color: #F8FAFC; border: 1px solid #D9E0E6;")
        
        qty_layout.addWidget(dec_btn)
        qty_layout.addWidget(qty_lbl)
        qty_layout.addWidget(inc_btn)
        
        def inc():
            current = int(qty_lbl.text())
            if current < product.stock_quantity:
                qty_lbl.setText(str(current + 1))
        def dec():
            current = int(qty_lbl.text())
            if current > 1:
                qty_lbl.setText(str(current - 1))
                
        inc_btn.clicked.connect(inc)
        dec_btn.clicked.connect(dec)
        
        add_btn = QPushButton("Add to Cart")
        add_btn.setObjectName("primary")
        add_btn.setFixedHeight(40)
        
        if product.stock_quantity == 0:
            add_btn.setEnabled(False)
            inc_btn.setEnabled(False)
            dec_btn.setEnabled(False)
            
        add_btn.clicked.connect(lambda: self.add_to_cart_qty(product, int(qty_lbl.text())))
        add_btn.clicked.connect(dialog.accept)
        
        action_layout.addWidget(QLabel("Quantity:"))
        action_layout.addLayout(qty_layout)
        action_layout.addSpacing(20)
        action_layout.addWidget(add_btn)
        
        info_layout.addLayout(action_layout)
        layout.addLayout(info_layout)
        
        dialog.exec()

    def add_to_cart(self, product):
        self.add_to_cart_qty(product, 1)

    def add_to_cart_qty(self, product, qty):
        if product.id in self.cart:
            new_qty = self.cart[product.id]['quantity'] + qty
            if new_qty > product.stock_quantity:
                QMessageBox.warning(self, "Stock Limit", f"Cannot add more. Only {product.stock_quantity} available.")
                return
            self.cart[product.id]['quantity'] = new_qty
        else:
            if qty > product.stock_quantity:
                QMessageBox.warning(self, "Stock Limit", f"Only {product.stock_quantity} available.")
                return
            self.cart[product.id] = {'product': product, 'quantity': qty}
            
        total_qty = sum(item['quantity'] for item in self.cart.values())
        self.main_window.update_cart_badge(total_qty)
        
        # Show mini confirmation toast (non-blocking) or small dialog
        msg = QMessageBox(self)
        msg.setWindowTitle("Added to Cart")
        msg.setIcon(QMessageBox.Information)
        msg.setText(f"✓ {product.name} added to cart.")
        msg.setStandardButtons(QMessageBox.Ok)
        msg.exec()
