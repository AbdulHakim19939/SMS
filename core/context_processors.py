"""
Context processors for template context injection.
"""

from django.db.models import Count, F, Sum
from django.db.models.functions import Coalesce

from inventory.models import Stock
from products.models import Product


def dashboard_stats(request):
    """Add dashboard statistics to all template contexts."""
    context = {
        "global_product_count": Product.objects.count(),
        "global_low_stock_count": Stock.objects.filter(
            quantity__lte=F("product__reorder_level")
        ).count(),
    }
    return context
