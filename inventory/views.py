from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import F, ProtectedError
from django.utils import timezone
from django.views.decorators.http import require_POST
from functools import wraps

from .models import Product, Order
from .forms import ProductForm, OrderForm


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            return HttpResponse("Unauthorized", status=403)
        return view(request, *args, **kwargs)
    return wrapper


def home_name(user):
    return 'admin_dashboard' if user.is_superuser else 'user_dashboard'


def home(request):
    return redirect(home_name(request.user) if request.user.is_authenticated else 'login')


def dashboard_context():
    products = list(Product.objects.all())
    return {
        'products': products,
        'names': [p.name for p in products],
        'quantities': [p.quantity for p in products],
        'total_stock': sum(p.quantity for p in products),
        'low_stock': sum(p.is_low for p in products),
    }


# 🔐 LOGIN
def user_login(request):
    if request.user.is_authenticated:
        return redirect(home_name(request.user))

    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )

        if user:
            login(request, user)
            return redirect(home_name(user))
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# 🚪 LOGOUT
@require_POST
@login_required
def user_logout(request):
    logout(request)
    return redirect('login')


# 👑 ADMIN DASHBOARD
@admin_required
def admin_dashboard(request):
    return render(request, 'admin_dashboard.html', dashboard_context())


# 👤 USER DASHBOARD
@login_required
def user_dashboard(request):
    return render(request, 'user_dashboard.html', dashboard_context())


# ➕ ADD PRODUCT
@admin_required
def add_product(request):
    form = ProductForm(request.POST or None)

    if form.is_valid():
        form.save()
        messages.success(request, "✅ Product added successfully!")
        return redirect('inventory_page')

    return render(request, 'form.html', {'form': form})


# ✏️ UPDATE PRODUCT
@admin_required
def update_product(request, id):
    product = get_object_or_404(Product, id=id)
    form = ProductForm(request.POST or None, instance=product)

    if form.is_valid():
        form.save()
        messages.success(request, "✏️ Product updated successfully!")
        return redirect('inventory_page')

    return render(request, 'form.html', {'form': form})


# ❌ DELETE PRODUCT
@require_POST
@admin_required
def delete_product(request, id):
    try:
        get_object_or_404(Product, id=id).delete()
        messages.success(request, "🗑️ Product deleted!")
    except ProtectedError:
        messages.error(request, "Cannot delete: this product has orders.")
    return redirect('inventory_page')


# 🧾 SIGNUP
def user_signup(request):
    is_admin = request.user.is_superuser
    form = UserCreationForm(request.POST or None)

    if form.is_valid():
        user = form.save(commit=False)
        # only an existing admin can create another admin
        if is_admin and request.POST.get('role') == 'admin':
            user.is_superuser = user.is_staff = True
        user.save()
        messages.success(request, "🎉 Account created successfully!")
        return redirect(home_name(request.user) if request.user.is_authenticated else 'login')

    return render(request, 'signup.html', {'form': form})


# 📦 INVENTORY
@login_required
def inventory_page(request):
    products = Product.objects.all()

    # ✅ get unique categories
    categories = Product.objects.values_list('category', flat=True).order_by('category').distinct()

    return render(request, 'inventory.html', {
        'products': products,
        'categories': categories
    })


# 🛒 ORDERS LIST
@admin_required
def orders(request):
    order_list = Order.objects.select_related('product').order_by('-date')
    return render(request, 'orders.html', {
        'orders': order_list,
        'total_sales': sum(o.total_price for o in order_list),
    })


# ❌ DELETE ORDER
@require_POST
@admin_required
def delete_order(request, id):
    with transaction.atomic():
        order = get_object_or_404(Order.objects.select_for_update(), id=id)
        Product.objects.filter(pk=order.product_id).update(quantity=F('quantity') + order.quantity)
        order.delete()
    messages.success(request, "🗑️ Order deleted & stock restored!")
    return redirect('orders')


# 📊 REPORTS
@admin_required
def reports(request):
    raw_orders = [{
        'name': o.product.name,
        'quantity': o.quantity,
        'price': float(o.unit_price),
        'date': timezone.localtime(o.date).strftime('%Y-%m-%d'),
    } for o in Order.objects.select_related('product')]

    return render(request, 'reports.html', {'raw_orders': raw_orders})


# ➕ CREATE ORDER
@admin_required
def create_order(request):
    form = OrderForm(request.POST or None)

    if form.is_valid():
        order = form.save(commit=False)
        with transaction.atomic():
            # checks and deducts in one query, so two orders cannot oversell
            updated = Product.objects.filter(
                pk=order.product_id, quantity__gte=order.quantity
            ).update(quantity=F('quantity') - order.quantity)
            if updated:
                order.unit_price = order.product.price
                order.save()

        if updated:
            messages.success(request, "✅ Order placed successfully!")
            return redirect('orders')
        messages.error(request, "❌ Not enough stock!")
        return redirect('create_order')

    return render(request, 'create_order.html', {
        'form': form,
        'products': Product.objects.all()
    })