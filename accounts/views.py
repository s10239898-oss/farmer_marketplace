from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from .forms import SignUpForm, UserProfileForm, FarmerProfileForm
from .models import FarmerProfile
from functools import wraps


def farmer_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_farmer:
            messages.error(request, 'Access denied. Farmer account required.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped


def verified_farmer_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_farmer:
            messages.error(request, 'Access denied. Farmer account required.')
            return redirect('home')
        # All farmers are now automatically verified
        return view_func(request, *args, **kwargs)
    return _wrapped


def buyer_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_buyer:
            messages.error(request, 'Access denied. Buyer account required.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Auto-verify farmers upon signup
            if user.is_farmer:
                user.is_verified = True
                user.save()
                # Create farmer profile automatically
                FarmerProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        'farm_name': f"{user.username}'s Farm",
                        'farm_location': 'To be updated',
                        'description': 'Farmer account automatically verified'
                    }
                )
            login(request, user)
            if user.is_farmer:
                messages.success(request, 'Farmer account created and automatically verified! Welcome to Farmer Marketplace.')
                return redirect('farmer_dashboard')
            messages.success(request, 'Account created successfully! Welcome to Farmer Marketplace.')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@farmer_required
def farmer_verification_view(request):
    profile, created = FarmerProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = FarmerProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Farmer profile updated successfully!')
            return redirect('farmer_dashboard')
    else:
        form = FarmerProfileForm(instance=profile)
    return render(request, 'accounts/farmer_verification.html', {'form': form})


@farmer_required
def farmer_dashboard_view(request):
    from products.models import Product
    from orders.models import Order
    products = Product.objects.filter(farmer=request.user)
    orders = Order.objects.filter(farmer=request.user).order_by('-order_date')
    pending_orders = orders.filter(status='pending').count()
    total_revenue = sum(o.total_amount for o in orders.filter(status='delivered'))
    low_stock = products.filter(quantity_available__lte=5, is_active=True)
    ctx = {
        'products': products,
        'orders': orders[:10],
        'pending_orders': pending_orders,
        'total_revenue': total_revenue,
        'low_stock': low_stock,
        'products_count': products.count(),
    }
    return render(request, 'accounts/farmer_dashboard.html', ctx)
