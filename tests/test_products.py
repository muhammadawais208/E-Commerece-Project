import unittest
from app.repositories.product_repository import ProductRepository
from app.models import Product

class TestProducts(unittest.TestCase):
    def setUp(self):
        self.repo = ProductRepository()

    def test_get_all_products(self):
        products = self.repo.get_all()
        self.assertIsInstance(products, list)
        self.assertTrue(len(products) > 0) # Assumes DB is seeded

    def test_get_out_of_stock(self):
        # We can't guarantee out of stock exists from random seed, but we can verify method runs
        products = self.repo.get_out_of_stock()
        self.assertIsInstance(products, list)
        for p in products:
            self.assertEqual(p.stock_quantity, 0)

if __name__ == '__main__':
    unittest.main()
