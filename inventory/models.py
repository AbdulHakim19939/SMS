"""
Inventory models - Warehouse, Stock, and StockMovement.
"""

from django.db import models
from django.urls import reverse

from core.models import SoftDeleteModel, TimeStampedModel


class Warehouse(TimeStampedModel, SoftDeleteModel):
    """Warehouse or storage location."""

    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, unique=True, db_index=True)
    location = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    manager = models.CharField(max_length=255, blank=True, default="")
    capacity = models.PositiveIntegerField(
        default=0,
        help_text="Maximum storage capacity in units. 0 means unlimited.",
    )

    class Meta:
        verbose_name = "Warehouse"
        verbose_name_plural = "Warehouses"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_absolute_url(self):
        return reverse("inventory:warehouse_detail", kwargs={"pk": self.pk})

    @property
    def current_stock_units(self):
        return sum(item.quantity for item in self.stock_entries.filter(is_active=True))

    @property
    def utilization_percentage(self):
        if self.capacity and self.capacity > 0:
            return round((self.current_stock_units / self.capacity) * 100, 1)
        return 0


class Stock(TimeStampedModel, SoftDeleteModel):
    """Current stock level for a product in a specific warehouse."""

    product = models.ForeignKey(
        "products.Product",
        on_delete=models.CASCADE,
        related_name="stock_entries",
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name="stock_entries",
    )
    quantity = models.IntegerField(default=0)
    reserved_quantity = models.IntegerField(
        default=0,
        help_text="Quantity reserved for pending orders.",
    )

    class Meta:
        verbose_name = "Stock"
        verbose_name_plural = "Stock Levels"
        unique_together = ("product", "warehouse")
        ordering = ["product__name", "warehouse__name"]
        indexes = [
            models.Index(fields=["product", "warehouse"]),
        ]

    def __str__(self):
        return f"{self.product.sku} @ {self.warehouse.code}: {self.quantity}"

    @property
    def available_quantity(self):
        """Quantity available for new orders (total minus reserved)."""
        return self.quantity - self.reserved_quantity

    @property
    def is_low_stock(self):
        return self.quantity <= self.product.reorder_level

    @property
    def line_value(self):
        return self.quantity * self.product.unit_price


class StockMovement(TimeStampedModel):
    """Record of stock movement (in/out/transfer)."""

    MOVEMENT_TYPES = [
        ("in", "Stock In"),
        ("out", "Stock Out"),
        ("transfer", "Transfer"),
        ("adjustment", "Adjustment"),
        ("return", "Return"),
    ]

    product = models.ForeignKey(
        "products.Product",
        on_delete=models.CASCADE,
        related_name="movements",
    )
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name="movements",
    )
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()
    reference = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text="Reference number (e.g., PO-001, SO-005).",
    )
    notes = models.TextField(blank=True, default="")
    performed_by = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    # For transfers
    destination_warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="incoming_movements",
    )

    class Meta:
        verbose_name = "Stock Movement"
        verbose_name_plural = "Stock Movements"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["movement_type"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return f"{self.movement_type.upper()}: {self.product.sku} x{self.quantity}"

    @property
    def movement_type_display(self):
        return dict(self.MOVEMENT_TYPES).get(self.movement_type, self.movement_type)
