from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Product, Category, ProductImage
from .forms import ProductForm, ProductImageFormSet, ProductFilterForm
from accounts.views import farmer_required, verified_farmer_required


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related('farmer', 'category').prefetch_related('images', 'reviews')
    form = ProductFilterForm(request.GET)

    if form.is_valid():
        q = form.cleaned_data.get('q')
        category = form.cleaned_data.get('category')
        min_price = form.cleaned_data.get('min_price')
        max_price = form.cleaned_data.get('max_price')
        is_organic = form.cleaned_data.get('is_organic')
        sort = form.cleaned_data.get('sort')

        if q:
            products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))
        if category:
            products = products.filter(category=category)
        if min_price:
            products = products.filter(price__gte=min_price)
        if max_price:
            products = products.filter(price__lte=max_price)
        if is_organic:
            products = products.filter(is_organic=True)
        if sort:
            products = products.order_by(sort)

    paginator = Paginator(products, 12)
    page = request.GET.get('page')
    products = paginator.get_page(page)
    categories = Category.objects.all()
    return render(request, 'products/product_list.html', {'products': products, 'form': form, 'categories': categories})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    reviews = product.reviews.all().order_by('-created_at')
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    can_review = False
    if request.user.is_authenticated and request.user.is_buyer:
        from orders.models import Order
        can_review = Order.objects.filter(
            buyer=request.user, items__product=product, status='delivered'
        ).exists() and not product.reviews.filter(buyer=request.user).exists()
    return render(request, 'products/product_detail.html', {
        'product': product, 'reviews': reviews, 'related': related, 'can_review': can_review
    })


@verified_farmer_required
def farmer_product_list(request):
    products = Product.objects.filter(farmer=request.user).order_by('-created_at')
    return render(request, 'products/farmer_product_list.html', {'products': products})


@verified_farmer_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)
        formset = ProductImageFormSet(request.POST, request.FILES)
        if form.is_valid() and formset.is_valid():
            product = form.save(commit=False)
            product.farmer = request.user
            product.save()
            formset.instance = product
            formset.save()
            messages.success(request, f'Product "{product.name}" added successfully.')
            return redirect('farmer_product_list')
    else:
        form = ProductForm()
        formset = ProductImageFormSet()
    return render(request, 'products/product_form.html', {'form': form, 'formset': formset, 'action': 'Add'})


@verified_farmer_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        formset = ProductImageFormSet(request.POST, request.FILES, instance=product)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, f'Product "{product.name}" updated.')
            return redirect('farmer_product_list')
    else:
        form = ProductForm(instance=product)
        formset = ProductImageFormSet(instance=product)
    return render(request, 'products/product_form.html', {'form': form, 'formset': formset, 'action': 'Edit', 'product': product})


@verified_farmer_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted.')
        return redirect('farmer_product_list')
    return render(request, 'products/product_confirm_delete.html', {'product': product})
