from django.db import connection
from products.tests.migration_executor import MigrationExecutor
from django.test import TransactionTestCase


class CutFlowerVariantDataMigrationTests(TransactionTestCase):
    migrate_from = ("products", "0015_arrangement_cutflowerdetails_bloom_opening_stage_and_more")
    migrate_to = ("products", "0016_seed_cut_flower_variants")

    def setUp(self):
        super().setUp()
        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_from])
        old_apps = executor.loader.project_state([self.migrate_from]).apps
        Category = old_apps.get_model("products", "Category")
        Product = old_apps.get_model("products", "Product")
        CutFlowerDetails = old_apps.get_model("products", "CutFlowerDetails")

        category = Category.objects.create(name="گل شاخه‌ای", slug="migration-cut-flowers")
        self.product_id = Product.objects.create(
            category=category,
            name="رز مهاجرت",
            slug="migration-rose",
            product_type="cut_flower",
            price=321_000,
            stock_quantity=17,
            sale_unit="bunch",
            unit_size=12,
            minimum_order_quantity=1,
        ).pk
        CutFlowerDetails.objects.create(
            product_id=self.product_id,
            flower_type="رز",
            color="زرشکی",
        )

        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_to])
        self.apps = executor.loader.project_state([self.migrate_to]).apps

    def tearDown(self):
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
        super().tearDown()

    def test_preserves_product_and_creates_variant_from_existing_values(self):
        Product = self.apps.get_model("products", "Product")
        CutFlowerVariant = self.apps.get_model("products", "CutFlowerVariant")

        product = Product.objects.get(pk=self.product_id)
        variant = CutFlowerVariant.objects.get(product_id=self.product_id)
        self.assertEqual(product.slug, "migration-rose")
        self.assertEqual(product.price, 321_000)
        self.assertEqual(product.stock_quantity, 17)
        self.assertEqual(variant.color, "زرشکی")
        self.assertEqual(variant.price, 321_000)
        self.assertEqual(variant.stock_quantity, 17)
        self.assertTrue(variant.is_active)


class BloomBackfillTests(CutFlowerVariantDataMigrationTests):
    migrate_to = ("products", "0022_alter_cutflowerdetails_flower_type_and_more")

    def test_legacy_units_and_identity_preserved_without_guessing_images(self):
        Variant = self.apps.get_model("products", "CutFlowerVariant")
        Bloom = self.apps.get_model("products", "Bloom")
        variant = Variant.objects.get(product_id=self.product_id)
        self.assertTrue(variant.legacy_identity)
        self.assertIsNone(variant.bloom_id)
        self.assertEqual(variant.unit_size, 12)
        self.assertEqual(variant.price, 321_000)
        self.assertEqual(Bloom.objects.count(), 0)


class BloomProductCorrectionTests(CutFlowerVariantDataMigrationTests):
    migrate_to = ("products", "0022_alter_cutflowerdetails_flower_type_and_more")

    def prepare_mapping(self):
        Flower = self.apps.get_model("products", "Flower")
        Details = self.apps.get_model("products", "CutFlowerDetails")
        Bloom = self.apps.get_model("products", "Bloom")
        flower = Flower.objects.create(name="Correction test")
        Details.objects.filter(product_id=self.product_id).update(flower_id=flower.pk)
        bloom = Bloom.objects.create(flower=flower, color="White", image="existing/unchanged.png")
        return flower, bloom

    def test_unambiguous_parent_preserves_bloom_id_and_storage_key(self):
        flower, bloom = self.prepare_mapping()
        executor = MigrationExecutor(connection)
        executor.migrate([("products", "0024_remove_flower_catalog")])
        apps = executor.loader.project_state([("products", "0024_remove_flower_catalog")]).apps
        mapped = apps.get_model("products", "Bloom").objects.get(pk=bloom.pk)
        self.assertEqual(mapped.product_id, self.product_id)
        self.assertEqual(mapped.image.name, "existing/unchanged.png")

    def test_multiple_products_block_before_relationship_removal(self):
        flower, bloom = self.prepare_mapping()
        Product = self.apps.get_model("products", "Product")
        Details = self.apps.get_model("products", "CutFlowerDetails")
        original = Product.objects.get(pk=self.product_id)
        other = Product.objects.create(category_id=original.category_id, name="Other", slug="ambiguous-parent", product_type="cut_flower", price=0)
        details = Details.objects.create(product=other, flower=flower)
        try:
            with self.assertRaisesRegex(RuntimeError, "multiple products"):
                MigrationExecutor(connection).migrate([("products", "0023_bloom_product_parent")])
            self.assertTrue(self.apps.get_model("products", "Bloom").objects.filter(pk=bloom.pk).exists())
        finally:
            details.delete()

    def test_unmapped_bloom_blocks_before_relationship_removal(self):
        Flower = self.apps.get_model("products", "Flower")
        Bloom = self.apps.get_model("products", "Bloom")
        flower = Flower.objects.create(name="Unmapped")
        bloom = Bloom.objects.create(flower=flower, color="White", image="existing/unchanged.png")
        try:
            with self.assertRaisesRegex(RuntimeError, "no unambiguous product"):
                MigrationExecutor(connection).migrate([("products", "0023_bloom_product_parent")])
        finally:
            bloom.delete()
