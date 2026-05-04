"""
Product forms for frontend views.
"""

from django import forms

from products.models import Category, Product


class CategoryForm(forms.ModelForm):
    """Form for creating and updating product categories."""

    class Meta:
        model = Category
        fields = ["name", "description", "parent", "is_active"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "description": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
            ),
            "parent": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
        }


class ProductForm(forms.ModelForm):
    """Form for creating and updating products."""

    class Meta:
        model = Product
        fields = [
            "name",
            "sku",
            "barcode",
            "category",
            "description",
            "unit_price",
            "cost_price",
            "unit",
            "reorder_level",
            "image",
            "is_active",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "sku": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "barcode": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "category": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "description": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
            ),
            "unit_price": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "step": "0.01"}
            ),
            "cost_price": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "step": "0.01"}
            ),
            "unit": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "reorder_level": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
        }
