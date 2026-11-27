from django.db import transaction
from django.test import TestCase
from orders.services import validate_products
from products.models import Category, Product, Bloom, CutFlowerVariant


class BloomLockingTests(TestCase):
    def test_explicit_and_implicit_variants_with_and_without_bloom(self):
        category = Category.objects.create(name="Flowers", slug="locking")
        for linked in (False, True):
            product = Product.objects.create(category=category, name="Flower", slug=f"locking-{linked}", product_type="cut_flower", price=100)
            bloom = Bloom.objects.create(product=product, color="White", image="existing/white.png") if linked else None
            variant = CutFlowerVariant.objects.create(product=product, bloom=bloom, legacy_identity=not linked, color="White", price=100, stock_quantity=1)
            for explicit in (False, True):
                item = {"product_id": product.pk, "quantity": 1}
                if explicit:
                    item["variant_id"] = variant.pk
                with transaction.atomic():
                    lines = validate_products([item], lock=True)
                    self.assertEqual(lines[0].variant.pk, variant.pk)
                    self.assertEqual(lines[0].variant.display_color, "White")


from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest import skipUnless
import uuid
from django.contrib.auth import get_user_model
from django.db import close_old_connections, connection
from django.test import TransactionTestCase
from rest_framework.exceptions import ValidationError
from orders.models import Order, UserAddress
from orders.services import create_order


@skipUnless(connection.vendor == "postgresql", "PostgreSQL row locks required")
class VariantConcurrencyTests(TransactionTestCase):
    def purchase_last_unit(self, linked):
        category = Category.objects.create(name="Flowers", slug="race")
        product = Product.objects.create(category=category, name="Flower", slug="race", product_type="cut_flower", price=100)
        bloom = Bloom.objects.create(product=product, color="White", image="existing/white.png") if linked else None
        variant = CutFlowerVariant.objects.create(product=product, bloom=bloom, legacy_identity=not linked, color="White", price=100, stock_quantity=1, unit_size=20, stem_length_cm=60)
        inputs = []
        for index in range(2):
            user = get_user_model().objects.create_user(phone=f"0912111111{index}")
            address = UserAddress.objects.create(user=user, recipient_name="Test", recipient_phone=user.phone, province="Test", city="Test", address_line="Test")
            inputs.append((user.pk, address.pk))
        barrier = Barrier(2)
        def purchase(values):
            close_old_connections()
            try:
                user = get_user_model().objects.get(pk=values[0])
                barrier.wait(timeout=10)
                create_order(user=user, address_id=values[1], items=[{"product_id": product.pk, "variant_id": variant.pk, "quantity": 1}], idempotency_key=uuid.uuid4())
                return "ordered"
            except ValidationError:
                return "unavailable"
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(purchase, inputs)), ["ordered", "unavailable"])
        variant.refresh_from_db()
        self.assertEqual(variant.stock_quantity, 0)
        self.assertEqual(Order.objects.count(), 1)
        item = Order.objects.get().items.get()
        self.assertEqual((item.variant_id_snapshot, item.variant_color, item.unit_size, item.stem_length_cm), (variant.pk, "White", 20, 60))

    def test_nullable_bloom_cannot_oversell(self):
        self.purchase_last_unit(False)

    def test_populated_bloom_cannot_oversell(self):
        self.purchase_last_unit(True)
