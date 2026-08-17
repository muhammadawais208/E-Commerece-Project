from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class User:
    id: Optional[int]
    full_name: str
    email: str
    password_hash: str
    phone: Optional[str]
    address: Optional[str]
    role: str
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

@dataclass
class Category:
    id: Optional[int]
    name: str
    description: Optional[str]
    created_at: Optional[datetime] = None

@dataclass
class Product:
    id: Optional[int]
    category_id: int
    name: str
    description: Optional[str]
    price: float
    stock_quantity: int
    sku: str
    is_active: bool
    image_path: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

@dataclass
class Order:
    id: Optional[int]
    user_id: int
    order_date: Optional[datetime]
    status: str
    total_amount: float
    shipping_address: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

@dataclass
class OrderItem:
    id: Optional[int]
    order_id: int
    product_id: int
    quantity: int
    unit_price: float
    subtotal: float

@dataclass
class Payment:
    id: Optional[int]
    order_id: int
    payment_method: str
    amount: float
    payment_status: str
    transaction_reference: Optional[str]
    paid_at: Optional[datetime]

@dataclass
class Review:
    id: Optional[int]
    user_id: int
    product_id: int
    rating: int
    comment: Optional[str]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
