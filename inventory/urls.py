"""
Inventory URL patterns.
"""

from django.urls import path

from inventory import views

app_name = "inventory"

urlpatterns = [
    # Warehouse URLs
    path("warehouses/", views.WarehouseListView.as_view(), name="warehouse_list"),
    path(
        "warehouses/create/",
        views.WarehouseCreateView.as_view(),
        name="warehouse_create",
    ),
    path(
        "warehouses/<int:pk>/",
        views.WarehouseDetailView.as_view(),
        name="warehouse_detail",
    ),
    path(
        "warehouses/<int:pk>/edit/",
        views.WarehouseUpdateView.as_view(),
        name="warehouse_update",
    ),
    path(
        "warehouses/<int:pk>/delete/",
        views.WarehouseDeleteView.as_view(),
        name="warehouse_delete",
    ),
    # Stock URLs
    path("stock/", views.StockListView.as_view(), name="stock_list"),
    path(
        "stock/adjust/",
        views.StockAdjustmentView.as_view(),
        name="stock_adjust",
    ),
    path(
        "stock/transfer/",
        views.StockTransferView.as_view(),
        name="stock_transfer",
    ),
    # Movement URLs
    path(
        "movements/",
        views.StockMovementListView.as_view(),
        name="movement_list",
    ),
]
