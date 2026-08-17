from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QStackedWidget, QPushButton, QLabel, QFrame, QLineEdit,
    QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from app.services.auth_service import AuthService
from app.services.order_service import OrderService

class MainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, auth_service: AuthService):
        super().__init__()
        self.auth_service = auth_service
        self.user = self.auth_service.get_current_user()
        self.order_service = OrderService()
        
        self.setWindowTitle(f"E-Commerce Management System")
        self.resize(1366, 768)
        
        self.setup_ui()

    def setup_ui(self):
        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # --- TOP HEADER ---
        self.header = QFrame()
        self.header.setObjectName("topHeader")
        self.header.setStyleSheet("""
            #topHeader {
                background-color: white;
                border-bottom: 1px solid #D9E0E6;
            }
        """)
        self.header.setFixedHeight(70)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        # Logo/Title
        logo_lbl = QLabel("🛍️ E-Commerce Store")
        logo_lbl.setStyleSheet("font-size: 16pt; font-weight: bold; color: #29465B;")
        header_layout.addWidget(logo_lbl)
        
        header_layout.addStretch()
        
        # Global Search
        self.global_search = QLineEdit()
        self.global_search.setPlaceholderText("Search products...")
        self.global_search.setFixedWidth(350)
        self.global_search.setStyleSheet("""
            QLineEdit {
                padding: 8px 15px;
                border-radius: 18px;
                border: 1px solid #D9E0E6;
                background-color: #F8FAFC;
            }
            QLineEdit:focus {
                border: 1px solid #3498db;
                background-color: white;
            }
        """)
        header_layout.addWidget(self.global_search)
        
        header_layout.addStretch()
        
        # User & Cart Info
        user_lbl = QLabel(f"👤 {self.user.full_name}")
        user_lbl.setStyleSheet("font-weight: bold; color: #667085; margin-right: 15px;")
        header_layout.addWidget(user_lbl)
        
        if self.user.role != 'ADMIN':
            self.cart_btn = QPushButton("🛒 Cart (0)")
            self.cart_btn.setObjectName("primary")
            self.cart_btn.setFixedWidth(120)
            self.cart_btn.clicked.connect(self.toggle_cart)
            header_layout.addWidget(self.cart_btn)
            
        main_layout.addWidget(self.header)

        # --- BODY (Sidebar + Content) ---
        body_widget = QWidget()
        body_layout = QHBoxLayout(body_widget)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setStyleSheet("""
            #sidebar {
                background-color: #29465B;
            }
            QPushButton {
                text-align: left;
                padding: 12px 20px;
                background-color: transparent;
                border-radius: 0px;
                color: #D9E0E6;
                font-weight: normal;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: #35617D;
                color: white;
            }
            QPushButton:checked {
                background-color: #1F2933;
                color: white;
                font-weight: bold;
                border-left: 5px solid #F5F7F9;
            }
            QLabel.section_title {
                color: #CBD5E1;
                padding: 20px 20px 5px 20px;
                font-size: 8pt;
                font-weight: bold;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
        """)
        self.sidebar.setFixedWidth(220)
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.setContentsMargins(0, 10, 0, 0)
        self.sidebar_layout.setSpacing(0)

        # Stacked Widget for pages
        self.pages = QStackedWidget()
        self.pages.setStyleSheet("background-color: #F5F7F9;")

        # Build Navigation
        self.nav_buttons = []
        if self.user.role == 'ADMIN':
            self.build_admin_nav()
        else:
            self.build_customer_nav()

        # Logout Button (Bottom)
        self.sidebar_layout.addStretch()
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setStyleSheet("""
            QPushButton {
                color: #F8B4B4;
                font-weight: bold;
                background-color: #C0392B;
            }
            QPushButton:hover {
                background-color: #e74c3c;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        self.sidebar_layout.addWidget(logout_btn)

        # Add to body layout
        body_layout.addWidget(self.sidebar)
        body_layout.addWidget(self.pages)
        
        main_layout.addWidget(body_widget)

    def add_nav_section(self, title):
        lbl = QLabel(title)
        lbl.setProperty("class", "section_title")
        self.sidebar_layout.addWidget(lbl)

    def add_nav_button(self, text, page_widget):
        btn = QPushButton(text)
        btn.setCheckable(True)
        
        # Keep a reference to the page widget in the button for easy access
        btn.page_widget = page_widget
        
        # Add page to stack
        idx = self.pages.addWidget(page_widget)
        
        # Connect click to switch page
        btn.clicked.connect(lambda checked, i=idx, b=btn: self.switch_page(i, b))
        
        self.sidebar_layout.addWidget(btn)
        self.nav_buttons.append(btn)
        
        # Select first page by default
        if len(self.nav_buttons) == 1:
            btn.setChecked(True)
            self.pages.setCurrentIndex(idx)

    def switch_page(self, index, button):
        for btn in self.nav_buttons:
            btn.setChecked(False)
        if button:
            button.setChecked(True)
        self.pages.setCurrentIndex(index)
        
        # Trigger reload/refresh if page has a method for it
        page = self.pages.currentWidget()
        if hasattr(page, 'on_page_shown'):
            page.on_page_shown()

    def toggle_cart(self):
        if hasattr(self, 'cart_page_idx'):
            self.switch_page(self.cart_page_idx, None)
            self.cart_page.refresh_ui()

    def update_cart_badge(self, count):
        if hasattr(self, 'cart_btn'):
            self.cart_btn.setText(f"🛒 Cart ({count})")

    def build_admin_nav(self):
        from app.ui.dashboard import DashboardPage
        from app.ui.products_page import ProductsPage
        from app.ui.categories_page import CategoriesPage
        from app.ui.users_page import UsersPage
        from app.ui.orders_page import OrdersPage
        from app.ui.reports_page import ReportsPage
        from app.ui.admin_reviews_page import AdminReviewsPage

        self.add_nav_section("Main")
        self.add_nav_button("📊 Dashboard", DashboardPage())
        
        self.add_nav_section("Catalog")
        self.add_nav_button("📦 Products", ProductsPage())
        self.add_nav_button("📁 Categories", CategoriesPage())
        
        self.add_nav_section("Sales")
        self.add_nav_button("🛍️ Orders", OrdersPage())
        
        self.add_nav_section("Customers")
        self.add_nav_button("👥 Users", UsersPage())
        self.add_nav_button("⭐ Reviews", AdminReviewsPage())
        
        self.add_nav_section("Analytics")
        self.add_nav_button("📈 Reports", ReportsPage())

    def build_customer_nav(self):
        from app.ui.customer_home import CustomerHomePage
        from app.ui.customer_shop import CustomerShopPage
        from app.ui.customer_orders import CustomerOrdersPage
        from app.ui.customer_profile import CustomerProfilePage
        from app.ui.customer_reviews import CustomerReviewsPage
        from app.ui.customer_cart import CustomerCartPage
        from app.ui.checkout_page import CheckoutPage
        
        # We need a shared global cart dictionary
        self.global_cart = {} # { product_id: {'product': Product, 'quantity': int} }
        
        self.shop_page = CustomerShopPage(self.user, self.global_cart, self)
        self.home_page = CustomerHomePage(self.user, self)
        
        self.add_nav_section("Shop")
        self.add_nav_button("🏠 Home", self.home_page)
        self.add_nav_button("🛍️ Products", self.shop_page)
        
        self.add_nav_section("Account")
        self.add_nav_button("📦 My Orders", CustomerOrdersPage(self.user))
        self.add_nav_button("⭐ My Reviews", CustomerReviewsPage(self.user))
        self.add_nav_button("👤 My Profile", CustomerProfilePage(self.user))
        
        # Setup hidden Cart Page
        self.cart_page = CustomerCartPage(self.user, self.global_cart, self)
        self.cart_page_idx = self.pages.addWidget(self.cart_page)
        
        # Setup hidden Checkout Page
        self.checkout_page = CheckoutPage(self.user, self.global_cart, self)
        self.checkout_page_idx = self.pages.addWidget(self.checkout_page)
        
        # Forward search signals to shop page
        def on_search(text):
            if self.pages.currentWidget() != self.shop_page:
                self.go_to_shop()
            self.shop_page.delayed_search(text)
            
        self.global_search.textChanged.connect(on_search)
        
    def go_to_shop(self):
        # Programmatically go back to shop
        self.switch_page(1, self.nav_buttons[1])

    def logout(self):
        self.auth_service.logout()
        self.logout_requested.emit()
