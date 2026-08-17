import unittest
from database.connection import get_connection, test_connection

class TestDatabase(unittest.TestCase):
    def test_connection_successful(self):
        self.assertTrue(test_connection())

    def test_get_connection_returns_conn(self):
        conn = get_connection()
        self.assertIsNotNone(conn)
        if conn:
            conn.close()

if __name__ == '__main__':
    unittest.main()
