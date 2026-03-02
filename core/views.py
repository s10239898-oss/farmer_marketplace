from django.shortcuts import render
from products.models import Product, Category


def home(request):
    featured_products = Product.objects.filter(is_active=True).select_related(
        'farmer', 'category'
    ).prefetch_related('images', 'reviews').order_by('-created_at')[:8]
    categories = Category.objects.filter(parent__isnull=True)[:6]
    return render(request, 'index.html', {
        'featured_products': featured_products,
        'categories': categories,
    })
