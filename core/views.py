from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import Category, Product
from django.contrib.auth.decorators import login_required

def home(request):

    categories = Category.objects.all()

    products = Product.objects.order_by('-created_at')

    context = {
        'categories': categories,
        'products': products
    }

    return render(request, 'core/home.html', context)

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register')

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, 'Account created successfully')
        return redirect('login')

    return render(request, 'core/register.html')
def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        username = request.POST['username']

        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        else:

            messages.error(
                request,
                'Invalid username or password'
            )

            return redirect('login')

    return render(request, 'core/login.html')

def logout_view(request):

    logout(request)

    messages.success(request, 'Logged out successfully')

    return redirect('home')

def category_products(request, category_id):

    category = Category.objects.get(id=category_id)

    products = Product.objects.filter(category=category)

    context = {
        'category': category,
        'products': products
    }

    return render(request, 'core/category_products.html', context)

def product_detail(request, product_id):

    product = Product.objects.get(id=product_id)

    context = {
        'product': product
    }

    return render(request, 'core/product_detail.html', context)

@login_required
def add_product(request):

    categories = Category.objects.all()

    if request.method == 'POST':

        title = request.POST['title']

        description = request.POST['description']

        price = request.POST['price']

        contact_number = request.POST['contact_number']

        category_id = request.POST['category']

        image = request.FILES['image']

        category = Category.objects.get(id=category_id)

        Product.objects.create(
            seller=request.user,
            category=category,
            title=title,
            description=description,
            price=price,
            contact_number=contact_number,
            image=image
        )

        messages.success(request, 'Product uploaded successfully')

        return redirect('home')

    context = {
        'categories': categories
    }

    return render(request, 'core/add_product.html', context)

@login_required
def my_products(request):

    products = Product.objects.filter(
        seller=request.user
    ).order_by('-created_at')

    context = {
        'products': products
    }

    return render(request, 'core/my_products.html', context)

@login_required
def delete_product(request, product_id):

    product = Product.objects.get(id=product_id)

    if product.seller == request.user:

        product.delete()

        messages.success(request, 'Product deleted successfully')

    return redirect('my_products')

@login_required
def edit_product(request, product_id):

    product = Product.objects.get(id=product_id)

    categories = Category.objects.all()

    if product.seller != request.user:
        return redirect('home')

    if request.method == 'POST':

        product.title = request.POST['title']

        product.description = request.POST['description']

        product.price = request.POST['price']

        product.contact_number = request.POST['contact_number']

        contact_number = request.POST['contact_number']

        category_id = request.POST['category']

        product.category = Category.objects.get(id=category_id)

        if 'image' in request.FILES:
            product.image = request.FILES['image']

        product.save()

        messages.success(request, 'Product updated successfully')

        return redirect('my_products')

    context = {
        'product': product,
        'categories': categories
    }

    return render(request, 'core/edit_product.html', context)