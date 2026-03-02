"""accounts/decorators.py - Custom permission decorators."""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def farmer_required(view_func):
    """Decorator that checks if user is a farmer."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_farmer:
            messages.error(request, 'This area is for farmers only.')
            return redirect('core:home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def verified_farmer_required(view_func):
    """Decorator that checks if user is a verified farmer (all farmers are now auto-verified)."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_farmer:
            messages.error(request, 'This area is for farmers only.')
            return redirect('core:home')
        # All farmers are now automatically verified
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def buyer_required(view_func):
    """Decorator that checks if user is a buyer."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if not request.user.is_buyer:
            messages.error(request, 'This area is for buyers only.')
            return redirect('core:home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view
