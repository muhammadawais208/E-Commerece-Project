import unittest
from app.services.order_service import OrderService
from app.repositories.order_repository import OrderRepository

class TestOrders(unittest.TestCase):
    def setUp(self):
        self.service = OrderService()
        self.repo = OrderRepository()

    def test_checkout_transaction_insufficient_stock(self):
        # Try to checkout with an absurd quantity
        # user_id 2 is usually the customer
        cart = [{'product_id': 1, 'quantity': 9999999, 'unit_price': 10.0}]
        with self.assertRaises(ValueError):
            self.service.checkout(2, cart, "Test Addr", "Cash on Delivery")

if __name__ == '__main__':
    unittest.main()
