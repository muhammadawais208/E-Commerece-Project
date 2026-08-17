import unittest
from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository

class TestAuthentication(unittest.TestCase):
    def setUp(self):
        self.auth_service = AuthService()

    def test_valid_login(self):
        # Using the demo admin account seeded in the DB
        result = self.auth_service.login('admin@example.com', 'Admin@12345')
        self.assertTrue(result)
        self.assertIsNotNone(self.auth_service.get_current_user())
        self.assertEqual(self.auth_service.get_current_user().email, 'admin@example.com')

    def test_invalid_password(self):
        result = self.auth_service.login('admin@example.com', 'wrongpassword')
        self.assertFalse(result)

    def test_invalid_email(self):
        result = self.auth_service.login('doesnotexist@example.com', 'password123')
        self.assertFalse(result)

if __name__ == '__main__':
    unittest.main()
