from django import forms
from .models import Meal


class MealForm(forms.ModelForm):
    class Meta:
        model = Meal
        fields = [
            'name', 'category', 'description', 'image',
            'price_per_100g', 'protein_per_100g', 'calories_per_100g',
            'carbs_per_100g', 'fat_per_100g',
            'is_customizable', 'is_available',
            'min_quantity_grams', 'max_quantity_grams',
        ]
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}
