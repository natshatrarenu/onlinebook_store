
from django.contrib.auth.models import User,auth
from django.views.decorators.csrf import csrf_exempt
from app.models import PurchaseModel, RegistrationModel
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
import random
from .models import BookModel 
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import render, get_object_or_404, redirect
from django.shortcuts import render, redirect
from django.http import JsonResponse
# Create your views here.

def navbar_home(request):
    return render(request,'navbar_home.html')

def nav_heading(request):
    return render(request,'nav_heading.html')

def signup_froentend(request):
    return render(request,'signup_froentend.html')

@csrf_exempt
def delete_purchase(request):
    if request.method == "POST":
        purchase_id = request.POST.get("purchase_id")
        try:
            purchase = PurchaseModel.objects.get(id=purchase_id)
            purchase.delete()
            return JsonResponse({"status": "success"})
        except PurchaseModel.DoesNotExist:
            return JsonResponse({"status": "error", "message": "Purchase not found"})
    return JsonResponse({"status": "error", "message": "Invalid request"})


def login_page(request):
    return render(request,"login_page.html")


def login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = auth.authenticate(username=username, password=password)

        if user is not None:
            auth.login(request, user)
            if user.is_superuser:
                return redirect("home_admin")
            else:
                request.session['uid'] = user.id
                return redirect("user_navbar")
        else:
            messages.error(request, "Invalid username or password")
            return redirect("login_page")
    else:
        return redirect("login_page")


def logout(request):
    auth.logout(request)
    return redirect("nav_heading")

def admin_navbar(request):
    return render(request,'admin_navbar.html')
    
def signup_backend(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("signup_froentend")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("signup_froentend")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect("signup_froentend")

        User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password,
            is_active=True
        )

        messages.success(request, "Registered successfully! Please login.")
        return redirect("login_page")

    return redirect("signup_froentend")

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_amount = 0

    for book_id, item_data in cart.items():
        book = BookModel.objects.get(id=book_id)
        quantity = item_data.get('quantity', 0)
        total_price = book.price * quantity

        cart_items.append({
            'id': book.id,
            'title': book.title,
            'price': book.price,
            'quantity': quantity,
            'image': book.image.url if book.image else '',
            'total_price': total_price
        })

        total_amount += total_price

    context = {
        'cart_items': cart_items,
        'total_amount': total_amount
    }

    return render(request, 'cart.html', context)




@csrf_exempt
def update_quantity(request):
    if request.method == "POST":
        cart = request.session.get('cart', {})
        book_id = request.POST.get('book_id')
        action = request.POST.get('action')

        if book_id in cart:
            if action == 'increase':
                cart[book_id]['quantity'] += 1
            elif action == 'decrease':
                cart[book_id]['quantity'] -= 1
                if cart[book_id]['quantity'] <= 0:
                    del cart[book_id]  

        request.session['cart'] = cart
        request.session['cart_count'] = len(cart)
        request.session.modified = True

        
        item_total = cart.get(book_id, {}).get('quantity', 0) * cart.get(book_id, {}).get('price', 0)

        
        total_amount = sum(item['price'] * item['quantity'] for item in cart.values())

        return JsonResponse({
            'status': 'success',
            'quantity': cart.get(book_id, {}).get('quantity', 0),
            'item_total': item_total,
            'cart_count': len(cart),
            'grand_total': total_amount
        })





def get_cart_count(request):
    cart = request.session.get('cart', {})
    cart_count = len(cart) 
    return JsonResponse({'cart_count': cart_count})



def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    book = get_object_or_404(BookModel, id=product_id)
    product_key = str(product_id)

    if product_key in cart:
        
        cart[product_key]['quantity'] += 1
    else:
        \
        cart[product_key] = {
            'id': book.id,
            'title': book.title,
            'price': float(book.price),
            'quantity': 1,
            'image': book.image.url if hasattr(book.image, 'url') else '/media/book_images/img.webp'
        }

    request.session['cart'] = cart
    request.session['cart_count'] = len(cart)  
    request.session.modified = True

    return redirect('cart_view')

