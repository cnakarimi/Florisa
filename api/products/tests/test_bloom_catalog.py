from io import BytesIO
from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIRequestFactory
from products.models import Bloom, Product, Category, CutFlowerDetails, CutFlowerVariant
from products.serializers import CutFlowerVariantSerializer
from products.views import public_product_queryset
from products.admin import BloomAdmin, CutFlowerDetailsForm
from django.contrib import admin


@override_settings(STORAGES={"default": {"BACKEND": "media_store.storage.DatabaseMediaStorage"}, "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class BloomCatalogTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Flowers", slug="flowers")
        self.product = Product.objects.create(category=self.category, name="Daisy", slug="daisy", product_type="cut_flower", price=0)
        self.details = CutFlowerDetails.objects.create(product=self.product)
        data = BytesIO()
        Image.new("RGB", (2, 2)).save(data, format="PNG")
        self.bloom = Bloom(product=self.product, color="White", image=SimpleUploadedFile("white.png", data.getvalue(), content_type="image/png"))
        self.bloom.full_clean()
        self.bloom.save()

    def test_image_duplicates_and_admin(self):
        self.assertFalse(any(model.__name__ == "Flower" for model in admin.site._registry))
        self.assertIsInstance(admin.site._registry[Bloom], BloomAdmin)
        self.assertIn("img", admin.site._registry[Bloom].preview(self.bloom))
        with self.assertRaises(ValidationError):
            Bloom(product=self.product, color="Yellow").full_clean()
        with self.assertRaises(ValidationError):
            Bloom(product=self.product, color=" White ", image=self.bloom.image.name).full_clean()

    def test_variant_consistency_and_duplicates(self):
        variant = CutFlowerVariant(product=self.product, bloom=self.bloom, price=100, unit_size=20)
        variant.full_clean()
        variant.save()
        with self.assertRaises(ValidationError):
            CutFlowerVariant(product=self.product, bloom=self.bloom, price=200).full_clean()
        with self.assertRaises(ValidationError):
            CutFlowerVariant(product=self.product, price=200).full_clean()
        other = Product.objects.create(category=self.category, name="Other", slug="other", product_type="cut_flower", price=0)
        with self.assertRaises(ValidationError):
            CutFlowerVariant.objects.create(product=other, bloom=self.bloom, price=200)
        plant = Product.objects.create(category=self.category, name="Plant", slug="plant", product_type="plant", price=0)
        with self.assertRaises(ValidationError):
            Bloom.objects.create(product=plant, color="White", image=self.bloom.image.name)

    def test_api_image_identity_attributes_and_loading(self):
        variant = CutFlowerVariant.objects.create(product=self.product, bloom=self.bloom, price=100, unit_size=20, stem_length_cm=60, flower_grade="premium")
        request = APIRequestFactory().get("/")
        loaded = public_product_queryset().get(pk=self.product.pk)
        with self.assertNumQueries(0):
            data = CutFlowerVariantSerializer(loaded.cut_flower_variants.all()[0], context={"request": request}).data
        self.assertEqual(data["id"], variant.pk)
        self.assertEqual(data["color"], "White")
        self.assertEqual(data["unit_size"], 20)
        self.assertEqual(data["stem_length_cm"], 60)
        self.assertIn("http://testserver/media/", data["bloom_image_url"])

    def test_explicit_legacy_path(self):
        variant = CutFlowerVariant(product=self.product, color="Unknown", price=10, legacy_identity=True)
        variant.full_clean()
        self.assertIsNone(CutFlowerVariantSerializer(variant).data["bloom_image_url"])
