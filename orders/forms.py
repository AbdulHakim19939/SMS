"""
Order forms for frontend views.
"""

from django import forms
from django.forms import inlineformset_factory

from orders.models import (
    Customer,
    PurchaseOrder,
    PurchaseOrderItem,
    SalesOrder,
    SalesOrderItem,
)


class CustomerForm(forms.ModelForm):
    """Form for creating and updating customers."""

    class Meta:
        model = Customer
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
            "notes": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
            ),
        }


class PurchaseOrderForm(forms.ModelForm):
    """Form for purchase order header information."""

    class Meta:
        model = PurchaseOrder
        fields = [
            "order_number",
            "supplier",
            "warehouse",
            "status",
            "order_date",
            "expected_delivery_date",
            "received_date",
            "notes",
        ]
        widgets = {
            "order_number": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "supplier": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "warehouse": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "status": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "order_date": forms.DateInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "type": "date"}
            ),
            "expected_delivery_date": forms.DateInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "type": "date"}
            ),
            "received_date": forms.DateInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "type": "date"}
            ),
            "notes": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
            ),
        }


class PurchaseOrderItemForm(forms.ModelForm):
    """Form for individual purchase order line items."""

    class Meta:
        model = PurchaseOrderItem
        fields = ["product", "quantity", "price", "received_quantity", "notes"]
        widgets = {
            "product": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "quantity": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "price": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "step": "0.01"}
            ),
            "received_quantity": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "notes": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
        }


class SalesOrderForm(forms.ModelForm):
    """Form for sales order header information."""

    class Meta:
        model = SalesOrder
        fields = [
            "order_number",
            "customer",
            "warehouse",
            "status",
            "order_date",
            "shipping_date",
            "delivery_date",
            "shipping_address",
            "notes",
        ]
        widgets = {
            "order_number": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "customer": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "warehouse": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "status": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "order_date": forms.DateInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "type": "date"}
            ),
            "shipping_date": forms.DateInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "type": "date"}
            ),
            "delivery_date": forms.DateInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "type": "date"}
            ),
            "shipping_address": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 2}
            ),
            "notes": forms.Textarea(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
            ),
        }


class SalesOrderItemForm(forms.ModelForm):
    """Form for individual sales order line items."""

    class Meta:
        model = SalesOrderItem
        fields = ["product", "quantity", "price", "shipped_quantity", "notes"]
        widgets = {
            "product": forms.Select(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "quantity": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "price": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "step": "0.01"}
            ),
            "shipped_quantity": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "notes": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
        }


# ---------------------------------------------------------------------------
# Inline Formsets (matching admin pattern for frontend)
# ---------------------------------------------------------------------------

PurchaseOrderItemFormSet = inlineformset_factory(
    PurchaseOrder,
    PurchaseOrderItem,
    form=PurchaseOrderItemForm,
    extra=3,
    can_delete=True,
)

SalesOrderItemFormSet = inlineformset_factory(
    SalesOrder,
    SalesOrderItem,
    form=SalesOrderItemForm,
    extra=3,
    can_delete=True,
)
