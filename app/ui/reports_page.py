from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QComboBox
)
from PySide6.QtCore import Qt
import datetime
from app.services.report_service import ReportService

class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.report_service = ReportService()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        title = QLabel("Reports & Analytics")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Tabs for different reports
        self.tabs = QTabWidget()
        
        # Tab 1: Top Products
        self.top_products_tab = QWidget()
        tp_layout = QVBoxLayout(self.top_products_tab)
        tp_layout.addWidget(QLabel("Intermediate SQL Query 1: Top 5 Best-Selling Products"))
        self.tp_table = QTableWidget()
        self.tp_table.setColumnCount(2)
        self.tp_table.setHorizontalHeaderLabels(["Product Name", "Total Quantity Sold"])
        self.tp_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        tp_layout.addWidget(self.tp_table)
        self.tabs.addTab(self.top_products_tab, "Top Products")
        
        # Tab 2: Monthly Sales
        self.monthly_sales_tab = QWidget()
        ms_layout = QVBoxLayout(self.monthly_sales_tab)
        
        ms_header = QHBoxLayout()
        ms_header.addWidget(QLabel("Intermediate SQL Query 4: Monthly Sales for Year:"))
        self.year_combo = QComboBox()
        current_year = datetime.datetime.now().year
        self.year_combo.addItems([str(y) for y in range(current_year-5, current_year+1)])
        self.year_combo.setCurrentText(str(current_year))
        self.year_combo.currentTextChanged.connect(self.load_monthly_sales)
        ms_header.addWidget(self.year_combo)
        ms_header.addStretch()
        ms_layout.addLayout(ms_header)
        
        self.ms_table = QTableWidget()
        self.ms_table.setColumnCount(2)
        self.ms_table.setHorizontalHeaderLabels(["Month", "Revenue"])
        self.ms_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        ms_layout.addWidget(self.ms_table)
        self.tabs.addTab(self.monthly_sales_tab, "Monthly Sales")
        
        # Tab 3: Top Customers
        self.top_customers_tab = QWidget()
        tc_layout = QVBoxLayout(self.top_customers_tab)
        tc_layout.addWidget(QLabel("Intermediate SQL Query 3: Customers with most orders"))
        self.tc_table = QTableWidget()
        self.tc_table.setColumnCount(4)
        self.tc_table.setHorizontalHeaderLabels(["Customer Name", "Email", "Total Orders", "Total Spent"])
        self.tc_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        tc_layout.addWidget(self.tc_table)
        self.tabs.addTab(self.top_customers_tab, "Top Customers")
        
        # Tab 4: Highly Rated Products
        self.rated_products_tab = QWidget()
        rp_layout = QVBoxLayout(self.rated_products_tab)
        rp_layout.addWidget(QLabel("Intermediate SQL Query 5: Products with Average Rating >= 4.0"))
        self.rp_table = QTableWidget()
        self.rp_table.setColumnCount(3)
        self.rp_table.setHorizontalHeaderLabels(["Product Name", "Average Rating", "Review Count"])
        self.rp_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        rp_layout.addWidget(self.rp_table)
        self.tabs.addTab(self.rated_products_tab, "Highly Rated Products")
        
        layout.addWidget(self.tabs)

    def load_data(self):
        self.load_top_products()
        self.load_monthly_sales()
        self.load_top_customers()
        self.load_highly_rated_products()
        
    def load_top_products(self):
        data = self.report_service.get_top_5_products()
        self.tp_table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.tp_table.setItem(row, 0, QTableWidgetItem(item['name']))
            self.tp_table.setItem(row, 1, QTableWidgetItem(str(item['total_sold'])))
            
    def load_monthly_sales(self):
        year = int(self.year_combo.currentText())
        data = self.report_service.get_monthly_sales(year)
        self.ms_table.setRowCount(len(data))
        months = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        for row, item in enumerate(data):
            month_idx = item['month']
            month_name = months[month_idx] if 1 <= month_idx <= 12 else str(month_idx)
            self.ms_table.setItem(row, 0, QTableWidgetItem(month_name))
            self.ms_table.setItem(row, 1, QTableWidgetItem(f"${item['revenue']:,.2f}"))
            
    def load_top_customers(self):
        data = self.report_service.get_top_customers()
        self.tc_table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.tc_table.setItem(row, 0, QTableWidgetItem(item['full_name']))
            self.tc_table.setItem(row, 1, QTableWidgetItem(item['email']))
            self.tc_table.setItem(row, 2, QTableWidgetItem(str(item['order_count'])))
            self.tc_table.setItem(row, 3, QTableWidgetItem(f"${item['total_spent']:,.2f}"))
            
    def load_highly_rated_products(self):
        data = self.report_service.get_highly_rated_products()
        self.rp_table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.rp_table.setItem(row, 0, QTableWidgetItem(item['name']))
            self.rp_table.setItem(row, 1, QTableWidgetItem(f"{item['avg_rating']:.1f} / 5.0"))
            self.rp_table.setItem(row, 2, QTableWidgetItem(str(item['review_count'])))
