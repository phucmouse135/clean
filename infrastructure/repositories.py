from core.interfaces.repositories import *
from core.domain.entities import *
from .models import *

class DjangoCustomerRepo(ICustomerRepository):
    def get_by_email(self, email):
        try:
            orm = CustomerModel.objects.get(email=email)
            return Customer(orm.id, orm.name, orm.email, orm.password)
        except CustomerModel.DoesNotExist: return None

    def create(self, name, email, password):
        orm = CustomerModel.objects.create(name=name, email=email, password=password)
        return Customer(orm.id, orm.name, orm.email, orm.password)

class DjangoCartRepo(ICartRepository):
    def get_active_cart(self, customer_id):
        # Tự động tạo giỏ hàng nếu chưa có
        orm_cart, _ = CartModel.objects.get_or_create(customer_id=customer_id)
        
        # Mapping CartItems sang Entity
        items = []
        for item in orm_cart.items.select_related('book').all():
            book_entity = Book(item.book.id, item.book.title, item.book.author, float(item.book.price), item.book.stock)
            items.append(CartItem(item.id, book_entity, item.quantity))
            
        return Cart(orm_cart.id, orm_cart.customer_id, orm_cart.created_at, items)

    def add_item(self, cart_id, book_id, quantity):
        item, created = CartItemModel.objects.get_or_create(cart_id=cart_id, book_id=book_id)
        if not created:
            item.quantity += quantity
        else:
            item.quantity = quantity
        item.save()

    def update_item_quantity(self, item_id, quantity):
        CartItemModel.objects.filter(id=item_id).update(quantity=quantity)

    def remove_item(self, item_id):
        CartItemModel.objects.filter(id=item_id).delete()

# DjangoBookRepo giữ nguyên như bài trước
class DjangoBookRepo(IBookRepository):
    def list_all(self, query=None):
        orm_books = BookModel.objects.all()
        if query:
            orm_books = orm_books.filter(title__icontains=query)
        return [Book(b.id, b.title, b.author, float(b.price), b.stock) for b in orm_books]
    def get_by_id(self, book_id):
        try:
            b = BookModel.objects.get(id=book_id)
            return Book(b.id, b.title, b.author, float(b.price), b.stock)
        except BookModel.DoesNotExist: return None
    def add(self, title, author, price, stock):
        b = BookModel.objects.create(title=title, author=author, price=price, stock=stock)
        return Book(b.id, b.title, b.author, float(b.price), b.stock)
    def update(self, book_id, title, author, price, stock):
        try:
            b = BookModel.objects.get(id=book_id)
            b.title = title
            b.author = author
            b.price = price
            b.stock = stock
            b.save()
            return Book(b.id, b.title, b.author, float(b.price), b.stock)
        except BookModel.DoesNotExist: return None
    def delete(self, book_id):
        deleted, _ = BookModel.objects.filter(id=book_id).delete()
        return deleted > 0
    
    def search_books(self, query):
        orm_books = BookModel.objects.filter(title__icontains=query)
        return [Book(b.id, b.title, b.author, float(b.price), b.stock) for b in orm_books]
    
    def get_book_details(self, book_id):
        try:
            b = BookModel.objects.get(id=book_id)
            return Book(b.id, b.title, b.author, float(b.price), b.stock)
        except BookModel.DoesNotExist: return None
        
    