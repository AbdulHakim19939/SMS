"""
Order URL patterns.
"""

from django.urls import path

from orders import views

app_name = "orders"

urlpatterns = [
    # Customer URLs
    path("customers/", views.CustomerListView.as_view(), name="customer_list"),
    path(
        "customers/create/",
        views.CustomerCreateView.as_view(),
        name="customer_create",
    ),
    path(
        "customers/<int:pk>/",
        views.CustomerDetailView.as_view(),
        name="customer_detail",
    ),
    path(
        "customers/<int:pk>/edit/",
        views.CustomerUpdateView.as_view(),
        name="customer_update",
    ),
    # Purchase Order URLs
    path(
        "purchase-orders/",
        views.PurchaseOrderListView.as_view(),
        name="purchase_order_list",
    ),
    path(
        "purchase-orders/create/",
        views.PurchaseOrderCreateView.as_view(),
        name="purchase_order_create",
    ),
    path(
        "purchase-orders/<int:pk>/",
        views.PurchaseOrderDetailView.as_view(),
        name="purchase_order_detail",
    ),
    path(
        "purchase-orders/<int:pk>/edit/",
        views.PurchaseOrderUpdateView.as_view(),
        name="purchase_order_update",
    ),
    path(
        "purchase-orders/<int:pk>/delete/",
        views.PurchaseOrderDeleteView.as_view(),
        name="purchase_order_delete",
    ),
    # Sales Order URLs
    path(
        "sales-orders/",
        views.SalesOrderListView.as_view(),
        name="sales_order_list",
    ),
    path(
        "sales-orders/create/",
        views.SalesOrderCreateView.as_view(),
        name="sales_order_create",
    ),
    path(
        "sales-orders/<int:pk>/",
        views.SalesOrderDetailView.as_view(),
        name="sales_order_detail",
    ),
    path(
        "sales-orders/<int:pk>/edit/",
        views.SalesOrderUpdateView.as_view(),
        name="sales_order_update",
    ),
    path(
        "sales-orders/<int:pk>/delete/",
        views.SalesOrderDeleteView.as_view(),
        name="sales_order_delete",
    ),
]
