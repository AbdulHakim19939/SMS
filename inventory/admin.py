"""
Inventory admin - Unfold admin for Warehouse, Stock, and StockMovement.
"""

from django.contrib import admin

from unfold.admin import ModelAdmin, TabularInline

from import_export.admin import ImportExportModelAdmin

from inventory.models import Stock, StockMovement, Warehouse
from inventory.resources import StockResource, WarehouseResource


# ---------------------------------------------------------------------------
# Warehouse Admin
# ---------------------------------------------------------------------------


@admin.register(Warehouse)
class WarehouseAdmin(ImportExportModelAdmin, ModelAdmin):
    """Admin configuration for warehouses."""

    resource_class = WarehouseResource

    list_display = (
        "name",
        "code",
        "location",
        "manager",
        "current_stock_display",
        "utilization_display",
        "is_active",
    )
    list_display_links = ("name", "code")
    list_filter = ("is_active", "location")
    search_fields = ("name", "code", "location", "manager")
    readonly_fields = ("created_at", "updated_at", "current_stock_display", "utilization_display")

    fieldsets = (
        (
            "Warehouse Information",
            {
                "fields": ("name", "code", "location", "capacity"),
            },
        ),
        (
            "Contact",
            {
                "fields": ("phone", "email", "manager"),
            },
        ),
        (
            "Status",
            {
                "fields": ("is_active",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at", "current_stock_display", "utilization_display"),
                "classes": ("collapse",),
            },
        ),
    )

    def current_stock_display(self, obj):
        return f"{obj.current_stock_units} units"

    current_stock_display.short_description = "Current Stock"

    def utilization_display(self, obj):
        pct = obj.utilization_percentage
        if pct > 80:
            return f"⚠ {pct}%"
        return f"{pct}%"

    utilization_display.short_description = "Utilization"


# ---------------------------------------------------------------------------
# Stock Admin
# ---------------------------------------------------------------------------


@admin.register(Stock)
class StockAdmin(ImportExportModelAdmin, ModelAdmin):
    """Admin configuration for stock levels."""

    resource_class = StockResource

    list_display = (
        "product",
        "warehouse",
        "quantity",
        "reserved_quantity",
        "available_quantity_display",
        "is_low_stock_display",
        "is_active",
    )
    list_display_links = ("product",)
    list_filter = ("warehouse", "is_active", "product__category")
    search_fields = ("product__name", "product__sku", "warehouse__name")
    list_select_related = ("product", "warehouse")
    readonly_fields = (
        "available_quantity_display",
        "is_low_stock_display",
        "line_value_display",
        "created_at",
        "updated_at",
    )
    list_per_page = 25

    fieldsets = (
        (
            "Stock Entry",
            {
                "fields": ("product", "warehouse", "quantity", "reserved_quantity"),
            },
        ),
        (
            "Computed",
            {
                "fields": ("available_quantity_display", "is_low_stock_display", "line_value_display"),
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
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    def available_quantity_display(self, obj):
        return obj.available_quantity

    available_quantity_display.short_description = "Available"

    def is_low_stock_display(self, obj):
        if obj.is_low_stock:
            return "⚠ Low Stock"
        return "✓ OK"

    is_low_stock_display.short_description = "Stock Status"

    def line_value_display(self, obj):
        return f"${obj.line_value:,.2f}"

    line_value_display.short_description = "Stock Value"


# ---------------------------------------------------------------------------
# Stock Movement Admin
# ---------------------------------------------------------------------------


@admin.register(StockMovement)
class StockMovementAdmin(ModelAdmin):
    """Admin configuration for stock movements."""

    list_display = (
        "product",
        "warehouse",
        "movement_type",
        "quantity",
        "reference",
        "performed_by",
        "created_at",
    )
    list_display_links = ("product",)
    list_filter = ("movement_type", "warehouse", "created_at")
    search_fields = ("product__name", "product__sku", "reference")
    list_select_related = ("product", "warehouse", "performed_by")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    list_per_page = 30

    fieldsets = (
        (
            "Movement Details",
            {
                "fields": ("product", "warehouse", "movement_type", "quantity"),
            },
        ),
        (
            "Reference",
            {
                "fields": ("reference", "notes", "performed_by"),
            },
        ),
        (
            "Transfer",
            {
                "fields": ("destination_warehouse",),
                "classes": ("collapse",),
            },
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )
