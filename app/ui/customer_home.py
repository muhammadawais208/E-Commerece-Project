from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QFrame, QSizePolicy
)
from PySide6.QtCore import Qt

from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.payment_repository import PaymentRepository
from app.ui.components import ProductCard, CategoryCard
from app.ui.customer_orders import OrderCard

class CustomerHomePage(QWidget):
    def __init__(self, user, main_window):
        super().__init__()
        self.user = user
        self.main_window = main_window
        
        self.prod_repo = ProductRepository()
        self.cat_repo = CategoryRepository()
        self.order_repo = OrderRepository()
        self.payment_repo = PaymentRepository()
        
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        c_layout = QVBoxLayout(container)
        c_layout.setContentsMargins(40, 40, 40, 40)
        c_layout.setSpacing(40)
        c_layout.setAlignment(Qt.AlignTop)
        
        # --- HERO SECTION ---
        hero_layout = QVBoxLayout()
        hero_layout.setSpacing(10)
        
        welcome = QLabel(f"Welcome back, {self.user.full_name}")
        welcome.setStyleSheet("font-size: 24pt; font-weight: bold; color: #1F2933;")
        hero_layout.addWidget(welcome)
        
        subtitle = QLabel("Find products you'll love.")
        subtitle.setStyleSheet("font-size: 14pt; color: #667085;")
        hero_layout.addWidget(subtitle)
        
        browse_btn = QPushButton("Browse Products")
        browse_btn.setObjectName("primary")
        browse_btn.setFixedSize(200, 45)
        browse_btn.clicked.connect(self.main_window.go_to_shop)
        hero_layout.addWidget(browse_btn)
        
        c_layout.addLayout(hero_layout)
        
        # --- SHOP BY CATEGORY ---
        cat_section = QVBoxLayout()
        cat_title = QLabel("Shop by Category")
        cat_title.setStyleSheet("font-size: 16pt; font-weight: bold; color: #29465B;")
        cat_section.addWidget(cat_title)
        
        cat_scroll = QScrollArea()
        cat_scroll.setWidgetResizable(True)
        cat_scroll.setFixedHeight(180)
        cat_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        cat_container = QWidget()
        cat_container.setStyleSheet("background: transparent;")
        cat_layout = QHBoxLayout(cat_container)
        cat_layout.setContentsMargins(0, 0, 0, 0)
        cat_layout.setSpacing(20)
        cat_layout.setAlignment(Qt.AlignLeft)
        
        cats = self.cat_repo.get_all()
        for c in cats:
            card = CategoryCard(c)
            # When clicked, go to shop and set filter
            card.category_clicked.connect(lambda cid=c.id: self.go_to_category(cid))
            cat_layout.addWidget(card)
            
        cat_scroll.setWidget(cat_container)
        cat_section.addWidget(cat_scroll)
        c_layout.addLayout(cat_section)
        
        # --- FEATURED PRODUCTS ---
        feat_section = QVBoxLayout()
        feat_title = QLabel("Featured Products")
        feat_title.setStyleSheet("font-size: 16pt; font-weight: bold; color: #29465B;")
        feat_section.addWidget(feat_title)
        
        feat_scroll = QScrollArea()
        feat_scroll.setWidgetResizable(True)
        feat_scroll.setFixedHeight(450)
        feat_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        feat_container = QWidget()
        feat_container.setStyleSheet("background: transparent;")
        feat_layout = QHBoxLayout(feat_container)
        feat_layout.setContentsMargins(0, 0, 0, 0)
        feat_layout.setSpacing(20)
        feat_layout.setAlignment(Qt.AlignLeft)
        
        # Just grab the first 4 active products as "featured" for demo
        products = self.prod_repo.get_all()
        active_products = [p for p in products if p.is_active][:4]
        
        for p in active_products:
            # find category name
            cat_name = "Unknown"
            for c in cats:
                if c.id == p.category_id:
                    cat_name = c.name
                    break
            avg_rating, review_count = self.prod_repo.get_product_stats(p.id)
            
            card = ProductCard(p, cat_name, avg_rating, review_count)
            card.add_to_cart_clicked.connect(self.main_window.shop_page.add_to_cart)
            card.view_details_clicked.connect(self.main_window.shop_page.view_product_details)
            feat_layout.addWidget(card)
            
        feat_scroll.setWidget(feat_container)
        feat_section.addWidget(feat_scroll)
        c_layout.addLayout(feat_section)
        
        # --- RECENT ORDERS ---
        order_section = QVBoxLayout()
        order_title = QLabel("Recent Orders")
        order_title.setStyleSheet("font-size: 16pt; font-weight: bold; color: #29465B;")
        order_section.addWidget(order_title)
        
        orders = self.order_repo.get_by_user_id(self.user.id)[:2] # Top 2 recent
        if not orders:
            no_orders = QLabel("You have no recent orders.")
            no_orders.setStyleSheet("color: #667085; font-size: 11pt;")
            order_section.addWidget(no_orders)
        else:
            for o in orders:
                o_card = OrderCard(o, self.order_repo, self.payment_repo, self)
                order_section.addWidget(o_card)
                
        c_layout.addLayout(order_section)
        
        c_layout.addStretch()
        
        scroll.setWidget(container)
        layout.addWidget(scroll)

    def go_to_category(self, cat_id):
        self.main_window.shop_page.set_category_filter(cat_id)
        self.main_window.go_to_shop()

    def on_page_shown(self):
        pass
