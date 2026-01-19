from abc import ABC, abstractmethod
from typing import List, Optional
from ..domain.entities import Customer, Book, Cart

class ICustomerRepository(ABC):
    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Customer]: pass
    @abstractmethod
    def create(self, name: str, email: str, password: str) -> Customer: pass

class IBookRepository(ABC):
    @abstractmethod
    def list_all(self, query: str = None) -> List[Book]: pass
    @abstractmethod
    def get_by_id(self, book_id: int) -> Optional[Book]: pass
    @abstractmethod
    def add(self, title: str, author: str, price: float, stock: int) -> Book: pass
    @abstractmethod
    def update(self, book_id: int, title: str, author: str, price: float, stock: int) -> Optional[Book]: pass
    @abstractmethod
    def delete(self, book_id: int) -> bool: pass

class ICartRepository(ABC):
    @abstractmethod
    def get_active_cart(self, customer_id: int) -> Cart: pass
    @abstractmethod
    def add_item(self, cart_id: int, book_id: int, quantity: int): pass
    @abstractmethod
    def update_item_quantity(self, item_id: int, quantity: int): pass
    @abstractmethod
    def remove_item(self, item_id: int): pass