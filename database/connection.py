import os
import pymysql
import pymysql.cursors
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_connection():
    """
    Returns a PyMySQL database connection.
    Uses environment variables for configuration.
    """
    try:
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            database=os.getenv('DB_NAME', 'ecommerce_management'),
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False  # We'll manage transactions manually
        )
        return connection
    except pymysql.MySQLError as e:
        print(f"Error connecting to MySQL Database: {e}")
        return None

def test_connection():
    """Test if the database connection is working."""
    conn = get_connection()
    if conn:
        print("Successfully connected to the database.")
        conn.close()
        return True
    return False

if __name__ == '__main__':
    test_connection()
