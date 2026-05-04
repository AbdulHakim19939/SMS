"""
Supplier forms for frontend views.
"""

from django import forms

from suppliers.models import Supplier, SupplierContact


class SupplierForm(forms.ModelForm):
    """Form for creating and updating suppliers."""

    class Meta:
        model = Supplier
        fields = [
            "name",
            "code",
            "email",
            "phone",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
            "website",
            "tax_id",
            "payment_terms",
            "lead_time_days",
            "rating",
            "notes",
            "is_active",
        ]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "code": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "address": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 2}
            ),
            "city": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "state": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "country": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "postal_code": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "website": forms.URLInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "tax_id": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "payment_terms": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "lead_time_days": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "rating": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "step": "0.01", "min": "0", "max": "5"}
            ),
            "notes": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
            ),
        }


class SupplierContactForm(forms.ModelForm):
    """Form for supplier contact persons."""

    class Meta:
        model = SupplierContact
        fields = ["name", "title", "email", "phone", "is_primary"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "title": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
        }