def remove_item(request):
    cart = request.session.get('cart', {})
    book_id = request.POST.get('book_id')

    if str(book_id) in cart:
        del cart[str(book_id)]

    request.session['cart'] = cart
    request.session.modified = True

    grand_total = 0
    for item in cart.values():
        try:
            grand_total += item['price'] * item['quantity']
        except Exception as e:
            continue

    cart_count = len(cart)
    request.session['cart_count'] = cart_count  

    return JsonResponse({
        'status': 'success',
        'cart_count': cart_count,
        'grand_total': grand_total,
    })
@login_required
def buy_now(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    if product_id_str in cart:
        product_data = cart[product_id_str]
        book = get_object_or_404(BookModel, id=product_id)
        if book.stock < product_data['quantity']:
            messages.error(request, "Not enough stock for this product.")
            return redirect('cart_view')
        PurchaseModel.objects.create(
            user=request.user,
            book=book,
            customer_name=request.user.get_full_name() or request.user.username,
            customer_location="User Location Here",
            quantity=product_data['quantity'],
            payment_method="COD"  
        )
        book.stock -= product_data['quantity']
        book.save()
        del cart[product_id_str]
        request.session['cart'] = cart
        request.session['cart_count'] = sum(item['quantity'] for item in cart.values())
        messages.success(request, f"Successfully purchased {product_data['title']}!")
    else:
        messages.error(request, "Product not found in cart.")
    return redirect('cart_view')



def place_order(request):
    if request.method == "POST":
        name = request.POST.get('name')
        location = request.POST.get('location')
        payment_method = request.POST.get('payment_method')
        book_id = request.POST.get('book_id')
        quantity = int(request.POST.get('quantity', 1)) 

        if not book_id:
            return JsonResponse({'status': 'failed', 'message': 'Book ID not provided'})

        try:
            book = BookModel.objects.get(id=book_id)
        except BookModel.DoesNotExist:
            return JsonResponse({'status': 'failed', 'message': 'Book not found'})

        if quantity > book.stock:
            return JsonResponse({'status': 'failed', 'message': 'Insufficient stock'})

        
        book.stock -= quantity
        book.save()

       
        PurchaseModel.objects.create(
            user=request.user if request.user.is_authenticated else None,
            book=book,
            customer_name=name,
            customer_location=location,
            quantity=quantity,
            payment_method=payment_method
        )

        
        cart = request.session.get('cart', {})
        if str(book_id) in cart:
            del cart[str(book_id)]
            request.session['cart'] = cart
            request.session.modified = True

        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'status': 'failed', 'message': 'Invalid request method'})


@login_required
def place_all_order(request):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        if not cart:
            return JsonResponse({'status': 'failed', 'message': 'Cart is empty'})

        for book_id_str, details in cart.items():
            try:
                book = BookModel.objects.get(id=int(book_id_str))
            except BookModel.DoesNotExist:
                return JsonResponse({'status': 'failed', 'message': f'Book ID {book_id_str} not found'})

            quantity = int(details.get('quantity', 1))
            if quantity > book.stock:
                return JsonResponse({'status': 'failed', 'message': f'Not enough stock for {book.title}'})

            PurchaseModel.objects.create(
                user=request.user,
                book=book,
                customer_name=request.user.get_full_name() or request.user.username,
                customer_location="User Location Here", 
                quantity=quantity,
                payment_method="COD"
            )

            book.stock -= quantity
            book.save()
        request.session['cart'] = {}
        request.session['cart_count'] = 0
        request.session.modified = True

        return JsonResponse({'status': 'success'})
    
    return JsonResponse({'status': 'failed', 'message': 'Invalid request method'})


@user_passes_test(lambda u: u.is_superuser)
@login_required
def admin_purchase_history(request):
    purchases = PurchaseModel.objects.select_related('user', 'book').order_by('-purchase_date')
    return render(request, 'admin_purchase_history.html', {'purchases': purchases})

def book_list(request):
    books = BookModel.objects.all()
    return render(request, 'book_list.html', {'books': books})


