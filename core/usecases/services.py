from typing import Optional
from ..interfaces.repositories import ICustomerRepository, IBookRepository, ICartRepository
from ..domain.entities import Customer, Book, Cart

# --- 1. Customer Service (Auth) ---
class AuthService:
    def __init__(self, repo: ICustomerRepository):
        self.repo = repo

    def register(self, name, email, password):
        if self.repo.get_by_email(email):
            raise ValueError("Email already exists")
        # Trong thực tế: Hash password ở đây hoặc dưới Repo
        return self.repo.create(name, email, password)

    def login(self, email, password) -> Customer:
        customer = self.repo.get_by_email(email)
        if not customer or customer.password != password: # Nên dùng check_password hash
            raise ValueError("Invalid credentials")
        return customer
    
    def logout(self, customer_id):
        # Thường không cần làm gì ở service cho logout
        pass

# --- 2. Book Service (Catalog + CRUD) ---
class BookService:
    def __init__(self, repo: IBookRepository):
        self.repo = repo
        
    # home 
    def home(self):
        return self.repo.list_all()[:10]  # Lấy 10 sách đầu tiên làm ví dụ

    def get_catalog(self, search_query=None):
        return self.repo.list_all(search_query)

    def create_book(self, title, author, price, stock):
        if float(price) < 0: raise ValueError("Price cannot be negative")
        return self.repo.add(title, author, float(price), int(stock))
    
    def edit_book(self, book_id, title, author, price, stock):
        book = self.repo.get_by_id(book_id)
        if not book:
            raise ValueError("Book not found")
        if float(price) < 0: raise ValueError("Price cannot be negative")
        updated_book = self.repo.update(book_id, title, author, float(price), int(stock))
        if not updated_book:
            raise ValueError("Failed to update book")
        return updated_book
    def delete_book(self, book_id):
        if not self.repo.delete(book_id):
            raise ValueError("Failed to delete book")

    def get_book_details(self, book_id) -> Optional[Book]:
        return self.repo.get_by_id(book_id)
    
    def search_books(self, query: str):
        return self.repo.list_all(query)

# --- 3. Cart Service (Shopping) ---
class CartService:
    def __init__(self, cart_repo: ICartRepository, book_repo: IBookRepository):
        self.cart_repo = cart_repo
        self.book_repo = book_repo

    def view_cart(self, customer_id: int) -> Cart:
        return self.cart_repo.get_active_cart(customer_id)

    def add_to_cart(self, customer_id: int, book_id: int, quantity: int):
        book = self.book_repo.get_by_id(book_id)
        if not book or book.stock < quantity:
            raise ValueError("Book not available or insufficient stock")
        
        cart = self.cart_repo.get_active_cart(customer_id)
        self.cart_repo.add_item(cart.id, book.id, quantity)

    def update_item(self, item_id: int, quantity: int):
        if quantity <= 0:
            self.cart_repo.remove_item(item_id)
        else:
            self.cart_repo.update_item_quantity(item_id, quantity)

    def remove_item(self, item_id: int):
        self.cart_repo.remove_item(item_id)