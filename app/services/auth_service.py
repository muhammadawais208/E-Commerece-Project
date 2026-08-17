from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from app.repositories.user_repository import UserRepository
from app.models import User

class AuthService:
    def __init__(self):
        self.user_repo = UserRepository()
        self.ph = PasswordHasher()
        self.current_user = None

    def login(self, email: str, password: str) -> bool:
        """
        Attempts to log the user in.
        Returns True if successful, False otherwise.
        """
        user = self.user_repo.get_by_email(email)
        if not user:
            return False
        
        if not user.is_active:
            return False

        try:
            self.ph.verify(user.password_hash, password)
            self.current_user = user
            return True
        except VerifyMismatchError:
            return False

    def logout(self):
        self.current_user = None

    def get_current_user(self) -> User:
        return self.current_user
