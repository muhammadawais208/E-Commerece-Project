from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QSpinBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QFont
import os

class ProductCard(QFrame):
    add_to_cart_clicked = Signal(object) # emits product
    view_details_clicked = Signal(object) # emits product

    def __init__(self, product, category_name="Category", avg_rating=0.0, review_count=0):
        super().__init__()
        self.product = product
        self.category_name = category_name
        self.avg_rating = avg_rating
        self.review_count = review_count
        self.setup_ui()

    def setup_ui(self):
        self.setObjectName("productCard")
        self.setStyleSheet("""
            #productCard {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #D9E0E6;
            }
            #productCard:hover {
                border: 1px solid #35617D;
                background-color: #F8FAFC;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            }
        """)
        # Card width: 260px, height: dynamically fits content but around 400px
        self.setFixedWidth(260)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)

        # Image
        self.img_label = QLabel()
        self.img_label.setFixedSize(228, 180)
        self.img_label.setAlignment(Qt.AlignCenter)
        self.img_label.setStyleSheet("background-color: #F5F7F9; border-radius: 4px;")
        
        # Load image if exists, else professional placeholder
        img_path = self.product.image_path if self.product.image_path else "assets/placeholder.png"
        if not os.path.exists(img_path):
            img_path = "assets/placeholder.png"
            
        if os.path.exists(img_path):
            pixmap = QPixmap(img_path).scaled(
                228, 180, 
                Qt.KeepAspectRatio, 
                Qt.SmoothTransformation
            )
            self.img_label.setPixmap(pixmap)
        else:
            self.img_label.setText("No Image")
            
        layout.addWidget(self.img_label)

        # Category
        cat_label = QLabel(self.category_name.upper())
        cat_label.setStyleSheet("color: #667085; font-size: 8pt; font-weight: bold; letter-spacing: 1px;")
        layout.addWidget(cat_label)

        # Name
        name_label = QLabel(self.product.name)
        name_label.setStyleSheet("font-weight: bold; font-size: 11pt; color: #1F2933;")
        name_label.setWordWrap(True)
        name_label.setFixedHeight(40) # Ensure consistent height for 2 lines
        name_label.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        layout.addWidget(name_label)
        
        # Rating Row
        rating_layout = QHBoxLayout()
        stars_int = int(round(self.avg_rating))
        stars_text = "★" * stars_int + "☆" * (5 - stars_int)
        rating_lbl = QLabel(f"{stars_text} {self.avg_rating:.1f} ({self.review_count})")
        rating_lbl.setStyleSheet("color: #F59E0B; font-size: 9pt;")
        rating_layout.addWidget(rating_lbl)
        rating_layout.addStretch()
        layout.addLayout(rating_layout)
        
        # Price & Stock Row
        ps_layout = QHBoxLayout()
        price_label = QLabel(f"${self.product.price:,.2f}")
        price_label.setStyleSheet("font-weight: bold; font-size: 14pt; color: #29465B;")
        
        stock_text = f"Stock: {self.product.stock_quantity}"
        stock_color = "#C0392B" if self.product.stock_quantity == 0 else ("#B7791F" if self.product.stock_quantity < 10 else "#667085")
        stock_label = QLabel(stock_text)
        stock_label.setStyleSheet(f"color: {stock_color}; font-size: 8pt; font-weight: bold;")
        stock_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        ps_layout.addWidget(price_label)
        ps_layout.addWidget(stock_label)
        layout.addLayout(ps_layout)

        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        view_btn = QPushButton("View")
        view_btn.setObjectName("secondary")
        view_btn.clicked.connect(lambda: self.view_details_clicked.emit(self.product))
        
        add_btn = QPushButton("+ Add to Cart")
        add_btn.setObjectName("primary")
        if self.product.stock_quantity == 0:
            add_btn.setEnabled(False)
            add_btn.setText("Out of Stock")
            add_btn.setStyleSheet("background-color: #CBD5E1; color: white;")
        add_btn.clicked.connect(lambda: self.add_to_cart_clicked.emit(self.product))
        
        btn_layout.addWidget(view_btn)
        btn_layout.addWidget(add_btn)
        layout.addLayout(btn_layout)


