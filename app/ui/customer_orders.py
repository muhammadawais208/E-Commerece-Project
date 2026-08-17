from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QPushButton,
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView, QDialog
)
from PySide6.QtCore import Qt
from app.repositories.order_repository import OrderRepository
from app.repositories.payment_repository import PaymentRepository

class OrderCard(QFrame):
    def __init__(self, order, repo, payment_repo, parent=None):
        super().__init__(parent)
        self.order = order
        self.repo = repo
        self.payment_repo = payment_repo
        self.setup_ui()
        
    def setup_ui(self):
        self.setStyleSheet("""
            OrderCard {
                background-color: white;
                border: 1px solid #D9E0E6;
                border-radius: 8px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        order_lbl = QLabel(f"Order #{self.order.id}")
        order_lbl.setStyleSheet("font-size: 14pt; font-weight: bold; color: #29465B;")
        header.addWidget(order_lbl)
        
        header.addStretch()
        
        date_str = self.order.order_date.strftime("%d %b %Y") if self.order.order_date else "N/A"
        date_lbl = QLabel(date_str)
        date_lbl.setStyleSheet("color: #667085;")
        header.addWidget(date_lbl)
        
        layout.addLayout(header)
        
        # Status row
        status_layout = QHBoxLayout()
        items = self.repo.get_order_items(self.order.id)
        items_lbl = QLabel(f"{len(items)} Items")
        
        status_lbl = QLabel(self.order.status)
        
        # Color code status
        colors = {
            "PENDING": "#F59E0B",
            "PROCESSING": "#3498db",
            "SHIPPED": "#9b59b6",
            "DELIVERED": "#2E7D5B",
            "CANCELLED": "#C0392B"
        }
        color = colors.get(self.order.status.upper(), "#667085")
        status_lbl.setStyleSheet(f"font-weight: bold; color: {color};")
        
        total_lbl = QLabel(f"Total: ${self.order.total_amount:,.2f}")
        total_lbl.setStyleSheet("font-weight: bold; font-size: 12pt;")
        
        status_layout.addWidget(items_lbl)
        status_layout.addStretch()
        status_layout.addWidget(status_lbl)
        status_layout.addSpacing(20)
        status_layout.addWidget(total_lbl)
        layout.addLayout(status_layout)
        
        layout.addSpacing(10)
        
        # Actions
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        view_btn = QPushButton("View Details")
        view_btn.setObjectName("secondary")
        view_btn.clicked.connect(self.view_details)
        btn_layout.addWidget(view_btn)
        
        layout.addLayout(btn_layout)
        
    def view_details(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Order #{self.order.id} Details")
        dialog.resize(600, 500)
        layout = QVBoxLayout(dialog)
        
        layout.addWidget(QLabel(f"<h2>ORDER #{self.order.id}</h2>"))
        layout.addWidget(QLabel(f"<b>Order Date:</b> {self.order.order_date}"))
        layout.addWidget(QLabel(f"<b>Status:</b> {self.order.status}"))
        layout.addWidget(QLabel(f"<b>Shipping Address:</b> {self.order.shipping_address}"))
        
        payment = self.payment_repo.get_by_order_id(self.order.id)
        if payment:
            layout.addWidget(QLabel(f"<b>Payment Method:</b> {payment.payment_method}"))
            layout.addWidget(QLabel(f"<b>Payment Status:</b> {payment.payment_status}"))
            
        layout.addSpacing(10)
        layout.addWidget(QLabel("<b>ITEMS:</b>"))
        
        items_table = QTableWidget()
        items_table.setColumnCount(4)
        items_table.setHorizontalHeaderLabels(["Product ID", "Qty", "Unit Price", "Subtotal"])
        items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        items = self.repo.get_order_items(self.order.id)
        
        items_table.setRowCount(len(items))
        for row, item in enumerate(items):
            items_table.setItem(row, 0, QTableWidgetItem(str(item.product_id)))
            items_table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
            items_table.setItem(row, 2, QTableWidgetItem(f"${item.unit_price:,.2f}"))
            items_table.setItem(row, 3, QTableWidgetItem(f"${item.subtotal:,.2f}"))
            
        layout.addWidget(items_table)
        
        total_lbl = QLabel(f"<b>Grand Total:</b> ${self.order.total_amount:,.2f}")
        total_lbl.setStyleSheet("font-size: 14pt; color: #29465B;")
        total_lbl.setAlignment(Qt.AlignRight)
        layout.addWidget(total_lbl)
        
        dialog.exec()

class CustomerOrdersPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.repo = OrderRepository()
        self.payment_repo = PaymentRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        
        title = QLabel("My Orders")
        title.setObjectName("title")
        layout.addWidget(title)
        
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.container = QWidget()
        self.container.setStyleSheet("background: transparent;")
        self.orders_layout = QVBoxLayout(self.container)
        self.orders_layout.setAlignment(Qt.AlignTop)
        self.orders_layout.setSpacing(15)
        
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)
        
    def load_data(self):
        # Clear existing
        while self.orders_layout.count():
            item = self.orders_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        orders = self.repo.get_by_user_id(self.user.id)
        
        if not orders:
            lbl = QLabel("You have no orders yet.")
            lbl.setStyleSheet("color: #667085; font-size: 12pt;")
            self.orders_layout.addWidget(lbl)
            return
            
        for o in orders:
            card = OrderCard(o, self.repo, self.payment_repo)
            self.orders_layout.addWidget(card)
