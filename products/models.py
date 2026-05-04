"""
Product models - Category and Product with full stock tracking support.
"""

from django.db import models
from django.urls import reverse

from core.models import SoftDeleteModel, TimeStampedModel


class Category(TimeStampedModel, SoftDeleteModel):
    """Product category for organizing inventory."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, default="")
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="children",
    )

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("products:category_detail", kwargs={"pk": self.pk})

    @property
    def product_count(self):
        return self.products.filter(is_active=True).count()


class Product(TimeStampedModel, SoftDeleteModel):
    """Product catalog item with SKU and pricing."""

    UNIT_CHOICES = [
        ("piece", "Piece"),
        ("kg", "Kilogram"),
        ("liter", "Liter"),
        ("meter", "Meter"),
        ("box", "Box"),
        ("pack", "Pack"),
        ("dozen", "Dozen"),
        ("set", "Set"),
    ]

    name = models.CharField(max_length=255)
    sku = models.CharField(max_length=100, unique=True, db_index=True)
    barcode = models.CharField(max_length=100, blank=True, default="")
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name="products",
    )
    description = models.TextField(blank=True, default="")
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unit = models.CharField(max_length=20, choices=UNIT_CHOICES, default="piece")
    reorder_level = models.PositiveIntegerField(
        default=10,
        help_text="Minimum stock level before reorder alert triggers.",
    )
    image = models.ImageField(upload_to="products/", blank=True, null=True)

    class Meta:
        verbose_name = "Product"
        verbose_name_plural = "Products"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["name"]),
            models.Index(fields=["category"]),
        ]
        permissions = [
            ("can_view_reports", "Can view product reports"),
            ("can_export_data", "Can export product data"),
        ]

    def __str__(self):
        return f"{self.name} ({self.sku})"

    def get_absolute_url(self):
        return reverse("products:product_detail", kwargs={"pk": self.pk})

    @property
    def profit_margin(self):
        """Calculate the profit margin percentage."""
        if self.unit_price and self.cost_price and self.unit_price > 0:
            return round(
                ((self.unit_price - self.cost_price) / self.unit_price) * 100, 2
            )
        return 0

    @property
    def total_stock(self):
        """Total stock quantity across all warehouses."""
        return sum(
            stock.quantity for stock in self.stock_entries.filter(is_active=True)
        )

    @property
    def is_low_stock(self):
        """Check if the product is below reorder level."""
        return self.total_stock <= self.reorder_level
