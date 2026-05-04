"""
Core views - Dashboard and shared views.
"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, F, Sum
from django.db.models.functions import Coalesce
from django.views.generic import TemplateView

from inventory.models import Stock, StockMovement
from orders.models import PurchaseOrder, SalesOrder
from products.models import Category, Product
from suppliers.models import Supplier


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Product stats
        context["total_products"] = Product.objects.count()
        context["total_categories"] = Category.objects.count()

        # Inventory stats
        context["total_stock_value"] = (
            Stock.objects.annotate(
                line_value=F("quantity") * F("product__unit_price")
            ).aggregate(total=Coalesce(Sum("line_value"), 0))["total"]
        )
        context["total_stock_units"] = Stock.objects.aggregate(
            total=Coalesce(Sum("quantity"), 0)
        )["total"]
        context["low_stock_items"] = Stock.objects.filter(
            quantity__lte=F("product__reorder_level")
        ).select_related("product", "warehouse")

        # Order stats
        context["pending_purchase_orders"] = PurchaseOrder.objects.filter(
            status="pending"
        ).count()
        context["pending_sales_orders"] = SalesOrder.objects.filter(
            status="pending"
        ).count()

        # Supplier stats
        context["total_suppliers"] = Supplier.objects.filter(is_active=True).count()

        # Recent movements
        context["recent_movements"] = StockMovement.objects.select_related(
            "product", "warehouse"
        ).order_by("-created_at")[:10]

        # Recent orders
        context["recent_purchase_orders"] = PurchaseOrder.objects.select_related(
            "supplier"
        ).order_by("-created_at")[:5]
        context["recent_sales_orders"] = SalesOrder.objects.select_related(
            "customer"
        ).order_by("-created_at")[:5]

        return context
