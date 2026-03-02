from django import forms
from .models import Review, Order


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=200)
    delivery_address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}))
    phone = forms.CharField(max_length=15)
    delivery_method = forms.ChoiceField(choices=Order.DELIVERY_CHOICES, widget=forms.RadioSelect)
    payment_method = forms.ChoiceField(choices=Order.PAYMENT_CHOICES, widget=forms.RadioSelect)
    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 2}))
    promo_code = forms.CharField(required=False, max_length=50)


class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(choices=[(i, '★' * i) for i in range(1, 6)], widget=forms.RadioSelect)

    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4}),
        }


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ('status',)
