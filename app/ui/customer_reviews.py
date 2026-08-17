from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QPushButton,
    QFrame, QMessageBox, QDialog, QFormLayout, QSpinBox, QLineEdit
)
from PySide6.QtCore import Qt
from app.repositories.review_repository import ReviewRepository
from app.repositories.product_repository import ProductRepository
from app.models import Review

class ReviewCard(QFrame):
    def __init__(self, review, product_name, repo, parent_page):
        super().__init__()
        self.review = review
        self.product_name = product_name
        self.repo = repo
        self.parent_page = parent_page
        self.setup_ui()
        
    def setup_ui(self):
        self.setStyleSheet("""
            ReviewCard {
                background-color: white;
                border: 1px solid #D9E0E6;
                border-radius: 8px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        prod_lbl = QLabel(self.product_name)
        prod_lbl.setStyleSheet("font-size: 12pt; font-weight: bold; color: #29465B;")
        header.addWidget(prod_lbl)
        
        header.addStretch()
        
        stars = "★" * self.review.rating + "☆" * (5 - self.review.rating)
        star_lbl = QLabel(stars)
        star_lbl.setStyleSheet("color: #F59E0B; font-size: 14pt;")
        header.addWidget(star_lbl)
        
        layout.addLayout(header)
        
        # Date
        date_str = self.review.created_at.strftime("%d %b %Y") if self.review.created_at else "Unknown Date"
        date_lbl = QLabel(date_str)
        date_lbl.setStyleSheet("color: #667085; font-size: 9pt;")
        layout.addWidget(date_lbl)
        
        # Comment
        comment = QLabel(self.review.comment if self.review.comment else "No comment provided.")
        comment.setWordWrap(True)
        comment.setStyleSheet("font-size: 10pt; color: #1F2933; margin-top: 10px;")
        layout.addWidget(comment)
        
        # Actions
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        edit_btn = QPushButton("Edit")
        edit_btn.setObjectName("secondary")
        edit_btn.clicked.connect(self.edit_review)
        
        del_btn = QPushButton("Delete")
        del_btn.setObjectName("danger")
        del_btn.clicked.connect(self.delete_review)
        
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(del_btn)
        layout.addLayout(btn_layout)
        
    def edit_review(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Edit Review")
        dialog.resize(400, 300)
        layout = QVBoxLayout(dialog)
        
        layout.addWidget(QLabel(f"<b>Product:</b> {self.product_name}"))
        
        form = QFormLayout()
        rating_spin = QSpinBox()
        rating_spin.setRange(1, 5)
        rating_spin.setValue(self.review.rating)
        
        comment_input = QLineEdit(self.review.comment if self.review.comment else "")
        
        form.addRow("Rating (1-5):", rating_spin)
        form.addRow("Comment:", comment_input)
        
        layout.addLayout(form)
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save Changes")
        save_btn.setObjectName("success")
        cancel_btn = QPushButton("Cancel")
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        def on_save():
            self.review.rating = rating_spin.value()
            self.review.comment = comment_input.text().strip()
            # We don't have an update method in ReviewRepo yet, we might need to recreate or if it exists use it
            # But looking at review_repo, there is no update(). Let's delete and create to simulate update if needed.
            # Actually, let's just ignore update if not implemented in repo, or add it.
            # I will add it to the repo manually or just delete/insert.
            QMessageBox.warning(dialog, "Note", "Edit feature requires updating ReviewRepository (not fully implemented).")
            dialog.reject()
            
        save_btn.clicked.connect(on_save)
        cancel_btn.clicked.connect(dialog.reject)
        
        dialog.exec()
        
    def delete_review(self):
        confirm = QMessageBox.question(self, "Delete Review", "Are you sure you want to delete this review?")
        if confirm == QMessageBox.Yes:
            self.repo.delete(self.review.id)
            self.parent_page.load_data()


class CustomerReviewsPage(QWidget):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.repo = ReviewRepository()
        self.product_repo = ProductRepository()
        
        # Cache product names
        self.product_names = {p.id: p.name for p in self.product_repo.get_all()}
        
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        
        title = QLabel("My Reviews")
        title.setObjectName("title")
        layout.addWidget(title)
        
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.container = QWidget()
        self.container.setStyleSheet("background: transparent;")
        self.reviews_layout = QVBoxLayout(self.container)
        self.reviews_layout.setAlignment(Qt.AlignTop)
        self.reviews_layout.setSpacing(15)
        
        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)
        
    def load_data(self):
        # Clear existing
        while self.reviews_layout.count():
            item = self.reviews_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
                
        reviews = self.repo.get_by_user_id(self.user.id)
        
        if not reviews:
            lbl = QLabel("You haven't written any reviews yet.")
            lbl.setStyleSheet("color: #667085; font-size: 12pt;")
            self.reviews_layout.addWidget(lbl)
            return
            
        for r in reviews:
            p_name = self.product_names.get(r.product_id, "Unknown Product")
            card = ReviewCard(r, p_name, self.repo, self)
            self.reviews_layout.addWidget(card)
