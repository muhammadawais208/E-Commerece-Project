import sys
import traceback
from PySide6.QtWidgets import QApplication
from app.services.auth_service import AuthService
from app.ui.main_window import MainWindow

sys.stdout.reconfigure(encoding='utf-8')

app = QApplication(sys.argv)

def run_test():
    try:
        # We need to bypass the QMessageBox.exec() call because it blocks headless!
        import app.ui.checkout_page
        import app.ui.customer_shop
        original_msgbox = app.ui.checkout_page.QMessageBox
        class MockMessageBox:
            Information = 1
            Warning = 2
            Critical = 3
            Ok = 1024
            def __init__(self, *args, **kwargs):
                pass
            def setWindowTitle(self, *args): pass
            def setIcon(self, *args): pass
            def setText(self, *args): pass
            def setInformativeText(self, *args): pass
            def setStandardButtons(self, *args): pass
            def exec(self): return 1
            @staticmethod
            def information(*args): return 1
            @staticmethod
            def critical(*args): return 1
            @staticmethod
            def warning(*args): return 1
            
        app.ui.checkout_page.QMessageBox = MockMessageBox
        app.ui.customer_shop.QMessageBox = MockMessageBox
        
        auth = AuthService()
        print("Logging in customer...")
        if not auth.login('customer@example.com', 'Customer@12345'):
            print("Login failed")
            return
            
        mw = MainWindow(auth)
        mw.show() # Virtual show
        
        # 1. Home
        print("Navigating to Home...")
        mw.switch_page(0, mw.nav_buttons[0])
        print("Current page:", type(mw.pages.currentWidget()).__name__)
        
        # 2. Products -> Search 'phone'
        print("Searching 'phone'...")
        mw.global_search.setText("phone")
        print("Current page after search:", type(mw.pages.currentWidget()).__name__)
        
        # 3. Add to Cart (simulating adding a product)
        print("Adding product to cart...")
        shop = mw.shop_page
        products = shop.repo.get_all(search="phone")
        if not products:
            print("No phones found. Adding any product.")
            products = shop.repo.get_all()
        
        target = products[0]
        initial_stock = target.stock_quantity
        
        shop.add_to_cart_qty(target, 2)
        print("Cart Badge:", mw.cart_btn.text())
        assert "2" in mw.cart_btn.text(), "Badge didn't update to 2"
        
        # 4. Open Cart
        print("Opening cart...")
        mw.toggle_cart()
        cart_page = mw.cart_page
        
        # 5. Increase to 3
        print("Increasing quantity to 3...")
        cart_page.change_quantity(target.id, 3)
        print("Cart Badge after increase:", mw.cart_btn.text())
        assert "3" in mw.cart_btn.text(), "Badge didn't update to 3"
        
        # 6. Decrease to 2
        print("Decreasing quantity to 2...")
        cart_page.change_quantity(target.id, 2)
        print("Cart Badge after decrease:", mw.cart_btn.text())
        assert "2" in mw.cart_btn.text(), "Badge didn't update to 2"
        
        # 7. Remove product
        print("Removing product...")
        cart_page.remove_item(target.id)
        assert len(cart_page.cart) == 0, "Cart is not empty"
        print("Cart Badge after remove:", mw.cart_btn.text())
        
        # 8. Add another product
        print("Adding another product...")
        shop.add_to_cart_qty(target, 1)
        
        # 9. Checkout
        print("Proceeding to checkout...")
        cart_page.go_to_checkout()
        checkout = mw.checkout_page
        checkout.address_input.setText("123 Test St")
        
        # 10. Place Order
        print("Placing order...")
        
        checkout.place_order()
        print("Order placed.")
        
        # Restore Mock
        app.ui.checkout_page.QMessageBox = original_msgbox
        app.ui.customer_shop.QMessageBox = original_msgbox
        
        # 11. Verify stock decreased
        new_stock = shop.repo.get_by_id(target.id).stock_quantity
        print(f"Initial stock: {initial_stock}, New stock: {new_stock}")
        assert new_stock == initial_stock - 1, "Stock did not decrease properly"
        
        # 12. Open My Orders
        print("Opening My Orders...")
        mw.switch_page(2, mw.nav_buttons[2])
        mw.pages.currentWidget().load_data()
        
        print("Logging out...")
        mw.logout()
        
        print("ALL TESTS PASSED SUCCESSFULLY!")
        
    except Exception as e:
        traceback.print_exc()

run_test()
