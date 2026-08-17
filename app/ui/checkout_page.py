from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QLineEdit, QComboBox, QMessageBox, 
    QFrame, QScrollArea
)
from PySide6.QtCore import Qt
from decimal import Decimal

class CheckoutPage(QWidget):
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
        
        # --- LEFT: DELIVERY & PAYMENT ---
        left_panel = QVBoxLayout()
        
        title = QLabel("Checkout")
        title.setObjectName("title")
        left_panel.addWidget(title)
        
        left_panel.addSpacing(20)
        left_panel.addWidget(QLabel("<h2>Delivery Information</h2>"))
        
        self.name_input = QLineEdit(self.user.full_name)
        self.phone_input = QLineEdit(self.user.phone if self.user.phone else "")
        self.phone_input.setPlaceholderText("Phone Number")
        self.address_input = QLineEdit(self.user.address if self.user.address else "")
        self.address_input.setPlaceholderText("Shipping Address")
        
        for inp in (self.name_input, self.phone_input, self.address_input):
            inp.setFixedHeight(40)
            inp.setStyleSheet("font-size: 11pt;")
            left_panel.addWidget(inp)
            
        left_panel.addSpacing(30)
        
        left_panel.addWidget(QLabel("<h2>Payment Method</h2>"))
        self.payment_combo = QComboBox()
        self.payment_combo.addItems(['Cash on Delivery', 'Bank Transfer', 'Simulated Card'])
        self.payment_combo.setFixedHeight(40)
        self.payment_combo.setStyleSheet("font-size: 11pt;")
        left_panel.addWidget(self.payment_combo)
        
        left_panel.addStretch()
        
        btn_layout = QHBoxLayout()
        back_btn = QPushButton("Back to Cart")
        back_btn.setObjectName("secondary")
        back_btn.setFixedHeight(45)
        back_btn.clicked.connect(self.go_back_to_cart)
        
        self.place_order_btn = QPushButton("Place Order")
        self.place_order_btn.setObjectName("success")
        self.place_order_btn.setFixedHeight(45)
        self.place_order_btn.clicked.connect(self.place_order)
        
        btn_layout.addWidget(back_btn)
        btn_layout.addWidget(self.place_order_btn)
        left_panel.addLayout(btn_layout)
        
        # --- RIGHT: ORDER SUMMARY ---
        right_panel = QFrame()
        right_panel.setObjectName("summaryPanel")
        right_panel.setStyleSheet("""
            #summaryPanel {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #D9E0E6;
            }
        """)
        right_panel.setFixedWidth(450)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(30, 30, 30, 30)
        
        right_layout.addWidget(QLabel("<h2>Order Summary</h2>"))
        
        self.summary_scroll = QScrollArea()
        self.summary_scroll.setWidgetResizable(True)
        self.summary_scroll.setStyleSheet("border: none;")
        self.summary_container = QWidget()
        self.summary_layout = QVBoxLayout(self.summary_container)
        self.summary_layout.setAlignment(Qt.AlignTop)
        self.summary_scroll.setWidget(self.summary_container)
        
        right_layout.addWidget(self.summary_scroll)
        
        right_layout.addSpacing(20)
        
        self.subtotal_lbl = QLabel("Subtotal: $0.00")
        self.subtotal_lbl.setStyleSheet("font-size: 12pt; color: #667085;")
        self.subtotal_lbl.setAlignment(Qt.AlignRight)
        
        self.shipping_lbl = QLabel("Shipping: $5.00")
        self.shipping_lbl.setStyleSheet("font-size: 12pt; color: #667085;")
        self.shipping_lbl.setAlignment(Qt.AlignRight)
        
        self.total_lbl = QLabel("Total: $0.00")
        self.total_lbl.setStyleSheet("font-size: 18pt; font-weight: bold; color: #29465B;")
        self.total_lbl.setAlignment(Qt.AlignRight)
        
        right_layout.addWidget(self.subtotal_lbl)
        right_layout.addWidget(self.shipping_lbl)
        right_layout.addSpacing(10)
        right_layout.addWidget(self.total_lbl)
        
        layout.addLayout(left_panel)
        layout.addWidget(right_panel)

    def refresh_from_global_cart(self):
        # Clear existing summary items
        while self.summary_layout.count():
            item = self.summary_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        if not self.cart:
            self.place_order_btn.setEnabled(False)
            self.subtotal_lbl.setText("Subtotal: $0.00")
            self.total_lbl.setText("Total: $0.00")
            lbl = QLabel("Your cart is empty.")
            lbl.setStyleSheet("color: #667085; font-style: italic;")
            self.summary_layout.addWidget(lbl)
            return
            
        self.place_order_btn.setEnabled(True)
        subtotal = Decimal('0.00')
        
        for pid, item in self.cart.items():
            p = item['product']
            qty = Decimal(str(item['quantity']))
            line_total = Decimal(str(p.price)) * qty
            subtotal += line_total
            
            row = QHBoxLayout()
            name_lbl = QLabel(f"{p.name} (x{int(qty)})")
            name_lbl.setWordWrap(True)
            name_lbl.setStyleSheet("font-size: 11pt;")
            
            price_lbl = QLabel(f"${line_total:,.2f}")
            price_lbl.setStyleSheet("font-weight: bold; font-size: 11pt;")
            price_lbl.setAlignment(Qt.AlignRight)
            
            row.addWidget(name_lbl, stretch=1)
            row.addWidget(price_lbl)
            self.summary_layout.addLayout(row)
            
        shipping = Decimal('5.00')
        total = subtotal + shipping
        
        self.subtotal_lbl.setText(f"Subtotal: ${subtotal:,.2f}")
        self.shipping_lbl.setText(f"Shipping: ${shipping:,.2f}")
        self.total_lbl.setText(f"Total: ${total:,.2f}")

    def place_order(self):
        address = self.address_input.text().strip()
        if not address:
            QMessageBox.warning(self, "Error", "Shipping address is required.")
            return
            
        cart_items = []
        for pid, item in self.cart.items():
            cart_items.append({
                'product_id': pid,
                'quantity': item['quantity'],
                'unit_price': item['product'].price
            })
            
        payment_method = self.payment_combo.currentText()
        
        try:
            success = self.main_window.order_service.checkout(
                self.user.id, cart_items, address, payment_method
            )
            if success:
                # Show Professional Success Dialog
                msg = QMessageBox(self)
                msg.setWindowTitle("Success")
                msg.setIcon(QMessageBox.Information)
                msg.setText("<h2>Order placed successfully!</h2>")
                msg.setInformativeText("Thank you for your purchase. You can view your order in the My Orders section.")
                msg.exec()
                
                # Clear cart and go to shop
                self.cart.clear()
                self.main_window.shop_page.refresh_cart_ui()
                self.main_window.shop_page.load_data() # Refresh stock
                self.main_window.go_to_shop()
        except Exception as e:
            QMessageBox.critical(self, "Checkout Failed", f"Failed to place order. Please try again.\nError: {e}")

    def go_back_to_cart(self):
        if hasattr(self.main_window, 'cart_page_idx'):
            self.main_window.switch_page(self.main_window.cart_page_idx, None)
            self.main_window.cart_page.refresh_ui()
