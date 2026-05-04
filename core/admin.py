"""
Core admin - custom Unfold admin site configuration.
"""

from django.contrib.admin import AdminSite
from unfold.admin import ModelAdmin


class StockAdminSite(ModelAdmin):
    """Base admin class with common configurations."""
    list_per_page = 25
    save_on_top = True
