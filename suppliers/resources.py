"""
Import/Export resources for supplier models.
"""

from import_export import resources

from suppliers.models import Supplier


class SupplierResource(resources.ModelResource):
    """Resource for importing/exporting suppliers."""

    class Meta:
        model = Supplier
        import_id_fields = ("code",)
        fields = (
            "id",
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
            "is_active",
        )
