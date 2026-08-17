# E-Commerce Management System

A professional desktop E-Commerce Management System built with Python, PySide6, and MySQL. This system was developed as a comprehensive university Database Management System project, demonstrating advanced SQL concepts, Python GUI development, and layered application architecture.

## Features

- **Role-Based Access Control**: Separate interfaces for Administrators and Customers.
- **Admin Dashboard**: Real-time KPIs, sales reports, and analytics.
- **Product & Category Management**: Full CRUD operations for catalog items with stock tracking.
- **Customer Shopping Interface**: Browse products, filter by category, and add to cart.
- **Order Processing**: Secure checkout transactions with database rollbacks on failure.
- **Review System**: Customers can rate and review purchased products.
- **Performance Optimized**: Uses database indexing and optimized SQL queries (`EXPLAIN` analyzed).

## Technology Stack

- **Language**: Python 3.12+
- **GUI Framework**: PySide6
- **Database**: MySQL 8.x
- **Database Driver**: PyMySQL
- **Environment Management**: python-dotenv
- **Security**: argon2-cffi (Password Hashing)
- **Sample Data Generation**: Faker

## Installation & Setup (XAMPP)

1. **Install XAMPP**: Ensure you have XAMPP installed. Start the **MySQL** module from the XAMPP Control Panel.
2. **Clone the Repository**: Navigate to the project folder.
3. **Set up Virtual Environment (Optional but recommended)**:
   ```bash
   python -m venv venv
   source venv/Scripts/activate
   ```
4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
5. **Configure Environment Variables**:
   Copy `.env.example` to `.env` and adjust the credentials if necessary:
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=ecommerce_management
   ```

## Database Creation & Seeding

You can initialize the database either via phpMyAdmin or Python.

### Option 1: Using Python (Recommended)
1. Run the database schema to create tables:
   ```bash
   python -c "import pymysql; conn=pymysql.connect(host='localhost', port=3306, user='root', password=''); cursor=conn.cursor(); sql=open('database/schema.sql').read(); [cursor.execute(stmt) for stmt in sql.split(';') if stmt.strip()]; sql=open('database/indexes.sql').read(); [cursor.execute(stmt) for stmt in sql.split(';') if stmt.strip()]; conn.commit(); conn.close()"
   ```
2. Run the seed script to generate sample data:
   ```bash
   python database/seed_database.py
   ```

### Option 2: Using phpMyAdmin
1. Open phpMyAdmin (`http://localhost/phpmyadmin/`).
2. Import `database/schema.sql`.
3. Import `database/indexes.sql`.
4. Run `python database/seed_database.py`.

## Running the Application

Start the desktop application:
```bash
python main.py
```

### Demo Accounts

- **Administrator**: `admin@example.com` / `Admin@12345`
- **Customer**: `customer@example.com` / `Customer@12345`

## Project Architecture

The application uses a layered architecture:
- `database/`: SQL scripts and PyMySQL connection manager.
- `app/models/`: Python Dataclasses representing database entities.
- `app/repositories/`: Data Access Objects (DAOs) executing parameterized SQL queries.
- `app/services/`: Business logic, transaction management, and hashing.
- `app/ui/`: PySide6 GUI components, structured into separate files for maintainability.

## Advanced SQL Implementation

- **Transactions**: Located in `app/services/order_service.py` to ensure atomic checkout operations (Stock validation + Order insertion + Payment insertion).
- **Aggregations & JOINs**: Located in `app/services/report_service.py` (e.g., Top 5 Best Selling Products).
- **Indexes**: Defined in `database/indexes.sql` to speed up common queries (like email lookups and date range scans).
- **Optimization**: Check `database/optimization.sql` for EXPLAIN analysis of before/after indexing performance.

## Security

- Passwords are never stored in plaintext (using Argon2).
- SQL Injection is prevented by using parameterized queries (PyMySQL `%s` placeholders).
- Error messages in the GUI are generic and user-friendly; stack traces are not exposed to users.
