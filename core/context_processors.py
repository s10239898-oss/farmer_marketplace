def cart_count(request):
    count = 0
    if request.user.is_authenticated:
        try:
            from orders.models import Cart
            cart = Cart.objects.get(user=request.user)
            count = cart.item_count
        except Exception:
            pass
    return {'cart_count': count}

def currency_symbol(request):
    return {'currency_symbol': 'ksh'}
