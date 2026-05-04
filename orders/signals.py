"""
Order signals - Automatic stock updates when orders are processed.
"""

import logging

from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from inventory.models import Stock, StockMovement

from .models import PurchaseOrder, PurchaseOrderItem, SalesOrder, SalesOrderItem

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Purchase Order Signals - Stock IN
# ---------------------------------------------------------------------------


@receiver(post_save, sender=PurchaseOrderItem)
def update_stock_on_purchase_order_item_save(sender, instance, **kwargs):
    """
    Automatically update stock when a purchase order item is saved
    and the parent order has 'received' status.
    """
    order = instance.order

    # Only process if order is received
    if order.status != "received":
        return

    # Calculate the quantity to add (received minus already accounted for)
    quantity_to_add = instance.received_quantity

    if quantity_to_add <= 0:
        return

    with transaction.atomic():
        stock, created = Stock.objects.get_or_create(
            product=instance.product,
            warehouse=order.warehouse,
            defaults={"quantity": 0},
        )
        stock.quantity += quantity_to_add
        stock.save()

        # Record the movement
        StockMovement.objects.get_or_create(
            product=instance.product,
            warehouse=order.warehouse,
            movement_type="in",
            reference=f"PO-{order.order_number}",
            defaults={
                "quantity": quantity_to_add,
                "notes": f"Auto stock-in from Purchase Order {order.order_number}",
            },
        )

    logger.info(
        f"Stock updated: +{quantity_to_add} {instance.product.sku} "
        f"at {order.warehouse.code} from PO-{order.order_number}"
    )


@receiver(post_save, sender=PurchaseOrder)
def process_purchase_order_receipt(sender, instance, **kwargs):
    """
    When a purchase order status changes to 'received',
    process all items for stock update.
    """
    if instance.status != "received":
        return

    # Only process if this is a status change (not initial creation)
    if not instance.pk:
        return

    with transaction.atomic():
        for item in instance.items.all():
            # If received_quantity is 0, set it to ordered quantity
            if item.received_quantity == 0:
                item.received_quantity = item.quantity
                item.save(update_fields=["received_quantity"])

            # Ensure stock exists
            stock, created = Stock.objects.get_or_create(
                product=item.product,
                warehouse=instance.warehouse,
                defaults={"quantity": 0},
            )

            # Check if movement already recorded
            movement_exists = StockMovement.objects.filter(
                product=item.product,
                warehouse=instance.warehouse,
                reference=f"PO-{instance.order_number}",
            ).exists()

            if not movement_exists:
                stock.quantity += item.received_quantity
                stock.save()

                StockMovement.objects.create(
                    product=item.product,
                    warehouse=instance.warehouse,
                    movement_type="in",
                    quantity=item.received_quantity,
                    reference=f"PO-{instance.order_number}",
                    notes=f"Auto stock-in from Purchase Order {instance.order_number}",
                )

    logger.info(
        f"Purchase Order {instance.order_number} receipt processed - stock updated"
    )


# ---------------------------------------------------------------------------
# Sales Order Signals - Stock OUT
# ---------------------------------------------------------------------------


@receiver(post_save, sender=SalesOrderItem)
def reserve_stock_on_sales_order_item_save(sender, instance, **kwargs):
    """
    Reserve stock when a sales order item is created or updated
    and the parent order is confirmed.
    """
    order = instance.order

    if order.status not in ("confirmed", "shipped"):
        return

    with transaction.atomic():
        stock, created = Stock.objects.get_or_create(
            product=instance.product,
            warehouse=order.warehouse,
            defaults={"quantity": 0},
        )

        # Reserve the quantity
        reserved_needed = instance.quantity
        if stock.reserved_quantity < reserved_needed:
            stock.reserved_quantity = reserved_needed
            stock.save(update_fields=["reserved_quantity"])


@receiver(post_save, sender=SalesOrder)
def process_sales_order_shipment(sender, instance, **kwargs):
    """
    When a sales order status changes to 'shipped' or 'delivered',
    deduct stock and record movement.
    """
    if instance.status not in ("shipped", "delivered"):
        return

    if not instance.pk:
        return

    with transaction.atomic():
        for item in instance.items.all():
            # Check if movement already recorded
            movement_exists = StockMovement.objects.filter(
                product=item.product,
                warehouse=instance.warehouse,
                reference=f"SO-{instance.order_number}",
            ).exists()

            if not movement_exists:
                stock, created = Stock.objects.get_or_create(
                    product=item.product,
                    warehouse=instance.warehouse,
                    defaults={"quantity": 0},
                )

                quantity_to_deduct = item.quantity
                stock.quantity -= quantity_to_deduct
                stock.reserved_quantity = max(
                    0, stock.reserved_quantity - quantity_to_deduct
                )
                stock.save()

                item.shipped_quantity = quantity_to_deduct
                item.save(update_fields=["shipped_quantity"])

                StockMovement.objects.create(
                    product=item.product,
                    warehouse=instance.warehouse,
                    movement_type="out",
                    quantity=quantity_to_deduct,
                    reference=f"SO-{instance.order_number}",
                    notes=f"Auto stock-out from Sales Order {instance.order_number}",
                )

    logger.info(
        f"Sales Order {instance.order_number} shipment processed - stock updated"
    )


# ---------------------------------------------------------------------------
# Cleanup Signals
# ---------------------------------------------------------------------------


@receiver(post_delete, sender=PurchaseOrderItem)
def recalculate_purchase_order_total(sender, instance, **kwargs):
    """Recalculate order total when an item is deleted."""
    instance.order.calculate_total()


@receiver(post_delete, sender=SalesOrderItem)
def recalculate_sales_order_total(sender, instance, **kwargs):
    """Recalculate order total when an item is deleted."""
    instance.order.calculate_total()


# ---------------------------------------------------------------------------
# Auto-calculate totals on item save
# ---------------------------------------------------------------------------


@receiver(post_save, sender=PurchaseOrderItem)
def recalc_purchase_total_on_save(sender, instance, **kwargs):
    """Recalculate order total when an item is saved."""
    instance.order.calculate_total()


@receiver(post_save, sender=SalesOrderItem)
def recalc_sales_total_on_save(sender, instance, **kwargs):
    """Recalculate order total when an item is saved."""
    instance.order.calculate_total()
