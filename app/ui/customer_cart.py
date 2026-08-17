from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt
from decimal import Decimal
from app.ui.components import CartItemWidget

class CustomerCartPage(QWidget):
    def __init__(self, user, global_cart, main_window):
        super().__init__()
        self.user = user
        self.cart = global_cart
        self.main_window = main_window
        self.setup_ui()

    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(40)
        
        # --- LEFT: CART ITEMS ---
        left_panel = QVBoxLayout()
        
        header_layout = QHBoxLayout()
        title = QLabel("Shopping Cart")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        self.items_count_lbl = QLabel("0 Items")
        self.items_count_lbl.setStyleSheet("font-size: 14pt; color: #667085;")
        header_layout.addWidget(self.items_count_lbl)
        
        left_panel.addLayout(header_layout)
        left_panel.addSpacing(20)
        
        # Header Row
        col_header = QHBoxLayout()
        col_header.setContentsMargins(5, 0, 5, 10)
        lbl_prod = QLabel("Product")
        lbl_price = QLabel("Price")
        lbl_qty = QLabel("Qty")
        lbl_total = QLabel("Total")
        for lbl in (lbl_prod, lbl_price, lbl_qty, lbl_total):
            lbl.setStyleSheet("font-weight: bold; color: #667085; text-transform: uppercase; font-size: 9pt;")
        
        col_header.addWidget(lbl_prod, stretch=1)
        col_header.addWidget(lbl_price)
        col_header.addSpacing(40)
        col_header.addWidget(lbl_qty)
        col_header.addSpacing(40)
        col_header.addWidget(lbl_total)
        col_header.addSpacing(100) # Space for remove button
        left_panel.addLayout(col_header)
        
        # Scroll Area for items
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.items_container = QWidget()
        self.items_container.setStyleSheet("background: transparent;")
        self.items_layout = QVBoxLayout(self.items_container)
        self.items_layout.setAlignment(Qt.AlignTop)
        self.items_layout.setSpacing(0)
        
        self.scroll.setWidget(self.items_container)
        left_panel.addWidget(self.scroll)
        
        # --- RIGHT: CART SUMMARY ---
        right_panel = QFrame()
        right_panel.setObjectName("summaryPanel")
        right_panel.setStyleSheet("""
            #summaryPanel {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #D9E0E6;
            }
        """)
        right_panel.setFixedWidth(350)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(30, 30, 30, 30)
        
        right_layout.addWidget(QLabel("<h2>Order Summary</h2>"))
        right_layout.addSpacing(20)
        
        self.subtotal_lbl = QLabel("Subtotal: $0.00")
        self.subtotal_lbl.setStyleSheet("font-size: 12pt; color: #667085;")
        self.subtotal_lbl.setAlignment(Qt.AlignRight)
        
        self.shipping_lbl = QLabel("Shipping: $10.00")
        self.shipping_lbl.setStyleSheet("font-size: 12pt; color: #667085;")
        self.shipping_lbl.setAlignment(Qt.AlignRight)
        
        self.total_lbl = QLabel("Total: $0.00")
        self.total_lbl.setStyleSheet("font-size: 18pt; font-weight: bold; color: #29465B;")
        self.total_lbl.setAlignment(Qt.AlignRight)
        
        right_layout.addWidget(self.subtotal_lbl)
        right_layout.addWidget(self.shipping_lbl)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #E2E8F0;")
        right_layout.addSpacing(10)
        right_layout.addWidget(line)
        right_layout.addSpacing(10)
        
        right_layout.addWidget(self.total_lbl)
        
        right_layout.addStretch()
        
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(15)
        
        self.checkout_btn = QPushButton("Proceed to Checkout")
        self.checkout_btn.setObjectName("primary")
        self.checkout_btn.setFixedHeight(50)
        self.checkout_btn.clicked.connect(self.go_to_checkout)
        
        self.shop_btn = QPushButton("Continue Shopping")
        self.shop_btn.setObjectName("secondary")
        self.shop_btn.setFixedHeight(50)
        self.shop_btn.clicked.connect(self.main_window.go_to_shop)
        
        btn_layout.addWidget(self.checkout_btn)
        btn_layout.addWidget(self.shop_btn)
        
        right_layout.addLayout(btn_layout)
        
        layout.addLayout(left_panel, stretch=1)
        layout.addWidget(right_panel)

    def on_page_shown(self):
        self.refresh_ui()

    def remove_item(self, product_id):
        if product_id in self.cart:
            del self.cart[product_id]
        self.refresh_ui()
        self.main_window.update_cart_badge(self.get_total_quantity())

    def change_quantity(self, product_id, new_quantity):
        if product_id in self.cart:
            self.cart[product_id]['quantity'] = new_quantity
            self.refresh_ui()
            self.main_window.update_cart_badge(self.get_total_quantity())
            
    def get_total_quantity(self):
        return sum(item['quantity'] for item in self.cart.values())

    def refresh_ui(self):
        # Clear items
        while self.items_layout.count():
            item = self.items_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        if not self.cart:
            self.checkout_btn.setEnabled(False)
            self.items_count_lbl.setText("0 Items")
            self.subtotal_lbl.setText("Subtotal: $0.00")
            self.shipping_lbl.setText("Shipping: $0.00")
            self.total_lbl.setText("Total: $0.00")
            
            empty_widget = QWidget()
            empty_layout = QVBoxLayout(empty_widget)
            empty_icon = QLabel("🛒")
            empty_icon.setStyleSheet("font-size: 48pt; color: #CBD5E1;")
            empty_icon.setAlignment(Qt.AlignCenter)
            empty_text = QLabel("Your cart is empty.\nBrowse products and add something you like.")
            empty_text.setStyleSheet("color: #667085; font-size: 12pt;")
            empty_text.setAlignment(Qt.AlignCenter)
            empty_layout.addWidget(empty_icon)
            empty_layout.addWidget(empty_text)
            self.items_layout.addWidget(empty_widget)
            return

        self.checkout_btn.setEnabled(True)
        
        total_items = len(self.cart)
        self.items_count_lbl.setText(f"{total_items} Items")
        
        subtotal = Decimal('0.00')
        
        for pid, item in self.cart.items():
            p = item['product']
            qty = Decimal(str(item['quantity']))
            subtotal += (p.price * qty)
            
            w = CartItemWidget(p, int(qty))
            # Remove white background on CartItemWidget for a cleaner list
            w.setStyleSheet("CartItemWidget { border-bottom: 1px solid #E2E8F0; background: transparent; }")
            w.remove_clicked.connect(self.remove_item)
            w.quantity_changed.connect(self.change_quantity)
            self.items_layout.addWidget(w)
            
        shipping = Decimal('10.00')
        total = subtotal + shipping
        
        self.subtotal_lbl.setText(f"Subtotal: ${subtotal:,.2f}")
        self.shipping_lbl.setText(f"Shipping: ${shipping:,.2f}")
        self.total_lbl.setText(f"Total: ${total:,.2f}")
        
    def go_to_checkout(self):
        if hasattr(self.main_window, 'checkout_page_idx'):
            self.main_window.switch_page(self.main_window.checkout_page_idx, None)
            self.main_window.checkout_page.refresh_from_global_cart()
