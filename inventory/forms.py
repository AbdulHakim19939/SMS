"""
Inventory forms for frontend views.
"""

from django import forms

from inventory.models import Stock, StockMovement, Warehouse


class WarehouseForm(forms.ModelForm):
    """Form for creating and updating warehouses."""

    class Meta:
        model = Warehouse
        fields = ["name", "code", "location", "phone", "email", "manager", "capacity", "is_active"]
        widgets = {
            "name": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "code": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "location": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "phone": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "manager": forms.TextInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
            "capacity": forms.NumberInput(
                attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
            ),
        }


class StockAdjustmentForm(forms.Form):
    """Form for adjusting stock quantities."""

    product = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    warehouse = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    movement_type = forms.ChoiceField(
        choices=StockMovement.MOVEMENT_TYPES,
        widget=forms.Select(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    reference = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from products.models import Product

        self.fields["product"].queryset = Product.objects.filter(is_active=True)
        self.fields["warehouse"].queryset = Warehouse.objects.filter(is_active=True)


class StockTransferForm(forms.Form):
    """Form for transferring stock between warehouses."""

    product = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    source_warehouse = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    destination_warehouse = forms.ModelChoiceField(
        queryset=None,
        widget=forms.Select(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    quantity = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent"}
        ),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={"class": "w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-purple-500 focus:border-transparent", "rows": 3}
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from products.models import Product

        self.fields["product"].queryset = Product.objects.filter(is_active=True)
        self.fields["source_warehouse"].queryset = Warehouse.objects.filter(is_active=True)
        self.fields["destination_warehouse"].queryset = Warehouse.objects.filter(is_active=True)

    def clean(self):
        cleaned_data = super().clean()
        source = cleaned_data.get("source_warehouse")
        destination = cleaned_data.get("destination_warehouse")
        if source and destination and source == destination:
            raise forms.ValidationError("Source and destination warehouses must be different.")
        return cleaned_data