class CartItemWidget(QFrame):
    remove_clicked = Signal(int) # emits product_id
    quantity_changed = Signal(int, int) # emits product_id, new_quantity
    
    def __init__(self, product, quantity):
        super().__init__()
        self.product = product
        self.quantity = quantity
        self.setup_ui()
        
    def setup_ui(self):
        self.setStyleSheet("""
            CartItemWidget {
                background-color: white;
                border-bottom: 1px solid #D9E0E6;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 10, 5, 10)
        
        # Image Thumbnail
        img_lbl = QLabel()
        img_lbl.setFixedSize(50, 50)
        img_lbl.setStyleSheet("background-color: #F8FAFC; border-radius: 4px; border: 1px solid #E2E8F0;")
        img_lbl.setAlignment(Qt.AlignCenter)
        img_path = self.product.image_path if self.product.image_path else "assets/placeholder.png"
        if os.path.exists(img_path):
            pixmap = QPixmap(img_path).scaled(50, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            img_lbl.setPixmap(pixmap)
        layout.addWidget(img_lbl)
        
        # Details
        info_layout = QVBoxLayout()
        name_lbl = QLabel(self.product.name)
        name_lbl.setStyleSheet("font-weight: bold; font-size: 10pt;")
        name_lbl.setWordWrap(True)
        price_lbl = QLabel(f"${self.product.price:,.2f}")
        price_lbl.setStyleSheet("color: #667085; font-size: 9pt;")
        info_layout.addWidget(name_lbl)
        info_layout.addWidget(price_lbl)
        layout.addLayout(info_layout)
        
        # Quantity
        qty_layout = QHBoxLayout()
        qty_layout.setSpacing(5)
        
        self.dec_btn = QPushButton("-")
        self.dec_btn.setFixedSize(35, 35)
        self.dec_btn.setStyleSheet("font-size: 14pt; font-weight: bold; background-color: #F8FAFC; border: 1px solid #D9E0E6;")
        self.dec_btn.clicked.connect(self.decrement)
        
        self.qty_lbl = QLabel(str(self.quantity))
        self.qty_lbl.setStyleSheet("font-size: 12pt; font-weight: bold;")
        self.qty_lbl.setAlignment(Qt.AlignCenter)
        self.qty_lbl.setFixedWidth(30)
        
        self.inc_btn = QPushButton("+")
        self.inc_btn.setFixedSize(35, 35)
        self.inc_btn.setStyleSheet("font-size: 14pt; font-weight: bold; background-color: #F8FAFC; border: 1px solid #D9E0E6;")
        self.inc_btn.clicked.connect(self.increment)
        
        qty_layout.addWidget(self.dec_btn)
        qty_layout.addWidget(self.qty_lbl)
        qty_layout.addWidget(self.inc_btn)
        layout.addLayout(qty_layout)
        
        # Subtotal
        self.sub_lbl = QLabel(f"${(self.product.price * self.quantity):,.2f}")
        self.sub_lbl.setStyleSheet("font-weight: bold; color: #29465B; font-size: 10pt;")
        self.sub_lbl.setFixedWidth(70)
        self.sub_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        layout.addWidget(self.sub_lbl)
        
        # Remove
        rm_btn = QPushButton("Remove")
        rm_btn.setObjectName("danger")
        rm_btn.setFixedHeight(35)
        rm_btn.setStyleSheet("font-size: 10pt; padding: 0 10px;")
        rm_btn.clicked.connect(lambda: self.remove_clicked.emit(self.product.id))
        layout.addWidget(rm_btn)

    def increment(self):
        if self.quantity < self.product.stock_quantity:
            self.quantity += 1
            self.qty_lbl.setText(str(self.quantity))
            self.quantity_changed.emit(self.product.id, self.quantity)
            
    def decrement(self):
        if self.quantity > 1:
            self.quantity -= 1
            self.qty_lbl.setText(str(self.quantity))
            self.quantity_changed.emit(self.product.id, self.quantity)

class CategoryCard(QFrame):
    category_clicked = Signal(int) # emits category_id
    
    def __init__(self, category):
        super().__init__()
        self.category = category
        self.setup_ui()
        
    def setup_ui(self):
        self.setObjectName("catCard")
        self.setStyleSheet("""
            #catCard {
                background-color: white;
                border-radius: 8px;
                border: 1px solid #D9E0E6;
            }
            #catCard:hover {
                border: 1px solid #3498db;
                background-color: #F0F4F8;
            }
        """)
        self.setFixedSize(200, 150)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        lbl = QLabel(self.category.name)
        lbl.setStyleSheet("font-weight: bold; font-size: 14pt; color: #29465B;")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setWordWrap(True)
        layout.addWidget(lbl)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.category_clicked.emit(self.category.id)
        super().mousePressEvent(event)
