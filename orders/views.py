from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Cart, CartItem, Order, OrderItem, Review, PromoCode
from .forms import CheckoutForm, ReviewForm, OrderStatusForm
from products.models import Product
from accounts.views import buyer_required, farmer_required


def get_or_create_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def cart_view(request):
    cart = get_or_create_cart(request.user)
    return render(request, 'orders/cart.html', {'cart': cart})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    if request.user.is_farmer and product.farmer == request.user:
        messages.error(request, "You cannot buy your own products.")
        return redirect('product_detail', slug=product.slug)

    qty = float(request.POST.get('quantity', 1))
    if qty <= 0 or qty > float(product.quantity_available):
        messages.error(request, f"Invalid quantity. Available: {product.quantity_available} {product.unit}")
        return redirect('product_detail', slug=product.slug)

    cart = get_or_create_cart(request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        new_qty = item.quantity + qty
        if new_qty > float(product.quantity_available):
            messages.warning(request, f"Only {product.quantity_available} {product.unit} available.")
            return redirect('cart')
        item.quantity = new_qty
    else:
        item.quantity = qty
    item.save()
    messages.success(request, f'"{product.name}" added to cart.')
    return redirect('cart')


@login_required
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    qty = float(request.POST.get('quantity', 1))
    if qty <= 0:
        item.delete()
        messages.info(request, 'Item removed from cart.')
    elif qty > float(item.product.quantity_available):
        messages.warning(request, f'Only {item.product.quantity_available} {item.product.unit} available.')
    else:
        item.quantity = qty
        item.save()
    return redirect('cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, 'Item removed from cart.')
    return redirect('cart')


@login_required
def checkout_view(request):
    cart = get_or_create_cart(request.user)
    if not cart.items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('product_list')

    discount = 0
    promo_applied = request.session.get('promo_discount', 0)
    subtotal = float(cart.total)
    shipping = 50.0
    total = subtotal + shipping - promo_applied

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            promo_code = data.get('promo_code')
            if promo_code:
                try:
                    promo = PromoCode.objects.get(
                        code=promo_code, is_active=True,
                        valid_from__lte=timezone.now(), valid_to__gte=timezone.now()
                    )
                    if promo.used_count < promo.max_uses:
                        discount = float(subtotal * promo.discount_percent / 100)
                        total = subtotal + shipping - discount
                        request.session['promo_discount'] = discount
                        request.session['promo_code'] = promo_code
                        messages.success(request, f'Promo code applied! -{promo.discount_percent}% discount.')
                    else:
                        messages.error(request, 'Promo code usage limit reached.')
                except PromoCode.DoesNotExist:
                    messages.error(request, 'Invalid or expired promo code.')

            # Group cart items by farmer
            farmers_items = {}
            for item in cart.items.all():
                farmer = item.product.farmer
                if farmer not in farmers_items:
                    farmers_items[farmer] = []
                farmers_items[farmer].append(item)

            orders_created = []
            for farmer, items in farmers_items.items():
                farmer_total = sum(float(i.subtotal) for i in items) + shipping
                order = Order.objects.create(
                    buyer=request.user,
                    farmer=farmer,
                    delivery_method=data['delivery_method'],
                    delivery_address=data['delivery_address'],
                    total_amount=farmer_total,
                    payment_method=data['payment_method'],
                    notes=data.get('notes', ''),
                    shipping_cost=shipping,
                )
                for item in items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        quantity=item.quantity,
                        price_at_time=item.product.price,
                    )
                    # Deduct stock on COD or online
                    item.product.quantity_available -= item.quantity
                    if item.product.quantity_available <= 0:
                        item.product.quantity_available = 0
                        item.product.is_active = False
                    item.product.save()
                orders_created.append(order)

            cart.items.all().delete()
            request.session.pop('promo_discount', None)
            request.session.pop('promo_code', None)

            if data['payment_method'] == 'online':
                return redirect('payment_simulation', order_id=orders_created[0].pk)

            messages.success(request, 'Order placed successfully!')
            return redirect('order_history')
    else:
        form = CheckoutForm(initial={
            'full_name': request.user.get_full_name(),
            'delivery_address': request.user.address,
            'phone': request.user.phone,
        })

    return render(request, 'orders/checkout.html', {
        'cart': cart, 'form': form, 'subtotal': subtotal,
        'shipping': shipping, 'total': total, 'discount': promo_applied,
    })


@login_required
def payment_simulation(request, order_id):
    order = get_object_or_404(Order, pk=order_id, buyer=request.user)
    if request.method == 'POST':
        order.payment_status = True
        order.save()
        messages.success(request, 'Payment successful! Order placed.')
        return redirect('order_history')
    return render(request, 'orders/payment.html', {'order': order})


@login_required
def order_history(request):
    orders = Order.objects.filter(buyer=request.user).order_by('-order_date')
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if order.buyer != request.user and order.farmer != request.user:
        messages.error(request, 'Access denied.')
        return redirect('home')
    return render(request, 'orders/order_detail.html', {'order': order})


@farmer_required
def farmer_orders(request):
    orders = Order.objects.filter(farmer=request.user).order_by('-order_date')
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'orders/farmer_orders.html', {'orders': orders, 'status_choices': Order.STATUS_CHOICES})


@farmer_required
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk, farmer=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        old_status = order.status

        if new_status == 'cancelled' and old_status not in ('delivered',):
            # Restore stock
            for item in order.items.all():
                if item.product:
                    item.product.quantity_available += item.quantity
                    item.product.is_active = True
                    item.product.save()

        order.status = new_status
        if new_status == 'delivered':
            order.payment_status = True
        order.save()
        messages.success(request, f'Order status updated to {new_status}.')
    return redirect('farmer_orders')


@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    # Verify buyer purchased and received
    has_order = Order.objects.filter(
        buyer=request.user, items__product=product, status='delivered'
    ).exists()
    if not has_order:
        messages.error(request, 'You can only review products you have purchased and received.')
        return redirect('product_detail', slug=product.slug)

    if Review.objects.filter(buyer=request.user, product=product).exists():
        messages.warning(request, 'You have already reviewed this product.')
        return redirect('product_detail', slug=product.slug)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.buyer = request.user
            review.product = product
            review.save()
            messages.success(request, 'Review submitted!')
            return redirect('product_detail', slug=product.slug)
    else:
        form = ReviewForm()
    return render(request, 'orders/review_form.html', {'form': form, 'product': product})
