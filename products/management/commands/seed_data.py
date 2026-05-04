"""
Management command to seed the database with sample data.
Creates categories, products, warehouses, suppliers, customers, and sample orders.
"""

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

from inventory.models import Stock, StockMovement, Warehouse
from orders.models import (
    Customer,
    PurchaseOrder,
    PurchaseOrderItem,
    SalesOrder,
    SalesOrderItem,
)
from products.models import Category, Product
from suppliers.models import Supplier, SupplierContact


User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with comprehensive sample data for the Stock Management System"

    def handle(self, *args, **options):
        self.stdout.write("🌱 Seeding database...\n")

        # Create superuser
        self._create_superuser()

        # Create categories
        self._create_categories()

        # Create products
        self._create_products()

        # Create warehouses
        self._create_warehouses()

        # Create suppliers
        self._create_suppliers()

        # Create customers
        self._create_customers()

        # Create stock entries
        self._create_stock()

        # Create purchase orders
        self._create_purchase_orders()

        # Create sales orders
        self._create_sales_orders()

        self.stdout.write(self.style.SUCCESS("\n✅ Database seeded successfully!"))
        self.stdout.write("\n  Admin: http://127.0.0.1:8000/admin/")
        self.stdout.write("  Dashboard: http://127.0.0.1:8000/")
        self.stdout.write("  Username: admin / Password: admin123\n")

    def _create_superuser(self):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@stockms.com",
                password="admin123",
            )
            self.stdout.write("  ✓ Superuser created (admin/admin123)")
        else:
            self.stdout.write("  - Superuser already exists")

    def _create_categories(self):
        categories_data = [
            ("Electronics", "Electronic devices and components"),
            ("Office Supplies", "Stationery and office consumables"),
            ("Raw Materials", "Manufacturing raw materials"),
            ("Packaging", "Packaging materials and supplies"),
            ("Tools & Equipment", "Hand tools and industrial equipment"),
            ("Safety Gear", "PPE and safety equipment"),
        ]
        for name, desc in categories_data:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={"description": desc},
            )
        self.stdout.write(f"  ✓ {len(categories_data)} categories")

    def _create_products(self):
        products_data = [
            ("Laptop Pro 15", "LAP-001", "Electronics", Decimal("1299.99"), Decimal("850.00"), "piece", 5),
            ("Wireless Mouse", "MOU-001", "Electronics", Decimal("29.99"), Decimal("12.00"), "piece", 50),
            ("USB-C Cable 2m", "CAB-001", "Electronics", Decimal("9.99"), Decimal("2.50"), "piece", 100),
            ("A4 Paper Ream", "PPR-001", "Office Supplies", Decimal("8.99"), Decimal("4.50"), "pack", 200),
            ("Ballpoint Pen Box", "PEN-001", "Office Supplies", Decimal("12.99"), Decimal("5.00"), "box", 100),
            ("Steel Sheet 1mm", "STL-001", "Raw Materials", Decimal("45.00"), Decimal("28.00"), "piece", 20),
            ("Aluminum Rod 2m", "ALU-001", "Raw Materials", Decimal("35.00"), Decimal("20.00"), "piece", 15),
            ("Corrugated Box L", "BOX-001", "Packaging", Decimal("3.50"), Decimal("1.20"), "pack", 500),
            ("Bubble Wrap 50m", "BUB-001", "Packaging", Decimal("15.99"), Decimal("6.00"), "pack", 50),
            ("Power Drill", "DRL-001", "Tools & Equipment", Decimal("89.99"), Decimal("45.00"), "piece", 10),
            ("Safety Helmet", "HLM-001", "Safety Gear", Decimal("24.99"), Decimal("10.00"), "piece", 30),
            ("Work Gloves Pair", "GLV-001", "Safety Gear", Decimal("14.99"), Decimal("5.50"), "pair", 50),
            ("Monitor 27 inch", "MON-001", "Electronics", Decimal("399.99"), Decimal("220.00"), "piece", 8),
            ("Keyboard Mechanical", "KBD-001", "Electronics", Decimal("79.99"), Decimal("35.00"), "piece", 25),
            ("Stretch Film Roll", "FIL-001", "Packaging", Decimal("22.50"), Decimal("9.00"), "pack", 40),
        ]
        count = 0
        for name, sku, cat_name, price, cost, unit, reorder in products_data:
            cat = Category.objects.get(name=cat_name)
            product, created = Product.objects.get_or_create(
                sku=sku,
                defaults={
                    "name": name,
                    "category": cat,
                    "unit_price": price,
                    "cost_price": cost,
                    "unit": unit,
                    "reorder_level": reorder,
                },
            )
            if created:
                count += 1
        self.stdout.write(f"  ✓ {count} products")

    def _create_warehouses(self):
        warehouses_data = [
            ("Main Warehouse", "WH-MAIN", "Shanghai, China", "张经理", 10000),
            ("East Distribution", "WH-EAST", "Hangzhou, China", "李经理", 5000),
            ("West Storage", "WH-WEST", "Chengdu, China", "王经理", 3000),
        ]
        for name, code, location, manager, capacity in warehouses_data:
            Warehouse.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "location": location,
                    "manager": manager,
                    "capacity": capacity,
                },
            )
        self.stdout.write(f"  ✓ {len(warehouses_data)} warehouses")

    def _create_suppliers(self):
        suppliers_data = [
            ("TechParts Inc.", "SUP-001", "supplier1@techparts.com", "+86-21-555-0001", "Shanghai", "China", "Net 30", 7, Decimal("4.5")),
            ("OfficeWorld Ltd.", "SUP-002", "orders@officeworld.com", "+86-21-555-0002", "Shanghai", "China", "Net 45", 5, Decimal("4.0")),
            ("SteelCo International", "SUP-003", "sales@steelco.com", "+86-571-555-0003", "Hangzhou", "China", "Net 30", 14, Decimal("3.5")),
            ("PackRight Solutions", "SUP-004", "info@packright.com", "+86-28-555-0004", "Chengdu", "China", "Net 15", 3, Decimal("4.8")),
        ]
        for name, code, email, phone, city, country, terms, lead, rating in suppliers_data:
            supplier, created = Supplier.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "city": city,
                    "country": country,
                    "payment_terms": terms,
                    "lead_time_days": lead,
                    "rating": rating,
                },
            )
            if created:
                SupplierContact.objects.get_or_create(
                    supplier=supplier,
                    name=f"Contact at {name}",
                    defaults={
                        "email": email,
                        "phone": phone,
                        "is_primary": True,
                    },
                )
        self.stdout.write(f"  ✓ {len(suppliers_data)} suppliers")

    def _create_customers(self):
        customers_data = [
            ("GlobalTech Corp.", "CUS-001", "purchasing@globaltech.com", "+86-21-555-1001", "Shanghai", "China"),
            ("SmartOffice Co.", "CUS-002", "orders@smartoffice.com", "+86-571-555-1002", "Hangzhou", "China"),
            ("BuildRight Ltd.", "CUS-003", "supply@buildright.com", "+86-28-555-1003", "Chengdu", "China"),
        ]
        for name, code, email, phone, city, country in customers_data:
            Customer.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "city": city,
                    "country": country,
                },
            )
        self.stdout.write(f"  ✓ {len(customers_data)} customers")

    def _create_stock(self):
        main_wh = Warehouse.objects.get(code="WH-MAIN")
        east_wh = Warehouse.objects.get(code="WH-EAST")
        west_wh = Warehouse.objects.get(code="WH-WEST")

        stock_data = [
            # (product_sku, warehouse_code, quantity, reserved)
            ("LAP-001", "WH-MAIN", 25, 3),
            ("MOU-001", "WH-MAIN", 150, 10),
            ("CAB-001", "WH-MAIN", 300, 0),
            ("PPR-001", "WH-EAST", 500, 20),
            ("PEN-001", "WH-EAST", 200, 0),
            ("STL-001", "WH-MAIN", 30, 0),
            ("ALU-001", "WH-WEST", 15, 0),
            ("BOX-001", "WH-MAIN", 1000, 50),
            ("BUB-001", "WH-MAIN", 80, 0),
            ("DRL-001", "WH-MAIN", 12, 0),
            ("HLM-001", "WH-WEST", 45, 0),
            ("GLV-001", "WH-WEST", 75, 0),
            ("MON-001", "WH-MAIN", 10, 2),
            ("KBD-001", "WH-MAIN", 40, 5),
            ("FIL-001", "WH-EAST", 60, 0),
        ]
        count = 0
        for sku, wh_code, qty, reserved in stock_data:
            product = Product.objects.get(sku=sku)
            warehouse = Warehouse.objects.get(code=wh_code)
            stock, created = Stock.objects.get_or_create(
                product=product,
                warehouse=warehouse,
                defaults={"quantity": qty, "reserved_quantity": reserved},
            )
            if created:
                count += 1
        self.stdout.write(f"  ✓ {count} stock entries")

    def _create_purchase_orders(self):
        supplier1 = Supplier.objects.get(code="SUP-001")
        supplier2 = Supplier.objects.get(code="SUP-002")
        main_wh = Warehouse.objects.get(code="WH-MAIN")
        east_wh = Warehouse.objects.get(code="WH-EAST")
        admin = User.objects.get(username="admin")

        # PO 1 - Received
        po1, _ = PurchaseOrder.objects.get_or_create(
            order_number="2024-001",
            defaults={
                "supplier": supplier1,
                "warehouse": main_wh,
                "status": "received",
                "order_date": "2024-01-15",
                "expected_delivery_date": "2024-01-22",
                "received_date": "2024-01-21",
                "created_by": admin,
            },
        )
        if po1.items.count() == 0:
            PurchaseOrderItem.objects.bulk_create([
                PurchaseOrderItem(order=po1, product=Product.objects.get(sku="LAP-001"), quantity=10, price=Decimal("850.00"), received_quantity=10),
                PurchaseOrderItem(order=po1, product=Product.objects.get(sku="MON-001"), quantity=5, price=Decimal("220.00"), received_quantity=5),
                PurchaseOrderItem(order=po1, product=Product.objects.get(sku="KBD-001"), quantity=20, price=Decimal("35.00"), received_quantity=20),
            ])
            po1.calculate_total()

        # PO 2 - Pending
        po2, _ = PurchaseOrder.objects.get_or_create(
            order_number="2024-002",
            defaults={
                "supplier": supplier2,
                "warehouse": east_wh,
                "status": "pending",
                "order_date": "2024-02-01",
                "expected_delivery_date": "2024-02-06",
                "created_by": admin,
            },
        )
        if po2.items.count() == 0:
            PurchaseOrderItem.objects.bulk_create([
                PurchaseOrderItem(order=po2, product=Product.objects.get(sku="PPR-001"), quantity=100, price=Decimal("4.50")),
                PurchaseOrderItem(order=po2, product=Product.objects.get(sku="PEN-001"), quantity=50, price=Decimal("5.00")),
            ])
            po2.calculate_total()

        self.stdout.write("  ✓ 2 purchase orders")

    def _create_sales_orders(self):
        customer1 = Customer.objects.get(code="CUS-001")
        customer2 = Customer.objects.get(code="CUS-002")
        main_wh = Warehouse.objects.get(code="WH-MAIN")
        admin = User.objects.get(username="admin")

        # SO 1 - Delivered
        so1, _ = SalesOrder.objects.get_or_create(
            order_number="2024-001",
            defaults={
                "customer": customer1,
                "warehouse": main_wh,
                "status": "delivered",
                "order_date": "2024-01-20",
                "shipping_date": "2024-01-21",
                "delivery_date": "2024-01-22",
                "created_by": admin,
            },
        )
        if so1.items.count() == 0:
            SalesOrderItem.objects.bulk_create([
                SalesOrderItem(order=so1, product=Product.objects.get(sku="LAP-001"), quantity=3, price=Decimal("1299.99"), shipped_quantity=3),
                SalesOrderItem(order=so1, product=Product.objects.get(sku="MOU-001"), quantity=10, price=Decimal("29.99"), shipped_quantity=10),
            ])
            so1.calculate_total()

        # SO 2 - Pending
        so2, _ = SalesOrder.objects.get_or_create(
            order_number="2024-002",
            defaults={
                "customer": customer2,
                "warehouse": main_wh,
                "status": "pending",
                "order_date": "2024-02-05",
                "created_by": admin,
            },
        )
        if so2.items.count() == 0:
            SalesOrderItem.objects.bulk_create([
                SalesOrderItem(order=so2, product=Product.objects.get(sku="KBD-001"), quantity=5, price=Decimal("79.99")),
                SalesOrderItem(order=so2, product=Product.objects.get(sku="CAB-001"), quantity=20, price=Decimal("9.99")),
            ])
            so2.calculate_total()

        self.stdout.write("  ✓ 2 sales orders")
