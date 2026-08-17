from typing import List, Optional, Dict
from app.models import User
from database.connection import get_connection

class UserRepository:
    def get_by_email(self, email: str) -> Optional[User]:
        conn = get_connection()
        if not conn: return None
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE email = %s LIMIT 1", (email,))
                row = cursor.fetchone()
                if row:
                    return User(**row)
        finally:
            conn.close()
        return None
        
    def get_by_id(self, user_id: int) -> Optional[User]:
        conn = get_connection()
        if not conn: return None
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE id = %s LIMIT 1", (user_id,))
                row = cursor.fetchone()
                if row:
                    return User(**row)
        finally:
            conn.close()
        return None

    def get_all(self, search: str = None) -> List[User]:
        conn = get_connection()
        users = []
        if not conn: return users
        try:
            with conn.cursor() as cursor:
                if search:
                    query = "SELECT * FROM users WHERE email LIKE %s OR full_name LIKE %s ORDER BY id DESC"
                    like_search = f"%{search}%"
                    cursor.execute(query, (like_search, like_search))
                else:
                    cursor.execute("SELECT * FROM users ORDER BY id DESC")
                for row in cursor.fetchall():
                    users.append(User(**row))
        finally:
            conn.close()
        return users

    def create(self, user: User) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO users (full_name, email, password_hash, phone, address, role, is_active)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (user.full_name, user.email, user.password_hash, user.phone, user.address, user.role, user.is_active))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def update(self, user: User) -> bool:
        conn = get_connection()
        if not conn: return False
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE users
                    SET full_name = %s, phone = %s, address = %s, is_active = %s, role = %s
                    WHERE id = %s
                """, (user.full_name, user.phone, user.address, user.is_active, user.role, user.id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def count_users(self) -> int:
        conn = get_connection()
        if not conn: return 0
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) as total FROM users")
                row = cursor.fetchone()
                return row['total'] if row else 0
        finally:
            conn.close()
