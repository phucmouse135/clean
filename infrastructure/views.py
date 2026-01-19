from django.shortcuts import render, redirect
from .repositories import DjangoBookRepo, DjangoCustomerRepo, DjangoCartRepo
from core.usecases.services import BookService, AuthService, CartService
from .models import CustomerModel

# --- Helpers ---
def get_book_service(): return BookService(DjangoBookRepo())
def get_auth_service(): return AuthService(DjangoCustomerRepo())
def get_cart_service(): return CartService(DjangoCartRepo(), DjangoBookRepo())

# --- Auth Views ---
def register_view(request):
    if request.method == 'POST':
        try:
            name = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            if CustomerModel.objects.filter(email=email).exists():
                return render(request, 'accounts/register.html', {'error': 'Email already exists!'})
            CustomerModel.objects.create(name=name, email=email, password=password)
            return redirect('login')
        except ValueError as e:
            return render(request, 'accounts/register.html', {'error': str(e)})
    return render(request, 'accounts/register.html')

def login_view(request):
    if request.method == 'POST':
        try:
            email = request.POST.get('email')
            password = request.POST.get('password')
            customer = CustomerModel.objects.get(email=email, password=password)
            request.session['customer_id'] = customer.id
            request.session['customer_name'] = customer.name
            return redirect('book_list')
        except CustomerModel.DoesNotExist:
            return render(request, 'accounts/login.html', {'error': 'Invalid credentials'})
    return render(request, 'accounts/login.html')

def logout_view(request):
    request.session.flush()
    return redirect('login')

# --- Book Views ---
def book_list(request):
    books = get_book_service().get_catalog(request.GET.get('q'))
    return render(request, 'books/book_list.html', {'books': books})

# ... (Add/Edit/Delete Book views tương tự bài trước) ...

# --- Cart Views ---
def cart_view(request):
    if 'customer_id' not in request.session:
        return redirect('login')
    cart = get_cart_service().view_cart(request.session['customer_id'])
    return render(request, 'cart/view_cart.html', {'cart': cart})

def add_to_cart(request, book_id):
    if 'customer_id' not in request.session:
        return redirect('login')
    try:
        get_cart_service().add_to_cart(request.session['customer_id'], book_id, 1)
    except ValueError:
        pass # Xử lý lỗi nếu cần
    return redirect('cart_view')

def update_cart_item(request, item_id):
    if request.method == 'POST':
        qty = int(request.POST.get('quantity', 1))
        get_cart_service().update_item(item_id, qty)
    return redirect('cart_view')

def remove_cart_item(request, item_id):
    get_cart_service().remove_item(item_id)
    return redirect('cart_view')
def home(request):
    books = get_book_service().home()
    return render(request, 'books/home.html', {'books': books})
def add_book(request):
    if request.method == 'POST':
        try:
            get_book_service().create_book(request.POST['title'], request.POST['author'], request.POST['price'], request.POST['stock'])
            return redirect('book_list')
        except ValueError as e: return render(request, 'books/add_book.html', {'error': str(e)})
    return render(request, 'books/add_book.html')
def edit_book(request, book_id):
    book = get_book_service().get_book_details(book_id)
    if not book: return redirect('book_list')
    if request.method == 'POST':
        try:
            get_book_service().edit_book(book_id, request.POST['title'], request.POST['author'], request.POST['price'], request.POST['stock'])
            return redirect('book_list')
        except ValueError as e: return render(request, 'books/edit_book.html', {'book': book, 'error': str(e)})
    return render(request, 'books/edit_book.html', {'book': book})
def delete_book(request, book_id):
    try:
        get_book_service().delete_book(book_id)
    except ValueError: pass # Xử lý lỗi nếu cần
    return redirect('book_list')

def book_details(request, book_id):
    book = get_book_service().get_book_details(book_id)
    if not book: return redirect('book_list')
    return render(request, 'books/book_details.html', {'book': book})

def search_books(request):
    query = request.GET.get('q')
    books = get_book_service().search_books(query)
    return render(request, 'books/search_results.html', {'books': books, 'query': query})   

