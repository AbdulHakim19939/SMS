"""
Order admin - Unfold admin with inline forms (central design pattern).
"""

from django.contrib import admin

from unfold.admin import ModelAdmin, TabularInline

from import_export.admin import ImportExportModelAdmin

from orders.models import (
    Customer,
    PurchaseOrder,
    PurchaseOrderItem,
    SalesOrder,
    SalesOrderItem,
)
from orders.resources import PurchaseOrderResource, SalesOrderResource, CustomerResource


# ---------------------------------------------------------------------------
# Purchase Order Inline (CENTRAL DESIGN PATTERN)
# ---------------------------------------------------------------------------


class PurchaseOrderItemInline(TabularInline):
    """
    Central inline form for purchase order items.
    This is the key design pattern: one page for full order + products.
    Eliminates fragmented workflows and speeds up stock entry.
    """

    model = PurchaseOrderItem
    extra = 3
    fields = ("product", "quantity", "price", "received_quantity", "line_total_display", "notes")
    readonly_fields = ("line_total_display",)
    autocomplete_fields = ("product",)

    def line_total_display(self, obj):
        if obj.pk:
            return f"${obj.line_total:,.2f}"
        return "-"

    line_total_display.short_description = "Line Total"


# ---------------------------------------------------------------------------
# Sales Order Inline
# ---------------------------------------------------------------------------


class SalesOrderItemInline(TabularInline):
    """
    Inline form for sales order items.
    Same centralized pattern as purchase orders.
    """

    model = SalesOrderItem
    extra = 3
    fields = ("product", "quantity", "price", "shipped_quantity", "line_total_display", "notes")
    readonly_fields = ("line_total_display",)
    autocomplete_fields = ("product",)

    def line_total_display(self, obj):
        if obj.pk:
            return f"${obj.line_total:,.2f}"
        return "-"

    line_total_display.short_description = "Line Total"


