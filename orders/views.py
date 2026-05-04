"""
Order views - CRUD views for orders with inline formset support.
"""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from orders.forms import (
    CustomerForm,
    PurchaseOrderForm,
    PurchaseOrderItemFormSet,
    SalesOrderForm,
    SalesOrderItemFormSet,
)
from orders.models import (
    Customer,
    PurchaseOrder,
    SalesOrder,
)


# ---------------------------------------------------------------------------
# Customer Views
# ---------------------------------------------------------------------------


class CustomerListView(LoginRequiredMixin, ListView):
    model = Customer
    template_name = "orders/customer_list.html"
    context_object_name = "customers"

    def get_queryset(self):
        queryset = Customer.objects.filter(is_active=True)
        search = self.request.GET.get("search")
        if search:
            queryset = queryset.filter(name__icontains=search) | queryset.filter(
                code__icontains=search
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search"] = self.request.GET.get("search", "")
        return context


class CustomerDetailView(LoginRequiredMixin, DetailView):
    model = Customer
    template_name = "orders/customer_detail.html"
    context_object_name = "customer"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["recent_orders"] = self.object.sales_orders.order_by("-created_at")[:5]
        return context


class CustomerCreateView(LoginRequiredMixin, CreateView):
    model = Customer
    form_class = CustomerForm
    template_name = "orders/customer_form.html"
    success_url = reverse_lazy("orders:customer_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add New Customer"
        context["submit_text"] = "Create Customer"
        return context


class CustomerUpdateView(LoginRequiredMixin, UpdateView):
    model = Customer
    form_class = CustomerForm
    template_name = "orders/customer_form.html"
    success_url = reverse_lazy("orders:customer_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = f"Edit: {self.object.name}"
        context["submit_text"] = "Save Changes"
        return context


# ---------------------------------------------------------------------------
# Purchase Order Views (with inline formset)
# ---------------------------------------------------------------------------


class PurchaseOrderListView(LoginRequiredMixin, ListView):
    model = PurchaseOrder
    template_name = "orders/purchase_order_list.html"
    context_object_name = "orders"
    paginate_by = 20

    def get_queryset(self):
        queryset = PurchaseOrder.objects.select_related("supplier", "warehouse")
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = PurchaseOrder.STATUS_CHOICES
        context["selected_status"] = self.request.GET.get("status", "")
        return context


class PurchaseOrderDetailView(LoginRequiredMixin, DetailView):
    model = PurchaseOrder
    template_name = "orders/purchase_order_detail.html"
    context_object_name = "order"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["items"] = self.object.items.select_related("product")
        return context


class PurchaseOrderCreateView(LoginRequiredMixin, CreateView):
    model = PurchaseOrder
    form_class = PurchaseOrderForm
    template_name = "orders/purchase_order_form.html"
    success_url = reverse_lazy("orders:purchase_order_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["items_formset"] = PurchaseOrderItemFormSet(self.request.POST)
        else:
            context["items_formset"] = PurchaseOrderItemFormSet()
        context["title"] = "Create Purchase Order"
        context["submit_text"] = "Create Order"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        items_formset = context["items_formset"]
        if items_formset.is_valid():
            form.instance.created_by = self.request.user
            self.object = form.save()
            items_formset.instance = self.object
            items_formset.save()
            self.object.calculate_total()
            return redirect(self.success_url)
        return self.render_to_response(self.get_context_data(form=form))


class PurchaseOrderUpdateView(LoginRequiredMixin, UpdateView):
    model = PurchaseOrder
    form_class = PurchaseOrderForm
    template_name = "orders/purchase_order_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["items_formset"] = PurchaseOrderItemFormSet(
                self.request.POST, instance=self.object
            )
        else:
            context["items_formset"] = PurchaseOrderItemFormSet(instance=self.object)
        context["title"] = f"Edit PO-{self.object.order_number}"
        context["submit_text"] = "Save Changes"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        items_formset = context["items_formset"]
        if items_formset.is_valid():
            self.object = form.save()
            items_formset.instance = self.object
            items_formset.save()
            self.object.calculate_total()
            return redirect(self.success_url)
        return self.render_to_response(self.get_context_data(form=form))

    def get_success_url(self):
        return reverse_lazy(
            "orders:purchase_order_detail", kwargs={"pk": self.object.pk}
        )


class PurchaseOrderDeleteView(LoginRequiredMixin, DeleteView):
    model = PurchaseOrder
    template_name = "orders/purchase_order_confirm_delete.html"
    success_url = reverse_lazy("orders:purchase_order_list")


# ---------------------------------------------------------------------------
# Sales Order Views (with inline formset)
# ---------------------------------------------------------------------------


class SalesOrderListView(LoginRequiredMixin, ListView):
    model = SalesOrder
    template_name = "orders/sales_order_list.html"
    context_object_name = "orders"
    paginate_by = 20

    def get_queryset(self):
        queryset = SalesOrder.objects.select_related("customer", "warehouse")
        status = self.request.GET.get("status")
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["status_choices"] = SalesOrder.STATUS_CHOICES
        context["selected_status"] = self.request.GET.get("status", "")
        return context


class SalesOrderDetailView(LoginRequiredMixin, DetailView):
    model = SalesOrder
    template_name = "orders/sales_order_detail.html"
    context_object_name = "order"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["items"] = self.object.items.select_related("product")
        return context


class SalesOrderCreateView(LoginRequiredMixin, CreateView):
    model = SalesOrder
    form_class = SalesOrderForm
    template_name = "orders/sales_order_form.html"
    success_url = reverse_lazy("orders:sales_order_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["items_formset"] = SalesOrderItemFormSet(self.request.POST)
        else:
            context["items_formset"] = SalesOrderItemFormSet()
        context["title"] = "Create Sales Order"
        context["submit_text"] = "Create Order"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        items_formset = context["items_formset"]
        if items_formset.is_valid():
            form.instance.created_by = self.request.user
            self.object = form.save()
            items_formset.instance = self.object
            items_formset.save()
            self.object.calculate_total()
            return redirect(self.success_url)
        return self.render_to_response(self.get_context_data(form=form))


class SalesOrderUpdateView(LoginRequiredMixin, UpdateView):
    model = SalesOrder
    form_class = SalesOrderForm
    template_name = "orders/sales_order_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["items_formset"] = SalesOrderItemFormSet(
                self.request.POST, instance=self.object
            )
        else:
            context["items_formset"] = SalesOrderItemFormSet(instance=self.object)
        context["title"] = f"Edit SO-{self.object.order_number}"
        context["submit_text"] = "Save Changes"
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        items_formset = context["items_formset"]
        if items_formset.is_valid():
            self.object = form.save()
            items_formset.instance = self.object
            items_formset.save()
            self.object.calculate_total()
            return redirect(self.success_url)
        return self.render_to_response(self.get_context_data(form=form))

    def get_success_url(self):
        return reverse_lazy(
            "orders:sales_order_detail", kwargs={"pk": self.object.pk}
        )


class SalesOrderDeleteView(LoginRequiredMixin, DeleteView):
    model = SalesOrder
    template_name = "orders/sales_order_confirm_delete.html"
    success_url = reverse_lazy("orders:sales_order_list")
