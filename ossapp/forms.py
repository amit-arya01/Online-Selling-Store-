from django import forms
from .models import Product, Category

class ProductForm(forms.ModelForm):
    new_category = forms.CharField(max_length=50, required=False, label='New Category')

    class Meta:
        model = Product
        fields = ['name', 'price', 'desc', 'image', 'stock', 'category', 'new_category']