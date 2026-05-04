"""
Import/Export resources for inventory models.
"""

from import_export import resources
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget

from inventory.models import Stock, StockMovement, Warehouse
from products.models import Product


class WarehouseResource(resources.ModelResource):
    """Resource for importing/exporting warehouses."""

    class Meta:
        model = Warehouse
        import_id_fields = ("code",)
        fields = ("id", "name", "code", "location", "phone", "email", "manager", "capacity", "is_active")


class StockResource(resources.ModelResource):
    """Resource for importing/exporting stock levels."""

    product_sku = Field(
        column_name="product_sku",
        attribute="product",
        widget=ForeignKeyWidget(Product, field="sku"),
    )
    warehouse_code = Field(
        column_name="warehouse_code",
        attribute="warehouse",
        widget=ForeignKeyWidget(Warehouse, field="code"),
    )

    class Meta:
        model = Stock
        import_id_fields = ("product_sku", "warehouse_code")
        fields = ("id", "product_sku", "warehouse_code", "quantity", "reserved_quantity", "is_active")
        export_order = ("id", "product_sku", "warehouse_code", "quantity", "reserved_quantity", "is_active")

    def dehydrate_product_sku(self, stock):
        return stock.product.sku

    def dehydrate_warehouse_code(self, stock):
        return stock.warehouse.code