# ---------------------------------------------------------------------------
# Purchase Order Admin
# ---------------------------------------------------------------------------


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(ImportExportModelAdmin, ModelAdmin):
    """
    Admin for purchase orders with inline product lines.
    Design: Order → Inline Items → Automatic Stock Update
    """

    resource_class = PurchaseOrderResource

    list_display = (
        "order_number",
        "supplier",
        "warehouse",
        "status",
        "order_date",
        "expected_delivery_date",
        "total_amount",
        "item_count_display",
    )
    list_display_links = ("order_number",)
    list_filter = ("status", "warehouse", "supplier", "order_date")
    search_fields = ("order_number", "supplier__name", "notes")
    readonly_fields = ("total_amount", "created_at", "updated_at", "item_count_display")
    date_hierarchy = "order_date"
    inlines = [PurchaseOrderItemInline]
    list_select_related = ("supplier", "warehouse")
    save_on_top = True

    fieldsets = (
        (
            "Order Information",
            {
                "fields": ("order_number", "supplier", "warehouse", "status"),
            },
        ),
        (
            "Dates",
            {
                "fields": ("order_date", "expected_delivery_date", "received_date"),
            },
        ),
        (
            "Financials",
            {
                "fields": ("total_amount",),
            },
        ),
        (
            "Notes & Meta",
            {
                "fields": ("notes", "created_by", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    def item_count_display(self, obj):
        return obj.item_count

    item_count_display.short_description = "Items"

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        """Save inline items and recalculate total."""
        instances = formset.save(commit=False)
        for instance in instances:
            if not instance.pk:
                pass  # New item
            instance.save()
        formset.save_m2m()
        form.instance.calculate_total()


# ---------------------------------------------------------------------------
# Sales Order Admin
# ---------------------------------------------------------------------------


@admin.register(SalesOrder)
class SalesOrderAdmin(ImportExportModelAdmin, ModelAdmin):
    """
    Admin for sales orders with inline product lines.
    Same centralized pattern as purchase orders.
    """

    resource_class = SalesOrderResource

    list_display = (
        "order_number",
        "customer",
        "warehouse",
        "status",
        "order_date",
        "total_amount",
        "item_count_display",
    )
    list_display_links = ("order_number",)
    list_filter = ("status", "warehouse", "customer", "order_date")
    search_fields = ("order_number", "customer__name", "notes")
    readonly_fields = ("total_amount", "created_at", "updated_at", "item_count_display")
    date_hierarchy = "order_date"
    inlines = [SalesOrderItemInline]
    list_select_related = ("customer", "warehouse")
    save_on_top = True

    fieldsets = (
        (
            "Order Information",
            {
                "fields": ("order_number", "customer", "warehouse", "status"),
            },
        ),
        (
            "Dates",
            {
                "fields": ("order_date", "shipping_date", "delivery_date"),
            },
        ),
        (
            "Shipping",
            {
                "fields": ("shipping_address",),
            },
        ),
        (
            "Financials",
            {
                "fields": ("total_amount",),
            },
        ),
        (
            "Notes & Meta",
            {
                "fields": ("notes", "created_by", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    def item_count_display(self, obj):
        return obj.item_count

    item_count_display.short_description = "Items"

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for instance in instances:
            instance.save()
        formset.save_m2m()
        form.instance.calculate_total()


# ---------------------------------------------------------------------------
# Customer Admin
# ---------------------------------------------------------------------------


@admin.register(Customer)
class CustomerAdmin(ImportExportModelAdmin, ModelAdmin):
    """Admin for customer management."""

    resource_class = CustomerResource

    list_display = (
        "name",
        "code",
        "email",
        "phone",
        "city",
        "country",
        "total_orders_display",
        "total_value_display",
        "is_active",
    )
    list_display_links = ("name", "code")
    list_filter = ("is_active", "country")
    search_fields = ("name", "code", "email", "phone")
    readonly_fields = ("created_at", "updated_at", "total_orders_display", "total_value_display")

    fieldsets = (
        (
            "Customer Information",
            {
                "fields": ("name", "code"),
            },
        ),
        (
            "Contact",
            {
                "fields": ("email", "phone"),
            },
        ),
        (
            "Address",
            {
                "fields": ("address", "city", "state", "country", "postal_code"),
            },
        ),
        (
            "Notes",
            {
                "fields": ("notes",),
                "classes": ("collapse",),
            },
        ),
        (
            "Status",
            {
                "fields": ("is_active",),
            },
        ),
        (
            "Statistics",
            {
                "fields": ("total_orders_display", "total_value_display", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    def total_orders_display(self, obj):
        return obj.total_orders

    total_orders_display.short_description = "Orders"

    def total_value_display(self, obj):
        return f"${obj.total_order_value:,.2f}"

    total_value_display.short_description = "Total Value"


# ---------------------------------------------------------------------------
# Standalone Item Admins (for direct item management)
# ---------------------------------------------------------------------------


@admin.register(PurchaseOrderItem)
class PurchaseOrderItemAdmin(ModelAdmin):
    """Admin for managing purchase order items directly."""

    list_display = ("order", "product", "quantity", "price", "line_total_display", "received_quantity")
    list_select_related = ("order", "product")
    list_filter = ("order__status",)
    search_fields = ("order__order_number", "product__name", "product__sku")
    readonly_fields = ("line_total_display",)

    def line_total_display(self, obj):
        return f"${obj.line_total:,.2f}"

    line_total_display.short_description = "Line Total"


@admin.register(SalesOrderItem)
class SalesOrderItemAdmin(ModelAdmin):
    """Admin for managing sales order items directly."""

    list_display = ("order", "product", "quantity", "price", "line_total_display", "shipped_quantity")
    list_select_related = ("order", "product")
    list_filter = ("order__status",)
    search_fields = ("order__order_number", "product__name", "product__sku")
    readonly_fields = ("line_total_display",)

    def line_total_display(self, obj):
        return f"${obj.line_total:,.2f}"

    line_total_display.short_description = "Line Total"
