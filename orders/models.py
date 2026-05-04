"""
Order models - PurchaseOrder, PurchaseOrderItem, SalesOrder, SalesOrderItem, Customer.
"""

from django.db import models
from django.urls import reverse

from core.models import SoftDeleteModel, TimeStampedModel


# ---------------------------------------------------------------------------
# Customer Model
# ---------------------------------------------------------------------------


class Customer(TimeStampedModel, SoftDeleteModel):
    """Customer for sales orders."""

    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, unique=True, db_index=True)
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    state = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Customer"
        verbose_name_plural = "Customers"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_absolute_url(self):
        return reverse("orders:customer_detail", kwargs={"pk": self.pk})

    @property
    def total_orders(self):
        return self.sales_orders.count()

    @property
    def total_order_value(self):
        from django.db.models import Sum

        return self.sales_orders.aggregate(total=Sum("total_amount"))["total"] or 0


# ---------------------------------------------------------------------------
# Purchase Order
# ---------------------------------------------------------------------------


class PurchaseOrder(TimeStampedModel):
    """Purchase order from a supplier for restocking inventory."""

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("pending", "Pending Approval"),
        ("approved", "Approved"),
        ("ordered", "Ordered"),
        ("received", "Received"),
        ("cancelled", "Cancelled"),
    ]

    order_number = models.CharField(max_length=50, unique=True, db_index=True)
    supplier = models.ForeignKey(
        "suppliers.Supplier",
        on_delete=models.CASCADE,
        related_name="purchase_orders",
    )
    warehouse = models.ForeignKey(
        "inventory.Warehouse",
        on_delete=models.CASCADE,
        related_name="purchase_orders",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
        db_index=True,
    )
    order_date = models.DateField()
    expected_delivery_date = models.DateField(null=True, blank=True)
    received_date = models.DateField(null=True, blank=True)
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    notes = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_purchase_orders",
    )

    class Meta:
        verbose_name = "Purchase Order"
        verbose_name_plural = "Purchase Orders"
        ordering = ["-order_date", "-order_number"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["-order_date"]),
            models.Index(fields=["order_number"]),
        ]
        permissions = [
            ("can_approve_purchase", "Can approve purchase orders"),
            ("can_cancel_purchase", "Can cancel purchase orders"),
        ]

    def __str__(self):
        return f"PO-{self.order_number}"

    def get_absolute_url(self):
        return reverse("orders:purchase_order_detail", kwargs={"pk": self.pk})

    @property
    def item_count(self):
        return self.items.count()

    def calculate_total(self):
        """Recalculate total from items."""
        from django.db.models import Sum, F

        total = self.items.aggregate(
            total=Sum(F("quantity") * F("price"))
        )["total"]
        self.total_amount = total or 0
        self.save(update_fields=["total_amount"])
        return self.total_amount


class PurchaseOrderItem(TimeStampedModel):
    """Line item in a purchase order - the central inline model."""

    order = models.ForeignKey(
        PurchaseOrder,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        "products.Product",
        on_delete=models.CASCADE,
        related_name="purchase_order_items",
    )
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    received_quantity = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Purchase Order Item"
        verbose_name_plural = "Purchase Order Items"
        ordering = ["id"]

    def __str__(self):
        return f"{self.order.order_number}: {self.product.sku} x{self.quantity}"

    @property
    def line_total(self):
        return self.quantity * self.price

    @property
    def is_fully_received(self):
        return self.received_quantity >= self.quantity


# ---------------------------------------------------------------------------
# Sales Order
# ---------------------------------------------------------------------------


class SalesOrder(TimeStampedModel):
    """Sales order to a customer."""

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    order_number = models.CharField(max_length=50, unique=True, db_index=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="sales_orders",
    )
    warehouse = models.ForeignKey(
        "inventory.Warehouse",
        on_delete=models.CASCADE,
        related_name="sales_orders",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="draft",
        db_index=True,
    )
    order_date = models.DateField()
    shipping_date = models.DateField(null=True, blank=True)
    delivery_date = models.DateField(null=True, blank=True)
    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    shipping_address = models.TextField(blank=True, default="")
    notes = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_sales_orders",
    )

    class Meta:
        verbose_name = "Sales Order"
        verbose_name_plural = "Sales Orders"
        ordering = ["-order_date", "-order_number"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["-order_date"]),
        ]
        permissions = [
            ("can_approve_sales", "Can approve sales orders"),
            ("can_cancel_sales", "Can cancel sales orders"),
        ]

    def __str__(self):
        return f"SO-{self.order_number}"

    def get_absolute_url(self):
        return reverse("orders:sales_order_detail", kwargs={"pk": self.pk})

    @property
    def item_count(self):
        return self.items.count()

    def calculate_total(self):
        """Recalculate total from items."""
        from django.db.models import Sum, F

        total = self.items.aggregate(
            total=Sum(F("quantity") * F("price"))
        )["total"]
        self.total_amount = total or 0
        self.save(update_fields=["total_amount"])
        return self.total_amount


class SalesOrderItem(TimeStampedModel):
    """Line item in a sales order."""

    order = models.ForeignKey(
        SalesOrder,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        "products.Product",
        on_delete=models.CASCADE,
        related_name="sales_order_items",
    )
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    shipped_quantity = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Sales Order Item"
        verbose_name_plural = "Sales Order Items"
        ordering = ["id"]

    def __str__(self):
        return f"{self.order.order_number}: {self.product.sku} x{self.quantity}"

    @property
    def line_total(self):
        return self.quantity * self.price

    @property
    def is_fully_shipped(self):
        return self.shipped_quantity >= self.quantity
