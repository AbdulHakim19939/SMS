"""
Supplier admin - Unfold admin with inline contacts.
"""

from django.contrib import admin

from unfold.admin import ModelAdmin, TabularInline

from import_export.admin import ImportExportModelAdmin

from suppliers.models import Supplier, SupplierContact
from suppliers.resources import SupplierResource


class SupplierContactInline(TabularInline):
    """Inline admin for supplier contacts."""

    model = SupplierContact
    extra = 1
    fields = ("name", "title", "email", "phone", "is_primary")


@admin.register(Supplier)
class SupplierAdmin(ImportExportModelAdmin, ModelAdmin):
    """Admin configuration for suppliers with inline contacts."""

    resource_class = SupplierResource

    list_display = (
        "name",
        "code",
        "email",
        "phone",
        "city",
        "country",
        "payment_terms",
        "lead_time_days",
        "rating",
        "is_active",
    )
    list_display_links = ("name", "code")
    list_filter = ("is_active", "country", "payment_terms")
    search_fields = ("name", "code", "email", "phone", "city")
    readonly_fields = ("created_at", "updated_at")
    inlines = [SupplierContactInline]

    fieldsets = (
        (
            "Supplier Information",
            {
                "fields": ("name", "code", "tax_id", "website"),
            },
        ),
        (
            "Contact Details",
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
            "Business Terms",
            {
                "fields": ("payment_terms", "lead_time_days", "rating"),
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
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )


@admin.register(SupplierContact)
class SupplierContactAdmin(ModelAdmin):
    """Admin for standalone contact management."""

    list_display = ("name", "supplier", "title", "email", "phone", "is_primary")
    list_filter = ("is_primary", "supplier")
    search_fields = ("name", "supplier__name", "email")
    list_select_related = ("supplier",)
