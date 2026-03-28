from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.conf import settings
from django.urls import reverse
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import *
import requests 

# --- 1. USER REGISTRATION ---
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.email = request.POST.get('email')
            user.save()
            messages.success(request, f'Account created for {user.username}!')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'store/register.html', {'form': form})

# --- 2. CUSTOMER-ONLY LOGIN ---
def customer_login(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)

        if user is not None:
            # BLOCK ADMINS: If user is staff or superuser, don't let them in
            if user.is_staff or user.is_superuser:
                messages.error(request, "Admins cannot login here. Please use the Admin Dashboard.")
                return redirect('login')
            else:
                login(request, user)
                return redirect('store')
        else:
            messages.error(request, "Invalid username or password.")
            
    return render(request, 'store/login.html')

# --- 3. STORE HOME ---
def store(request):
    products = Product.objects.all()
    query = request.GET.get('q')
    category = request.GET.get('category')
    if query: products = products.filter(name__icontains=query)
    if category: products = products.filter(category__name__iexact=category)

    cartItems = 0
    if request.user.is_authenticated:
        order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        cartItems = order.get_cart_items
    
    return render(request, 'store/store.html', {'products': products, 'cartItems': cartItems})

# --- 4. CART ---
def cart(request):
    if request.user.is_authenticated:
        order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        items = []; order = {'get_cart_total': 0}; cartItems = 0

    return render(request, 'store/cart.html', {'items': items, 'order': order, 'cartItems': cartItems})

# --- 5. UPDATE CART ITEMS ---
def updateItem(request):
    productId = request.GET.get('productId')
    action = request.GET.get('action')
    product = Product.objects.get(id=productId)
    order, created = Order.objects.get_or_create(customer=request.user, complete=False)
    orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)

    if action == 'add':
        orderItem.quantity += 1
    elif action == 'remove':
        orderItem.quantity -= 1

    orderItem.save()
    if orderItem.quantity <= 0:
        orderItem.delete()

    return JsonResponse('success', safe=False)

# --- 6. PRODUCT DETAIL ---
def product_detail(request, pk):
    product = get_object_or_404(Product, id=pk)
    cartItems = 0
    if request.user.is_authenticated:
        order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        cartItems = order.get_cart_items
    context = {'product': product, 'cartItems': cartItems}
    return render(request, 'store/product_detail.html', context)

# --- 7. CHECKOUT ---
def checkout(request):
    if request.user.is_authenticated:
        order, created = Order.objects.get_or_create(customer=request.user, complete=False)
        items = order.orderitem_set.all()
        cartItems = order.get_cart_items
    else:
        items = []; order = {'get_cart_total': 0}; cartItems = 0

    context = {'items': items, 'order': order, 'cartItems': cartItems}
    return render(request, 'store/checkout.html', context)

# --- 8. INSTAMOJO PAYMENT PROCESS ---
def process_payment(request):
    if request.user.is_authenticated:
        try:
            order = Order.objects.get(customer=request.user, complete=False)
            success_url = request.build_absolute_uri(reverse('payment-success'))
            
            headers = {
                "X-Api-Key": settings.INSTAMOJO_API_KEY,
                "X-Auth-Token": settings.INSTAMOJO_AUTH_TOKEN
            }

            user_email = request.user.email or "guest@example.com"

            payload = {
                'purpose': f'PastelStore Order #{order.id}',
                'amount': str(order.get_cart_total),
                'buyer_name': request.user.username,
                'email': user_email,
                'redirect_url': success_url,
                'allow_repeated_payments': False,
            }

            response = requests.post(
                f"{settings.INSTAMOJO_URL}payment-requests/", 
                data=payload, 
                headers=headers,
                verify=False 
            )
            
            if response.status_code == 201:
                data = response.json()
                return redirect(data['payment_request']['longurl'])
            else:
                return JsonResponse(f"Instamojo Error: {response.text}", safe=False)
        
        except Exception as e:
            return JsonResponse(f"System Error: {str(e)}", safe=False)

    return redirect('login')

# --- 9. SUCCESS REDIRECT ---
def payment_success(request):
    if request.user.is_authenticated:
        order = Order.objects.get(customer=request.user, complete=False)
        order.complete = True 
        order.save()
        
    return render(request, 'store/success.html')
