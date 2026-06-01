from django import forms
from .models import Order
from meals.models import CookingOption


class AddToCartForm(forms.Form):
    quantity_grams = forms.IntegerField(min_value=50, max_value=500, initial=100)
    cooking_option = forms.ModelChoiceField(
        queryset=CookingOption.objects.none(),
        required=False,
        empty_label='No preference'
    )
    special_instructions = forms.CharField(
        widget=forms.Textarea(attrs={
            'rows': 2,
            'placeholder': 'E.g. Less salt, no oil...'
        }),
        required=False, max_length=500
    )

    def __init__(self, meal=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if meal:
            self.fields['cooking_option'].queryset = meal.cooking_options.all()
            self.fields['quantity_grams'].widget.attrs.update({
                'min': meal.min_quantity_grams,
                'max': meal.max_quantity_grams,
            })


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['delivery_address', 'payment_method', 'special_instructions']
        widgets = {
            'delivery_address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Door No, Street, Area, City, PIN Code'
            }),
            'special_instructions': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Any special request for this order?'
            }),
        }
