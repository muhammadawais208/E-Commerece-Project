from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QComboBox, QMessageBox, QDialog
)
from PySide6.QtCore import Qt
from app.repositories.order_repository import OrderRepository
from app.repositories.payment_repository import PaymentRepository

class OrdersPage(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = OrderRepository()
        self.payment_repo = PaymentRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        title = QLabel("Order Management")
        title.setObjectName("title")
        header_layout.addWidget(title)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "PENDING", "CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED"])
        self.status_filter.currentTextChanged.connect(self.load_data)
        header_layout.addWidget(self.status_filter)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["ID", "Customer ID", "Date", "Status", "Total", "Action", "Update"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

    def load_data(self):
        status = self.status_filter.currentText()
        if status == "All":
            status = None
            
        orders = self.repo.get_all(status=status)
        
        self.table.setRowCount(0)
        if not orders:
            self.table.setRowCount(1)
            item = QTableWidgetItem("No orders found.")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(0, 0, item)
            self.table.setSpan(0, 0, 1, 7)
            return

        self.table.setRowCount(len(orders))
        for row, o in enumerate(orders):
            self.table.setItem(row, 0, QTableWidgetItem(str(o.id)))
            self.table.setItem(row, 1, QTableWidgetItem(str(o.user_id)))
            date_str = o.order_date.strftime("%Y-%m-%d %H:%M") if o.order_date else "N/A"
            self.table.setItem(row, 2, QTableWidgetItem(date_str))
            
            # Status badge styling (simple text for now)
            self.table.setItem(row, 3, QTableWidgetItem(o.status))
            self.table.setItem(row, 4, QTableWidgetItem(f"${o.total_amount:,.2f}"))
            
            view_btn = QPushButton("View")
            view_btn.clicked.connect(lambda checked, order=o: self.view_details(order))
            self.table.setCellWidget(row, 5, view_btn)
            
            status_combo = QComboBox()
            status_combo.addItems(["PENDING", "CONFIRMED", "PROCESSING", "SHIPPED", "DELIVERED", "CANCELLED"])
            status_combo.setCurrentText(o.status)
            status_combo.currentTextChanged.connect(lambda text, order_id=o.id: self.update_status(order_id, text))
            self.table.setCellWidget(row, 6, status_combo)

    def update_status(self, order_id, new_status):
        try:
            self.repo.update_status(order_id, new_status)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update status: {e}")
            self.load_data()

    def view_details(self, order):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Order #{order.id} Details")
        dialog.resize(500, 400)
        layout = QVBoxLayout(dialog)
        
        layout.addWidget(QLabel(f"<b>Status:</b> {order.status}"))
        layout.addWidget(QLabel(f"<b>Shipping Address:</b> {order.shipping_address}"))
        
        payment = self.payment_repo.get_by_order_id(order.id)
        if payment:
            layout.addWidget(QLabel(f"<b>Payment Method:</b> {payment.payment_method}"))
            layout.addWidget(QLabel(f"<b>Payment Status:</b> {payment.payment_status}"))
        
        items_table = QTableWidget()
        items_table.setColumnCount(4)
        items_table.setHorizontalHeaderLabels(["Product ID", "Qty", "Unit Price", "Subtotal"])
        items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        items = self.repo.get_order_items(order.id)
        
        items_table.setRowCount(len(items))
        for row, item in enumerate(items):
            items_table.setItem(row, 0, QTableWidgetItem(str(item.product_id)))
            items_table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
            items_table.setItem(row, 2, QTableWidgetItem(f"${item.unit_price:,.2f}"))
            items_table.setItem(row, 3, QTableWidgetItem(f"${item.subtotal:,.2f}"))
            
        layout.addWidget(items_table)
        dialog.exec()
