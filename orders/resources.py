"""
Import/Export resources for order models.
"""

from import_export import resources
from import_export.fields import Field
from import_export.widgets import ForeignKeyWidget

from inventory.models import Warehouse
from orders.models import (
    Customer,
    PurchaseOrder,
    PurchaseOrderItem,
    SalesOrder,
    SalesOrderItem,
)
from products.models import Product
from suppliers.models import Supplier


class CustomerResource(resources.ModelResource):
    """Resource for importing/exporting customers."""

    class Meta:
        model = Customer
        import_id_fields = ("code",)
        fields = (
            "id",
            "name",
            "code",
            "email",
            "phone",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
            "is_active",
        )


class PurchaseOrderResource(resources.ModelResource):
    """Resource for importing/exporting purchase orders."""

    supplier_code = Field(
        column_name="supplier_code",
        attribute="supplier",
        widget=ForeignKeyWidget(Supplier, field="code"),
    )
    warehouse_code = Field(
        column_name="warehouse_code",
        attribute="warehouse",
        widget=ForeignKeyWidget(Warehouse, field="code"),
    )

    class Meta:
        model = PurchaseOrder
        import_id_fields = ("order_number",)
        fields = (
            "id",
            "order_number",
            "supplier_code",
            "warehouse_code",
            "status",
            "order_date",
            "expected_delivery_date",
            "received_date",
            "total_amount",
            "notes",
        )
        export_order = (
            "id",
            "order_number",
            "supplier_code",
            "warehouse_code",
            "status",
            "order_date",
            "expected_delivery_date",
            "received_date",
            "total_amount",
            "notes",
        )


class SalesOrderResource(resources.ModelResource):
    """Resource for importing/exporting sales orders."""

    customer_code = Field(
        column_name="customer_code",
        attribute="customer",
        widget=ForeignKeyWidget(Customer, field="code"),
    )
    warehouse_code = Field(
        column_name="warehouse_code",
        attribute="warehouse",
        widget=ForeignKeyWidget(Warehouse, field="code"),
    )

    class Meta:
        model = SalesOrder
        import_id_fields = ("order_number",)
        fields = (
            "id",
            "order_number",
            "customer_code",
            "warehouse_code",
            "status",
            "order_date",
            "shipping_date",
            "delivery_date",
            "total_amount",
            "shipping_address",
            "notes",
        )
