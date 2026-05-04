"""
Inventory views - Warehouse, Stock, and Movement views.
"""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    UpdateView,
)

from inventory.forms import StockAdjustmentForm, StockTransferForm, WarehouseForm
from inventory.models import Stock, StockMovement, Warehouse


# ---------------------------------------------------------------------------
# Warehouse Views
# ---------------------------------------------------------------------------


class WarehouseListView(LoginRequiredMixin, ListView):
    model = Warehouse
    template_name = "inventory/warehouse_list.html"
    context_object_name = "warehouses"

    def get_queryset(self):
        return Warehouse.objects.filter(is_active=True)


class WarehouseDetailView(LoginRequiredMixin, DetailView):
    model = Warehouse
    template_name = "inventory/warehouse_detail.html"
    context_object_name = "warehouse"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["stock_entries"] = self.object.stock_entries.filter(
            is_active=True
        ).select_related("product")
        context["recent_movements"] = self.object.movements.order_by("-created_at")[:10]
        return context


class WarehouseCreateView(LoginRequiredMixin, CreateView):
    model = Warehouse
    form_class = WarehouseForm
    template_name = "inventory/warehouse_form.html"
    success_url = reverse_lazy("inventory:warehouse_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add New Warehouse"
        context["submit_text"] = "Create Warehouse"
        return context


class WarehouseUpdateView(LoginRequiredMixin, UpdateView):
    model = Warehouse
    form_class = WarehouseForm
    template_name = "inventory/warehouse_form.html"
    success_url = reverse_lazy("inventory:warehouse_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Edit: {self.object.name}"
        context["submit_text"] = "Save Changes"
        return context


class WarehouseDeleteView(LoginRequiredMixin, DeleteView):
    model = Warehouse
    template_name = "inventory/warehouse_confirm_delete.html"
    success_url = reverse_lazy("inventory:warehouse_list")


# ---------------------------------------------------------------------------
# Stock Views
# ---------------------------------------------------------------------------


class StockListView(LoginRequiredMixin, ListView):
    model = Stock
    template_name = "inventory/stock_list.html"
    context_object_name = "stocks"
    paginate_by = 25

    def get_queryset(self):
        queryset = Stock.objects.select_related("product", "warehouse").filter(
            is_active=True
        )
        warehouse = self.request.GET.get("warehouse")
        low_stock = self.request.GET.get("low_stock")
        if warehouse:
            queryset = queryset.filter(warehouse_id=warehouse)
        if low_stock:
            from django.db.models import F

            queryset = queryset.filter(quantity__lte=F("product__reorder_level"))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["warehouses"] = Warehouse.objects.filter(is_active=True)
        context["selected_warehouse"] = self.request.GET.get("warehouse", "")
        context["low_stock_filter"] = self.request.GET.get("low_stock", "")
        return context


# ---------------------------------------------------------------------------
# Stock Movement Views
# ---------------------------------------------------------------------------


class StockMovementListView(LoginRequiredMixin, ListView):
    model = StockMovement
    template_name = "inventory/movement_list.html"
    context_object_name = "movements"
    paginate_by = 30

    def get_queryset(self):
        queryset = StockMovement.objects.select_related(
            "product", "warehouse", "performed_by"
        )
        movement_type = self.request.GET.get("type")
        if movement_type:
            queryset = queryset.filter(movement_type=movement_type)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["movement_types"] = StockMovement.MOVEMENT_TYPES
        context["selected_type"] = self.request.GET.get("type", "")
        return context


class StockAdjustmentView(LoginRequiredMixin, FormView):
    template_name = "inventory/stock_adjustment.html"
    form_class = StockAdjustmentForm
    success_url = reverse_lazy("inventory:stock_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Adjust Stock"
        return context

    def form_valid(self, form):
        product = form.cleaned_data["product"]
        warehouse = form.cleaned_data["warehouse"]
        movement_type = form.cleaned_data["movement_type"]
        quantity = form.cleaned_data["quantity"]
        reference = form.cleaned_data.get("reference", "")
        notes = form.cleaned_data.get("notes", "")

        with transaction.atomic():
            stock, created = Stock.objects.get_or_create(
                product=product,
                warehouse=warehouse,
                defaults={"quantity": 0},
            )

            if movement_type == "in":
                stock.quantity += quantity
            elif movement_type == "out":
                if stock.quantity < quantity:
                    messages.error(
                        self.request,
                        f"Insufficient stock. Available: {stock.quantity}, Requested: {quantity}",
                    )
                    return self.form_invalid(form)
                stock.quantity -= quantity
            elif movement_type == "adjustment":
                stock.quantity = quantity
            elif movement_type == "return":
                stock.quantity += quantity

            stock.save()

            StockMovement.objects.create(
                product=product,
                warehouse=warehouse,
                movement_type=movement_type,
                quantity=quantity,
                reference=reference,
                notes=notes,
                performed_by=self.request.user,
            )

        messages.success(
            self.request,
            f"Stock adjusted: {product.name} at {warehouse.name} → {stock.quantity}",
        )
        return super().form_valid(form)


class StockTransferView(LoginRequiredMixin, FormView):
    template_name = "inventory/stock_transfer.html"
    form_class = StockTransferForm
    success_url = reverse_lazy("inventory:stock_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Transfer Stock"
        return context

    def form_valid(self, form):
        product = form.cleaned_data["product"]
        source = form.cleaned_data["source_warehouse"]
        destination = form.cleaned_data["destination_warehouse"]
        quantity = form.cleaned_data["quantity"]
        notes = form.cleaned_data.get("notes", "")

        with transaction.atomic():
            # Deduct from source
            source_stock, created = Stock.objects.get_or_create(
                product=product,
                warehouse=source,
                defaults={"quantity": 0},
            )
            if source_stock.quantity < quantity:
                messages.error(
                    self.request,
                    f"Insufficient stock at {source.name}. Available: {source_stock.quantity}, Requested: {quantity}",
                )
                return self.form_invalid(form)

            source_stock.quantity -= quantity
            source_stock.save()

            # Add to destination
            dest_stock, created = Stock.objects.get_or_create(
                product=product,
                warehouse=destination,
                defaults={"quantity": 0},
            )
            dest_stock.quantity += quantity
            dest_stock.save()

            # Record movements
            StockMovement.objects.create(
                product=product,
                warehouse=source,
                movement_type="transfer",
                quantity=quantity,
                reference=f"Transfer to {destination.code}",
                notes=notes,
                performed_by=self.request.user,
                destination_warehouse=destination,
            )
            StockMovement.objects.create(
                product=product,
                warehouse=destination,
                movement_type="in",
                quantity=quantity,
                reference=f"Transfer from {source.code}",
                notes=notes,
                performed_by=self.request.user,
            )

        messages.success(
            self.request,
            f"Transferred {quantity} x {product.name} from {source.name} to {destination.name}",
        )
        return super().form_valid(form)
