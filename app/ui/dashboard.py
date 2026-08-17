from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QFrame
from PySide6.QtCore import Qt
from app.repositories.user_repository import UserRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.order_repository import OrderRepository

class KPICard(QFrame):
    def __init__(self, title, value, color, icon):
        super().__init__()
        self.setObjectName("kpiCard")
        self.setStyleSheet(f"""
            #kpiCard {{
                background-color: white;
                border-radius: 12px;
                border-left: 6px solid {color};
                border-right: 1px solid #D9E0E6;
                border-top: 1px solid #D9E0E6;
                border-bottom: 1px solid #D9E0E6;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        info_layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #667085; font-size: 11pt; font-weight: bold; text-transform: uppercase;")
        
        value_label = QLabel(str(value))
        value_label.setStyleSheet("color: #1F2933; font-size: 28pt; font-weight: 900;")
        
        info_layout.addWidget(title_label)
        info_layout.addWidget(value_label)
        
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 40pt; color: {color};")
        
        layout.addLayout(info_layout)
        layout.addStretch()
        layout.addWidget(icon_lbl)
        
        self.setFixedHeight(130)

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.user_repo = UserRepository()
        self.product_repo = ProductRepository()
        self.order_repo = OrderRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(30)

        # Header
        header = QLabel("Dashboard Overview")
        header.setObjectName("title")
        layout.addWidget(header)

        # KPI Grid
        self.kpi_layout = QGridLayout()
        self.kpi_layout.setSpacing(20)
        layout.addLayout(self.kpi_layout)

        # Adding a section for recent activity or info to make it look professional
        layout.addSpacing(20)
        layout.addWidget(QLabel("<h2>Recent Platform Activity</h2>"))
        
        info = QLabel("The system is running smoothly. Use the sidebar to navigate to specific management sections.")
        info.setStyleSheet("color: #667085; font-size: 12pt;")
        layout.addWidget(info)
        
        layout.addStretch()

    def load_data(self):
        users_count = self.user_repo.count_users()
        products_count = self.product_repo.count_products()
        orders_count = self.order_repo.count_orders()
        total_sales = self.order_repo.get_total_sales()

        for i in reversed(range(self.kpi_layout.count())): 
            self.kpi_layout.itemAt(i).widget().setParent(None)

        self.kpi_layout.addWidget(KPICard("Total Users", users_count, "#3498db", "👥"), 0, 0)
        self.kpi_layout.addWidget(KPICard("Total Products", products_count, "#2ecc71", "📦"), 0, 1)
        self.kpi_layout.addWidget(KPICard("Total Orders", orders_count, "#f39c12", "🛍️"), 1, 0)
        self.kpi_layout.addWidget(KPICard("Total Sales", f"${total_sales:,.2f}", "#9b59b6", "💰"), 1, 1)
