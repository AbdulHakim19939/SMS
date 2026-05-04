"""
Import/Export resources for Product and Category models.
"""

from import_export import fields, resources, widgets
from import_export.fields import Field

from products.models import Category, Product


class CategoryResource(resources.ModelResource):
    """Resource for importing/exporting product categories."""

    parent_name = Field(
        column_name="parent_category",
        attribute="parent",
        widget=widgets.ForeignKeyWidget(Category, field="name"),
    )

    class Meta:
        model = Category
        import_id_fields = ("name",)
        fields = ("id", "name", "description", "parent_name", "is_active")
        export_order = ("id", "name", "description", "parent_name", "is_active")

    def dehydrate_parent_name(self, category):
        return category.parent.name if category.parent else ""


class ProductResource(resources.ModelResource):
    """Resource for importing/exporting products with category lookup."""

    category_name = Field(
        column_name="category",
        attribute="category",
        widget=widgets.ForeignKeyWidget(Category, field="name"),
    )

    class Meta:
        model = Product
        import_id_fields = ("sku",)
        fields = (
            "id",
            "name",
            "sku",
            "barcode",
            "category_name",
            "description",
            "unit_price",
            "cost_price",
            "unit",
            "reorder_level",
            "is_active",
        )
        export_order = (
            "id",
            "name",
            "sku",
            "barcode",
            "category_name",
            "description",
            "unit_price",
            "cost_price",
            "unit",
            "reorder_level",
            "is_active",
        )

    def dehydrate_category_name(self, product):
        return product.category.name if product.category else ""

    def before_import_row(self, row, **kwargs):
        """Auto-create category if it doesn't exist during import."""
        category_name = row.get("category")
        if category_name:
            Category.objects.get_or_create(name=category_name)
