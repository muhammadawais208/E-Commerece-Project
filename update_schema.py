import sys
import os

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.connection import get_connection

def update_schema():
    conn = get_connection()
    if not conn:
        print("Failed to connect to database.")
        return
        
    try:
        with conn.cursor() as cursor:
            # Check if column exists
            cursor.execute("SHOW COLUMNS FROM products LIKE 'image_path'")
            result = cursor.fetchone()
            
            if not result:
                print("Adding image_path column to products table...")
                cursor.execute("ALTER TABLE products ADD COLUMN image_path VARCHAR(500) NULL;")
                conn.commit()
                print("Column added successfully.")
            else:
                print("Column image_path already exists.")
    except Exception as e:
        print(f"Error updating schema: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    update_schema()