def book_detail(request, book_id):
    book = get_object_or_404(BookModel, id=book_id)
    return render(request, 'book_detail.html', {'book': book})
    

def user_navbar(request):
    books = BookModel.objects.all()
    return render(request, 'user_navbar.html', {'books': books})

def add_book(request):
    if request.method == 'POST' and request.FILES['image']:
        title = request.POST['name']
        stock = request.POST['stock']
        author = request.POST['author']
        price = request.POST['price']
        image = request.FILES['image']
        publisher_id = request.POST['publisher_id']  

        
        new_book = BookModel(title=title, author=author, price=price, stock=stock, image=image, publisher_id=publisher_id)
        new_book.save()
        
        return redirect('manage_books')  

    return render(request, 'add_book.html')  

def new_collections(request):
    books = BookModel.objects.all()
    return render(request, 'new_collections.html', {'books': books})

def book_card_view(request):
    books = BookModel.objects.all()  
    return render(request, 'book_card.html', {'books': books})



def book_detail(request, book_id):
    book = get_object_or_404(BookModel, id=book_id)
    return render(request, 'book_detail.html', {'book': book})


def submit_order(request, book_id):
    if request.method == 'POST':
      
        book = get_object_or_404(BookModel, id=book_id)

   
        name = request.POST.get('name')
        location = request.POST.get('location')
        quantity = int(request.POST.get('quantity'))
        payment_method = request.POST.get('payment_method')

       
        if quantity > book.stock:
            messages.error(request, "Insufficient stock.")
            return redirect('book_detail', book_id=book.id)

      
        book.stock -= quantity
        book.save()

     
        purchase = PurchaseModel.objects.create(
            user=request.user if request.user.is_authenticated else None,
            book=book,
            customer_name=name,
            customer_location=location,
            quantity=quantity,
            payment_method=payment_method
        )
        
        messages.success(request, "Your order has been placed successfully!")
        return redirect('book_detail', book_id=book.id)
    else:
        return redirect('book_detail', book_id=book_id)


@user_passes_test(lambda u: u.is_superuser)
@login_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    messages.success(request, f'User {user.username} deleted successfully.')
    return redirect('admin_user_activity')

@user_passes_test(lambda u: u.is_superuser)
@login_required

def manage_books(request):
    books = BookModel.objects.all()
    return render(request, 'manage_books.html', {'books': books})


def edit_book(request, book_id):
    book = get_object_or_404(BookModel, id=book_id)
    
    if request.method == "POST":
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.price = request.POST.get('price')
        book.stock = request.POST.get('stock')
        book.publisher_id = request.POST.get('publisher_id')
    
        if request.FILES.get('image'):
            book.image = request.FILES.get('image')
        
        book.save()
        return redirect('manage_books')
    
    return render(request, 'edit_book.html', {'book': book})


def delete_book(request, book_id):
    book = get_object_or_404(BookModel, id=book_id)
    book.delete()
    return redirect('manage_books')

def change_password(request):
    if request.method == "POST":
        old_password = request.POST["old_password"]
        new_password = request.POST["new_password"]
        confirm_new_password = request.POST["confirm_new_password"]

        user = request.user

        if not user.check_password(old_password):
            messages.error(request, "Incorrect old password. Please try again.")
            return redirect("change_password")

        if new_password != confirm_new_password:
            messages.error(request, "New passwords do not match. Please try again.")
            return redirect("change_password")
        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user) 

        messages.success(request, "Password changed successfully.")
        return redirect("login_page")

    return render(request,"change_password.html")


def profile(request):
    if 'uid' in request.session:
        userId = request.session['uid']
        
       
        user = RegistrationModel.objects.filter(registration_id=userId).first()
        
        if not user:

            from django.contrib.auth.models import User
            reg_user = User.objects.get(id=userId)
            user = RegistrationModel.objects.create(registration=reg_user)
            
        
        return render(request, 'profile.html', {'user': user})  
    else:
        return redirect('login_page')
    


def home_admin(request):
    return render(request,'home_admin.html')

from django.db.models import Q


def view_books(request):
    books = BookModel.objects.all()
    return render(request, 'view_books.html', {'books': books})


