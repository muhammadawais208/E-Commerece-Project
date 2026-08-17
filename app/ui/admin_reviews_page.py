from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QMessageBox
)
from PySide6.QtCore import Qt
from app.repositories.review_repository import ReviewRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository

class AdminReviewsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.repo = ReviewRepository()
        self.product_repo = ProductRepository()
        self.user_repo = UserRepository()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        header_layout = QHBoxLayout()
        title = QLabel("Review Moderation")
        title.setObjectName("title")
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Customer", "Product", "Rating", "Comment", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.table)

    def load_data(self):
        reviews = self.repo.get_all()
        
        self.table.setRowCount(0)
        if not reviews:
            self.table.setRowCount(1)
            item = QTableWidgetItem("No reviews found.")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(0, 0, item)
            self.table.setSpan(0, 0, 1, 6)
            return

        self.table.setRowCount(len(reviews))
        for row, r in enumerate(reviews):
            self.table.setItem(row, 0, QTableWidgetItem(str(r.id)))
            
            # Fetch user and product details for better UX, fallback to ID if not found
            user_str = str(r.user_id)
            try:
                user = self.user_repo.get_by_id(r.user_id)
                if user:
                    user_str = user.full_name
            except: pass
            
            prod_str = str(r.product_id)
            try:
                prod = self.product_repo.get_by_id(r.product_id)
                if prod:
                    prod_str = prod.name
            except: pass
            
            self.table.setItem(row, 1, QTableWidgetItem(user_str))
            self.table.setItem(row, 2, QTableWidgetItem(prod_str))
            self.table.setItem(row, 3, QTableWidgetItem(f"{r.rating} / 5"))
            self.table.setItem(row, 4, QTableWidgetItem(r.comment))
            
            del_btn = QPushButton("Delete")
            del_btn.setObjectName("danger")
            del_btn.clicked.connect(lambda checked, rev_id=r.id: self.delete_review(rev_id))
            self.table.setCellWidget(row, 5, del_btn)

    def delete_review(self, rev_id):
        confirm = QMessageBox.question(
            self, "Confirm Delete", 
            "Are you sure you want to delete this review? This action cannot be undone."
        )
        if confirm == QMessageBox.Yes:
            try:
                self.repo.delete(rev_id)
                self.load_data()
                QMessageBox.information(self, "Success", "Review deleted successfully.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete review: {e}")
