"""
Supplier models - Supplier and SupplierContact.
"""

from django.db import models
from django.urls import reverse

from core.models import SoftDeleteModel, TimeStampedModel


class Supplier(TimeStampedModel, SoftDeleteModel):
    """Supplier or vendor information."""

    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, unique=True, db_index=True)
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    state = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    website = models.URLField(blank=True, default="")
    tax_id = models.CharField(max_length=50, blank=True, default="")
    payment_terms = models.CharField(
        max_length=100,
        blank=True,
        default="Net 30",
        help_text="Payment terms (e.g., Net 30, Net 60, COD).",
    )
    lead_time_days = models.PositiveIntegerField(
        default=7,
        help_text="Average lead time in days for deliveries.",
    )
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0,
        help_text="Supplier rating from 0 to 5.",
    )
    notes = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_absolute_url(self):
        return reverse("suppliers:supplier_detail", kwargs={"pk": self.pk})

    @property
    def total_orders(self):
        return self.purchase_orders.count()

    @property
    def total_order_value(self):
        from django.db.models import Sum

        return self.purchase_orders.aggregate(
            total=Sum("total_amount")
        )["total"] or 0


class SupplierContact(TimeStampedModel):
    """Contact person for a supplier."""

    supplier = models.ForeignKey(
        Supplier,
        on_delete=models.CASCADE,
        related_name="contacts",
    )
    name = models.CharField(max_length=255)
    title = models.CharField(max_length=100, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    is_primary = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Supplier Contact"
        verbose_name_plural = "Supplier Contacts"
        ordering = ["-is_primary", "name"]

    def __str__(self):
        return f"{self.name} ({self.supplier.name})"