def author_search(request):
    query = request.GET.get('searchQuery', '')
    
    if query:
     
        books = BookModel.objects.filter(Q(author__icontains=query) | Q(title__icontains=query))
    else:
        books = BookModel.objects.all()
    
    return render(request, 'view_books.html', {'books': books})


@csrf_exempt
def chatbot_response(request):
    if request.method == 'POST':
        user_message = request.POST.get('message', '').strip().lower()
        if not user_message:
            return JsonResponse({'response': 'Please enter a message.'})

       
        response = get_local_response(user_message)

        return JsonResponse({'response': response})
    return JsonResponse({'response': 'Invalid request.'}, status=400)

def get_local_response(message):
    
    if 'hi' in message or 'hello' in message or 'hey' in message:
        return "Hello! Welcome to the Online Book Store. How can I help you today?"

    elif 'about' in message and ('app' in message or 'site' in message or 'library' in message):
        return "This is an Online Book Store where you can browse, search, and buy books. Features include a carousel of featured images, book listings with details, cart management, user profiles, and search by author."

    books = BookModel.objects.all()

    
    if 'how many books' in message or 'available books' in message:
        return f"There are {books.count()} books available in the store."

    
    elif 'suggest' in message or 'recommend' in message:
        if books.exists():
            suggested = random.sample(list(books), min(3, books.count()))
            return "Here are some book suggestions:\n" + "\n".join([f"- {book.title} by {book.author} (₹{book.price})" for book in suggested])
        else:
            return "Sorry, no books available at the moment."

    
    elif 'low cost' in message or 'cheap' in message or 'inexpensive' in message:
        low_cost_books = books.filter(price__lt=500).order_by('price')[:3]
        if low_cost_books.exists():
            return "Here are some low-cost books:\n" + "\n".join([f"- {book.title} by {book.author} (₹{book.price})" for book in low_cost_books])
        else:
            return "Sorry, no low-cost books under ₹500 available."

    
    elif 'lowest' in message and 'price' in message or 'cheapest' in message:
        lowest_book = books.order_by('price').first()
        if lowest_book:
            return f"The lowest-priced book is '{lowest_book.title}' by {lowest_book.author} at ₹{lowest_book.price}."
        else:
            return "Sorry, no books available."

    
    else:
       
        potential_title = extract_book_title(message)
        if potential_title:
            book = books.filter(title__icontains=potential_title).first()
            if book:
                if 'author' in message:
                    return f"The author of '{book.title}' is {book.author}."
                elif 'price' in message:
                    return f"The price of '{book.title}' is ₹{book.price}."
                elif 'publisher' in message:
                    return f"The publisher ID of '{book.title}' is {book.publisher_id}."
                elif 'details' in message or 'info' in message:
                    return f"Details for '{book.title}': Author - {book.author}, Price - ₹{book.price}, Publisher ID - {book.publisher_id}."
                else:
                    
                    return f"Here's what I know about '{book.title}': Written by {book.author}, priced at ₹{book.price}, Publisher ID: {book.publisher_id}."
            else:
                return f"Sorry, I couldn't find a book matching '{potential_title}'."

  
    if 'book' in message or 'books' in message:
        return "Please specify more details, like the book title, or ask for suggestions, lowest price, etc."

    
    return "Sorry, I didn't understand that. You can ask about book suggestions, low-cost books, authors, prices, or general site features."

def extract_book_title(message):
    words = message.split()
    if 'of' in words:
        idx = words.index('of')
        return ' '.join(words[idx+1:]).strip('?.,!')
    elif 'book' in words:
        idx = words.index('book') + 1 if words.index('book') + 1 < len(words) else -1
        if idx > 0:
            return ' '.join(words[idx:]).strip('?.,!')
    elif 'is' in words and 'the' in words:
        try:
            start = words.index('the') + 1
            end = words.index('?') if '?' in words else len(words)
            return ' '.join(words[start:end]).strip('?.,!')
        except ValueError:
            pass
   
    return ' '.join(words[-3:]).strip('?.,!')