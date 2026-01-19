from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime

@dataclass
class Customer:
    id: int
    name: str
    email: str
    password: str  # Lưu ý: Sẽ lưu hash

@dataclass
class Book:
    id: int
    title: str
    author: str
    price: float
    stock: int

@dataclass
class CartItem:
    id: int
    book: Book
    quantity: int

    @property
    def total_price(self) -> float:
        return self.book.price * self.quantity

@dataclass
class Cart:
    id: int
    customer_id: int
    created_at: datetime
    items: List[CartItem]

    @property
    def grand_total(self) -> float:
        return sum(item.total_price for item in self.items)