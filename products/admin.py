"""
Product admin - Unfold admin with import/export and rich configuration.
"""

from django.contrib import admin

from unfold.admin import ModelAdmin, TabularInline

from import_export.admin import ImportExportModelAdmin

from products.models import Category, Product
from products.resources import ProductResource, CategoryResource


# ---------------------------------------------------------------------------
# Category Admin
# ---------------------------------------------------------------------------


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin, ModelAdmin):
    """Admin configuration for product categories."""

    resource_class = CategoryResource

    list_display = (
        "name",
        "parent",
        "product_count",
        "is_active",
        "created_at",
    )
    list_display_links = ("name",)
    list_filter = ("is_active", "parent", "created_at")
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")
    prepopulated_fields = {}

    fieldsets = (
        (
            "Category Information",
            {
                "fields": ("name", "parent", "description"),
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

    def product_count(self, obj):
        return obj.product_count

    product_count.short_description = "Products"


# ---------------------------------------------------------------------------
# Product Admin
# ---------------------------------------------------------------------------


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin, ModelAdmin):
    """Admin configuration for products with import/export support."""

    resource_class = ProductResource

    list_display = (
        "name",
        "sku",
        "barcode",
        "category",
        "unit_price",
        "cost_price",
        "profit_margin",
        "reorder_level",
        "total_stock_display",
        "is_active",
    )
    list_display_links = ("name", "sku")
    list_filter = (
        "category",
        "unit",
        "is_active",
        "created_at",
    )
    search_fields = ("name", "sku", "barcode", "description")
    readonly_fields = (
        "created_at",
        "updated_at",
        "profit_margin",
        "total_stock_display",
    )
    list_select_related = ("category",)
    list_per_page = 25
    save_on_top = True
    date_hierarchy = "created_at"

    fieldsets = (
        (
            "Product Information",
            {
                "fields": ("name", "sku", "barcode", "category", "description"),
            },
        ),
        (
            "Pricing",
            {
                "fields": ("unit_price", "cost_price", "profit_margin"),
            },
        ),
        (
            "Inventory Settings",
            {
                "fields": ("unit", "reorder_level"),
            },
        ),
        (
            "Media",
            {
                "fields": ("image",),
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
                "fields": ("created_at", "updated_at", "total_stock_display"),
                "classes": ("collapse",),
            },
        ),
    )

    def total_stock_display(self, obj):
        total = obj.total_stock
        if obj.is_low_stock:
            return f"⚠ {total} (Low Stock)"
        return str(total)

    total_stock_display.short_description = "Total Stock"
