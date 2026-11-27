import uuid
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from orders.models import Order, UserAddress
from products.models import Category, CutFlowerVariant, Product


class OrderAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(
            phone="09120000001", full_name="کاربر اول"
        )
        self.other_user = get_user_model().objects.create_user(
            phone="09120000002", full_name="کاربر دوم"
        )
        self.category = Category.objects.create(name="گل", slug="flowers")
        self.product = Product.objects.create(
            category=self.category,
            name="رز قرمز",
            slug="red-rose-order-test",
            product_type=Product.ProductType.CUT_FLOWER,
            price=125_000,
            stock_quantity=20,
            sale_unit=Product.SaleUnit.BUNCH,
            unit_size=10,
            minimum_order_quantity=2,
        )
        self.variant = CutFlowerVariant.objects.create(
            product=self.product,
            unit_size=10,
            legacy_identity=True,
            color="قرمز",
            price=125_000,
            stock_quantity=20,
        )
        self.address = UserAddress.objects.create(
            user=self.user,
            title="خانه",
            recipient_name="گیرنده",
            recipient_phone="09121111111",
            province="تهران",
            city="تهران",
            address_line="خیابان نمونه",
            is_default=True,
        )
        self.other_address = UserAddress.objects.create(
            user=self.other_user,
            recipient_name="دیگری",
            recipient_phone="09122222222",
            province="تهران",
            city="تهران",
            address_line="نشانی دیگر",
            is_default=True,
        )

    def login(self, user=None):
        self.client.force_login(user or self.user)

    def payload(self, **overrides):
        data = {
            "address_id": self.address.pk,
            "idempotency_key": str(uuid.uuid4()),
            "items": [{"product_id": self.product.pk, "quantity": 2}],
        }
        data.update(overrides)
        return data

    def test_anonymous_checkout_is_rejected(self):
        response = self.client.post("/api/orders/", self.payload(), format="json")
        self.assertIn(response.status_code, (401, 403))
        self.assertEqual(Order.objects.count(), 0)

    def test_authenticated_checkout_remains_csrf_protected(self):
        csrf_client = APIClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.user)
        response = csrf_client.post("/api/orders/", self.payload(), format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Order.objects.count(), 0)

    def test_addresses_are_owned_and_tehran_is_validated(self):
        self.login()
        response = self.client.get("/api/addresses/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data], [self.address.pk])
        self.assertEqual(self.client.get(f"/api/addresses/{self.other_address.pk}/").status_code, 404)
        invalid = self.client.post(
            "/api/addresses/",
            {
                "recipient_name": "الف",
                "recipient_phone": "۰۹۱۲۳۴۵۶۷۸۹",
                "province": "البرز",
                "city": "کرج",
                "address_line": "نشانی",
                "postal_code": "123",
            },
            format="json",
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertIn("province", invalid.data)
        self.assertIn("city", invalid.data)
        self.assertIn("postal_code", invalid.data)

    def test_only_one_default_address_is_retained(self):
        self.login()
        response = self.client.post(
            "/api/addresses/",
            {
                "recipient_name": "گیرنده تازه",
                "recipient_phone": "09123333333",
                "province": "تهران",
                "city": "تهران",
                "address_line": "نشانی تازه",
                "is_default": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(UserAddress.objects.filter(user=self.user, is_default=True).count(), 1)
        self.address.refresh_from_db()
        self.assertFalse(self.address.is_default)

    def test_address_mutations_are_owned(self):
        self.login()

        update = self.client.patch(
            f"/api/addresses/{self.other_address.pk}/",
            {"title": "دستکاری"},
            format="json",
        )
        delete = self.client.delete(
            f"/api/addresses/{self.other_address.pk}/",
        )
        make_default = self.client.patch(
            f"/api/addresses/{self.other_address.pk}/",
            {"is_default": True},
            format="json",
        )

        self.assertEqual(update.status_code, 404)
        self.assertEqual(delete.status_code, 404)
        self.assertEqual(make_default.status_code, 404)
        self.other_address.refresh_from_db()
        self.assertTrue(self.other_address.is_default)

    def test_changing_and_deleting_default_preserves_invariant(self):
        second = UserAddress.objects.create(
            user=self.user,
            title="محل کار",
            recipient_name="گیرنده دوم",
            recipient_phone="09123333333",
            province="تهران",
            city="تهران",
            address_line="نشانی دوم",
        )
        self.login()

        changed = self.client.patch(
            f"/api/addresses/{second.pk}/",
            {"is_default": True},
            format="json",
        )

        self.assertEqual(changed.status_code, 200)
        self.assertTrue(changed.data["is_default"])
        self.address.refresh_from_db()
        self.assertFalse(self.address.is_default)
        self.assertEqual(
            UserAddress.objects.filter(user=self.user, is_default=True).count(),
            1,
        )

        deleted = self.client.delete(f"/api/addresses/{second.pk}/")

        self.assertEqual(deleted.status_code, 204)
        self.address.refresh_from_db()
        self.assertTrue(self.address.is_default)

    def test_anonymous_address_access_is_rejected(self):
        self.assertIn(self.client.get("/api/addresses/").status_code, (401, 403))
        self.assertIn(
            self.client.post("/api/addresses/", {}, format="json").status_code,
            (401, 403),
        )

    def test_preview_uses_current_price_and_exact_totals(self):
        self.login()
        response = self.client.post(
            "/api/orders/preview/",
            {"items": [{"product_id": self.product.pk, "quantity": 3}], "total": 1},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["items"][0]["unit_price"], "125000")
        self.assertEqual(response.data["items"][0]["sale_unit"], Product.SaleUnit.BUNCH)
        self.assertEqual(response.data["items"][0]["unit_size"], 10)
        self.assertEqual(response.data["subtotal"], "375000")
        self.assertEqual(response.data["delivery_fee"], "0")
        self.assertEqual(response.data["total"], "375000")

    def test_multiple_colors_of_same_product_are_distinct_lines(self):
        white = CutFlowerVariant.objects.create(
            product=self.product, color="سفید", price=140_000, stock_quantity=7
        )
        self.login()
        response = self.client.post(
            "/api/orders/preview/",
            {
                "items": [
                    {"product_id": self.product.pk, "variant_id": self.variant.pk, "quantity": 2},
                    {"product_id": self.product.pk, "variant_id": white.pk, "quantity": 3},
                ]
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["items"]), 2)
        self.assertEqual(response.data["subtotal"], "670000")
        self.assertEqual(
            {item["variant_color"] for item in response.data["items"]}, {"قرمز", "سفید"}
        )

    def test_cut_flower_variant_must_belong_to_product_and_be_active(self):
        other = Product.objects.create(
            category=self.category,
            name="میخک",
            slug="carnation-order-test",
            product_type=Product.ProductType.CUT_FLOWER,
            price=10,
            stock_quantity=10,
            sale_unit=Product.SaleUnit.BUNCH,
            unit_size=5,
        )
        wrong = CutFlowerVariant.objects.create(
            product=other, color="صورتی", price=90_000, stock_quantity=5
        )
        inactive = CutFlowerVariant.objects.create(
            product=self.product, color="زرد", price=100_000, stock_quantity=5, is_active=False
        )
        self.login()
        for variant in (wrong, inactive):
            with self.subTest(variant=variant.pk):
                response = self.client.post(
                    "/api/orders/preview/",
                    {"items": [{"product_id": self.product.pk, "variant_id": variant.pk, "quantity": 2}]},
                    format="json",
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(int(response.data["item_errors"][0]["variant_id"]), variant.pk)

    def test_legacy_cut_flower_request_is_rejected_when_variant_is_ambiguous(self):
        CutFlowerVariant.objects.create(
            product=self.product, color="سفید", price=130_000, stock_quantity=5
        )
        self.login()
        response = self.client.post(
            "/api/orders/preview/",
            {"items": [{"product_id": self.product.pk, "quantity": 2}]},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_variant_price_is_authoritative_and_snapshot_survives_deletion(self):
        self.product.price = 1
        self.product.stock_quantity = 999
        self.product.save(update_fields=("price", "stock_quantity"))
        self.variant.price = 175_000
        self.variant.save(update_fields=("price",))
        self.login()
        payload = self.payload(
            items=[
                {
                    "product_id": self.product.pk,
                    "variant_id": self.variant.pk,
                    "quantity": 2,
                }
            ]
        )
        response = self.client.post("/api/orders/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        item = Order.objects.get().items.get()
        variant_id = self.variant.pk
        self.assertEqual(item.unit_price, Decimal("175000"))
        self.assertEqual(item.variant_id_snapshot, variant_id)
        self.assertEqual(item.variant_color, "قرمز")

        self.variant.delete()
        item.refresh_from_db()
        self.assertIsNone(item.variant)
        self.assertEqual(item.variant_id_snapshot, variant_id)
        self.assertEqual(item.variant_color, "قرمز")

    def test_multiple_variant_snapshots_survive_variant_deletion(self):
        white = CutFlowerVariant.objects.create(
            product=self.product, color="سفید", price=140_000, stock_quantity=5
        )
        self.login()
        response = self.client.post(
            "/api/orders/",
            self.payload(
                items=[
                    {"product_id": self.product.pk, "variant_id": self.variant.pk, "quantity": 2},
                    {"product_id": self.product.pk, "variant_id": white.pk, "quantity": 2},
                ]
            ),
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.variant.delete()
        white.delete()

        items = list(Order.objects.get().items.order_by("variant_id_snapshot"))
        self.assertEqual(len(items), 2)
        self.assertTrue(all(item.variant is None for item in items))
        self.assertEqual({item.variant_color for item in items}, {"قرمز", "سفید"})

    def test_duplicate_product_ids_and_minimum_are_rejected(self):
        self.login()
        duplicate = self.client.post(
            "/api/orders/preview/",
            {"items": [
                {"product_id": self.product.pk, "quantity": 2},
                {"product_id": self.product.pk, "quantity": 2},
            ]},
            format="json",
        )
        self.assertEqual(duplicate.status_code, 400)
        minimum = self.client.post(
            "/api/orders/preview/",
            {"items": [{"product_id": self.product.pk, "quantity": 1}]},
            format="json",
        )
        self.assertEqual(minimum.status_code, 400)
        self.assertEqual(int(minimum.data["item_errors"][0]["product_id"]), self.product.pk)

    def test_unpublished_and_out_of_stock_products_are_rejected(self):
        self.login()
        self.product.is_active = False
        self.product.save(update_fields=("is_active",))
        self.assertEqual(
            self.client.post("/api/orders/preview/", {"items": [{"product_id": self.product.pk, "quantity": 2}]}, format="json").status_code,
            400,
        )
        self.product.is_active = True
        self.variant.stock_quantity = 0
        self.variant.save(update_fields=("stock_quantity",))
        self.assertEqual(
            self.client.post("/api/orders/preview/", {"items": [{"product_id": self.product.pk, "quantity": 2}]}, format="json").status_code,
            400,
        )

    def test_variant_specifications_are_snapshotted(self):
        self.variant.unit_size = 20
        self.variant.stem_length_cm = 60
        self.variant.flower_grade = "premium"
        self.variant.save()
        self.login()
        response = self.client.post("/api/orders/", self.payload(), format="json")
        self.assertEqual(response.status_code, 201)
        item = Order.objects.get().items.get()
        self.assertEqual(item.unit_size, 20)
        self.assertEqual(item.stem_length_cm, 60)
        self.assertEqual(item.flower_grade, "premium")
        self.variant.stem_length_cm = 10
        self.variant.save()
        item.refresh_from_db()
        self.assertEqual(item.stem_length_cm, 60)

    def test_valid_order_snapshots_and_decrements_stock(self):
        self.login()
        response = self.client.post(
            "/api/orders/",
            self.payload(subtotal="1", total="1", payment_method="online"),
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        order = Order.objects.get()
        item = order.items.get()
        self.assertEqual(order.subtotal, Decimal("250000"))
        self.assertEqual(order.delivery_fee, Decimal("0"))
        self.assertEqual(order.total, Decimal("250000"))
        self.assertEqual(order.payment_method, Order.PaymentMethod.CASH_ON_DELIVERY)
        self.assertEqual(order.payment_status, Order.PaymentStatus.UNPAID)
        self.assertEqual(item.product_name, "رز قرمز")
        self.assertEqual(item.sale_unit_display, self.product.get_sale_unit_display())
        self.assertEqual(item.unit_price, Decimal("125000"))
        self.assertEqual(item.line_total, Decimal("250000"))
        self.assertEqual(item.unit_size, 10)
        self.assertEqual(order.address_line, self.address.address_line)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 18)

    def test_failed_multi_item_order_rolls_back_completely(self):
        second = Product.objects.create(
            category=self.category,
            name="محصول دوم",
            slug="second-order-product",
            product_type=Product.ProductType.PLANT,
            price=50_000,
            stock_quantity=1,
            minimum_order_quantity=1,
        )
        self.login()
        response = self.client.post(
            "/api/orders/",
            self.payload(items=[
                {"product_id": self.product.pk, "quantity": 2},
                {"product_id": second.pk, "quantity": 2},
            ]),
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)
        self.variant.refresh_from_db()
        second.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 20)
        self.assertEqual(second.stock_quantity, 1)

    def test_idempotency_returns_same_order_without_second_decrement(self):
        self.login()
        payload = self.payload()
        first = self.client.post("/api/orders/", payload, format="json")
        second = self.client.post("/api/orders/", payload, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.data["public_number"], second.data["public_number"])
        self.assertEqual(Order.objects.count(), 1)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 18)

    def test_order_access_is_owned_and_queries_are_prefetched(self):
        self.login()
        created = self.client.post("/api/orders/", self.payload(), format="json")
        public_number = created.data["public_number"]
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(f"/api/orders/{public_number}/").status_code, 404)
        self.assertEqual(self.client.get("/api/orders/").data, [])
        self.client.force_login(self.user)
        with CaptureQueriesContext(connection) as queries:
            response = self.client.get("/api/orders/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(len(response.data), 1)
        self.assertLessEqual(len(queries), 4)

    def test_quantity_above_stock_never_makes_stock_negative(self):
        self.login()
        response = self.client.post(
            "/api/orders/",
            self.payload(items=[{"product_id": self.product.pk, "quantity": 21}]),
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.variant.refresh_from_db()
        self.assertEqual(self.variant.stock_quantity, 20)
