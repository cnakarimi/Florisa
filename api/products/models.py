from urllib.parse import urlsplit

from django.core.exceptions import ValidationError
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q

from products.validators import validate_repository_image_path
from media_store.fields import UploadImageField


class Category(models.Model):
    name = models.CharField("نام", max_length=120)
    slug = models.SlugField("نامک", max_length=140, unique=True)
    description = models.TextField("توضیحات", blank=True)
    image = models.CharField(
        "تصویر",
        max_length=255,
        blank=True,
        null=True,
        validators=[validate_repository_image_path],
        help_text=(
            "نام فایل موجود در web/public/images/categories را وارد کنید؛ "
            "مانند florisa-indoor-plants-category.webp"
        ),
    )
    is_active = models.BooleanField("فعال", default=True)
    sort_order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("زمان به‌روزرسانی", auto_now=True)

    class Meta:
        ordering = ("sort_order", "name")
        verbose_name = "دسته‌بندی"
        verbose_name_plural = "دسته‌بندی‌ها"

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    class ProductType(models.TextChoices):
        PLANT = "plant", "گیاه"
        ARRANGEMENT = "arrangement", "گل‌آرایی"
        CUT_FLOWER = "cut_flower", "گل شاخه‌ای"

    class SaleUnit(models.TextChoices):
        ITEM = "item", "عدد"
        POT = "pot", "گلدان"
        STEM = "stem", "شاخه"
        BUNCH = "bunch", "دسته"
        BOUQUET = "bouquet", "دسته‌گل"

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="دسته‌بندی",
    )
    name = models.CharField("نام", max_length=180)
    slug = models.SlugField("نامک", max_length=200, unique=True)
    product_type = models.CharField(
        "نوع محصول",
        max_length=20,
        choices=ProductType.choices,
        db_index=True,
    )
    short_description = models.CharField("توضیح کوتاه", max_length=300, blank=True)
    description = models.TextField("توضیحات", blank=True)
    price = models.PositiveBigIntegerField(
        "قیمت هر واحد فروش (تومان)",
        validators=[MinValueValidator(0)],
    )
    stock_quantity = models.PositiveIntegerField(
        "موجودی واحد فروش",
        default=0,
        validators=[MinValueValidator(0)],
    )
    sale_unit = models.CharField(
        "واحد فروش",
        max_length=20,
        choices=SaleUnit.choices,
        default=SaleUnit.ITEM,
    )
    unit_size = models.PositiveIntegerField(
        "تعداد در هر واحد فروش",
        default=1,
        validators=[MinValueValidator(1)],
    )
    minimum_order_quantity = models.PositiveIntegerField(
        "حداقل تعداد واحد سفارش",
        default=1,
        validators=[MinValueValidator(1)],
    )
    cover_image = models.CharField("تصویر اصلی", max_length=255, blank=True, null=True)
    cover_upload = UploadImageField(
        "آپلود تصویر اصلی", upload_to="products/covers/%Y/%m/", blank=True,
        help_text="JPG / PNG / WebP، حداکثر ۵ مگابایت؛ جایگزین تصویر اصلی می‌شود.",
    )
    is_active = models.BooleanField("فعال", default=True)
    is_featured = models.BooleanField("ویژه", default=False)
    featured_order = models.PositiveIntegerField("ترتیب نمایش ویژه", default=0)
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("زمان به‌روزرسانی", auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "محصول"
        verbose_name_plural = "محصولات"
        indexes = (
            models.Index(
                fields=("is_featured", "featured_order", "id"),
                name="product_featured_order_idx",
            ),
        )
        constraints = (
            models.CheckConstraint(condition=Q(price__gte=0), name="product_price_nonnegative"),
            models.CheckConstraint(
                condition=Q(stock_quantity__gte=0),
                name="product_stock_nonnegative",
            ),
            models.CheckConstraint(condition=Q(unit_size__gte=1), name="product_unit_size_positive"),
            models.CheckConstraint(
                condition=Q(minimum_order_quantity__gte=1),
                name="product_minimum_order_positive",
            ),
        )

    @property
    def is_in_stock(self) -> bool:
        if self.product_type == self.ProductType.CUT_FLOWER and self.pk:
            return self.cut_flower_variants.filter(
                is_active=True, stock_quantity__gte=self.minimum_order_quantity
            ).exists()
        return self.stock_quantity > 0

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}

        if (
            self.product_type != self.ProductType.CUT_FLOWER
            and self.stock_quantity is not None
            and self.minimum_order_quantity is not None
            and self.stock_quantity > 0
            and self.minimum_order_quantity > self.stock_quantity
        ):
            errors["minimum_order_quantity"] = (
                "حداقل سفارش نمی‌تواند از موجودی بیشتر باشد."
            )

        if self.product_type == self.ProductType.ARRANGEMENT:
            if self.sale_unit != self.SaleUnit.ITEM:
                errors["sale_unit"] = "واحد فروش گل‌آرایی کامل باید عدد باشد."
            if self.unit_size != 1:
                errors["unit_size"] = "اندازه واحد گل‌آرایی کامل باید ۱ باشد."

        if self.pk:
            original_type = (
                Product.objects.filter(pk=self.pk)
                .values_list("product_type", flat=True)
                .first()
            )
            if original_type and original_type != self.product_type:
                errors["product_type"] = (
                    "تغییر نوع محصول پس از ایجاد مجاز نیست؛ از فرایند تبدیل صریح استفاده کنید."
                )

            has_plant = PlantDetails.objects.filter(product_id=self.pk).exists()
            has_arrangement = ArrangementDetails.objects.filter(product_id=self.pk).exists()
            has_cut_flower = CutFlowerDetails.objects.filter(product_id=self.pk).exists()
            detail_count = sum((has_plant, has_arrangement, has_cut_flower))
            if self.product_type == self.ProductType.PLANT and (not has_plant or detail_count != 1):
                errors["product_type"] = "محصول گیاهی باید فقط مشخصات گیاه داشته باشد."
            if self.product_type == self.ProductType.ARRANGEMENT and (
                not has_arrangement or detail_count != 1
            ):
                errors["product_type"] = "محصول گل‌آرایی باید فقط مشخصات گل‌آرایی داشته باشد."
            if self.product_type == self.ProductType.CUT_FLOWER and (
                not has_cut_flower or detail_count != 1
            ):
                errors["product_type"] = "گل شاخه‌ای باید فقط مشخصات گل شاخه‌ای داشته باشد."

        if errors:
            raise ValidationError(errors)

    def __str__(self) -> str:
        return self.name


class PlantDetails(models.Model):
    class PlantSize(models.TextChoices):
        SMALL = "small", "کوچک"
        MEDIUM = "medium", "متوسط"
        LARGE = "large", "بزرگ"

    class QualityGrade(models.TextChoices):
        STANDARD = "standard", "استاندارد"
        PREMIUM = "premium", "ممتاز"
        LUXURY = "luxury", "لوکس"

    class LightRequirement(models.TextChoices):
        LOW = "low", "نور کم"
        INDIRECT = "indirect", "نور غیرمستقیم"
        BRIGHT = "bright", "نور زیاد"
        DIRECT = "direct", "نور مستقیم"

    class WateringRequirement(models.TextChoices):
        LOW = "low", "کم"
        MEDIUM = "medium", "متوسط"
        HIGH = "high", "زیاد"

    class CareDifficulty(models.TextChoices):
        EASY = "easy", "آسان"
        MEDIUM = "medium", "متوسط"
        HARD = "hard", "حساس"

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="plant_details",
        verbose_name="محصول",
    )
    plant_type = models.CharField("نوع گیاه", max_length=120)
    color = models.CharField("رنگ", max_length=80, blank=True)
    plant_size = models.CharField(
        "اندازه گیاه", max_length=20, choices=PlantSize.choices, blank=True
    )
    approximate_height_cm = models.PositiveSmallIntegerField(
        "ارتفاع تقریبی (سانتی‌متر)", blank=True, null=True, validators=[MinValueValidator(0)]
    )
    quality_grade = models.CharField(
        "درجه کیفیت", max_length=20, choices=QualityGrade.choices, blank=True
    )
    pet_friendly = models.BooleanField("سازگار با حیوانات خانگی", blank=True, null=True)
    pot_included = models.BooleanField("گلدان همراه", default=True)
    initial_pot_assignment = models.ForeignKey(
        "PlantPotAssignment", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="initial_for", verbose_name="گلدان انتخاب‌شده اولیه",
        help_text="خالی: اولین گلدان تزئینی موجود، سپس گلدان پلاستیکی پایه.",
    )
    baseline_image = UploadImageField("تصویر گیاه در گلدان پلاستیکی پایه", upload_to="plants/baseline/%Y/%m/", blank=True, help_text="تصویر خود گیاه در گلدان پلاستیکی؛ مستقل از گلدان تزئینی اولیه. خالی: تصویر اصلی قدیمی محصول.")
    pot_material = models.CharField("جنس گلدان", max_length=50, blank=True)
    pot_color = models.CharField("رنگ گلدان", max_length=50, blank=True)
    pot_size_cm = models.PositiveSmallIntegerField(
        "اندازه گلدان (سانتی‌متر)", blank=True, null=True, validators=[MinValueValidator(0)]
    )
    has_drainage = models.BooleanField("دارای زهکشی", blank=True, null=True)
    light_requirement = models.CharField(
        "نیاز نوری", max_length=20, choices=LightRequirement.choices, blank=True
    )
    watering_requirement = models.CharField(
        "نیاز آبیاری", max_length=20, choices=WateringRequirement.choices, blank=True
    )
    care_difficulty = models.CharField(
        "سختی نگهداری", max_length=20, choices=CareDifficulty.choices, blank=True
    )
    ideal_temperature_min = models.SmallIntegerField("کمینه دمای مناسب", blank=True, null=True)
    ideal_temperature_max = models.SmallIntegerField("بیشینه دمای مناسب", blank=True, null=True)
    care_notes = models.TextField("نکات نگهداری", blank=True)
    shipping_notes = models.TextField("نکات ارسال", blank=True)

    class Meta:
        verbose_name = "مشخصات گیاه"
        verbose_name_plural = "مشخصات گیاهان"
        constraints = (
            models.CheckConstraint(
                condition=Q(approximate_height_cm__gte=0) | Q(approximate_height_cm__isnull=True),
                name="plant_height_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(pot_size_cm__gte=0) | Q(pot_size_cm__isnull=True),
                name="plant_pot_size_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    Q(ideal_temperature_min__isnull=True)
                    | Q(ideal_temperature_max__isnull=True)
                    | Q(ideal_temperature_min__lte=models.F("ideal_temperature_max"))
                ),
                name="plant_temperature_range_valid",
            ),
        )

    def clean(self) -> None:
        super().clean()
        errors: dict[str, str] = {}
        if self.product_id and self.product.product_type != Product.ProductType.PLANT:
            errors["product"] = "مشخصات گیاه فقط برای محصول از نوع گیاه مجاز است."
        if self.initial_pot_assignment_id and self.initial_pot_assignment.product_id != self.product_id:
            errors["initial_pot_assignment"] = "گلدان اولیه باید به همین گیاه اختصاص داشته باشد."
        if (
            self.ideal_temperature_min is not None
            and self.ideal_temperature_max is not None
            and self.ideal_temperature_min > self.ideal_temperature_max
        ):
            errors["ideal_temperature_max"] = "بیشینه دما باید از کمینه دما بیشتر باشد."
        if not self.pot_included:
            self.pot_material = ""
            self.pot_color = ""
            self.pot_size_cm = None
            self.has_drainage = None
        if errors:
            raise ValidationError(errors)

    def __str__(self) -> str:
        return f"مشخصات {self.product.name}"


class PlantCareItem(models.Model):
    class Key(models.TextChoices):
        LIGHT = "light", "نور"
        WATERING = "watering", "آبیاری"
        TEMPERATURE = "temperature", "دما"
        HUMIDITY = "humidity", "رطوبت"
        SOIL = "soil", "خاک"

    plant_details = models.ForeignKey(
        PlantDetails,
        on_delete=models.CASCADE,
        related_name="care_items",
        verbose_name="مشخصات گیاه",
    )
    key = models.CharField("موضوع", max_length=20, choices=Key.choices)
    value = models.CharField("مقدار کوتاه", max_length=120)
    summary = models.CharField("خلاصه", max_length=300, blank=True)
    explanation = models.TextField("توضیح کامل", blank=True)

    class Meta:
        verbose_name = "مورد نگهداری گیاه"
        verbose_name_plural = "موارد نگهداری گیاه"
        ordering = (
            models.Case(
                models.When(key="light", then=0),
                models.When(key="watering", then=1),
                models.When(key="temperature", then=2),
                models.When(key="humidity", then=3),
                models.When(key="soil", then=4),
                default=5,
                output_field=models.IntegerField(),
            ),
            "pk",
        )
        constraints = (
            models.UniqueConstraint(
                fields=("plant_details", "key"), name="plant_care_item_unique_key"
            ),
        )

    def __str__(self) -> str:
        return f"{self.get_key_display()}: {self.value}"


class Bloom(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="blooms", limit_choices_to={"product_type": "cut_flower"}, verbose_name="گل شاخه‌ای")
    color = models.CharField("رنگ", max_length=80)
    image = UploadImageField("تصویر شکوفه", upload_to="blooms/%Y/%m/")

    class Meta:
        constraints = [models.UniqueConstraint(fields=("product", "color"), name="unique_bloom_product_color")]

    def clean(self):
        super().clean()
        if self.product_id and self.product.product_type != Product.ProductType.CUT_FLOWER:
            raise ValidationError({"product": "والد شکوفه باید گل شاخه‌ای باشد."})
        if self.pk and CutFlowerVariant.objects.filter(bloom_id=self.pk).exclude(product_id=self.product_id).exists():
            raise ValidationError({"product": "شکوفه در تنوع‌های محصول دیگری استفاده شده است."})
        self.color = self.color.strip()
        if not self.color:
            raise ValidationError({"color": "رنگ الزامی است."})
        if not self.image:
            raise ValidationError({"image": "تصویر شکوفه الزامی است."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product} / {self.color}"


class CutFlowerDetails(models.Model):
    class FlowerGrade(models.TextChoices):
        STANDARD = "standard", "استاندارد"
        PREMIUM = "premium", "ممتاز"
        LUXURY = "luxury", "لوکس"

    class FragranceLevel(models.TextChoices):
        NONE = "none", "بدون رایحه"
        LIGHT = "light", "ملایم"
        MEDIUM = "medium", "متوسط"
        STRONG = "strong", "قوی"

    class SeasonalAvailability(models.TextChoices):
        YEAR_ROUND = "year_round", "چهارفصل"
        SPRING = "spring", "بهار"
        SUMMER = "summer", "تابستان"
        AUTUMN = "autumn", "پاییز"
        WINTER = "winter", "زمستان"

    class BloomOpeningStage(models.TextChoices):
        CLOSED = "closed", "غنچه بسته"
        SEMI_OPEN = "semi_open", "نیمه‌باز"
        OPEN = "open", "باز"
        MIXED = "mixed", "ترکیبی"

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="cut_flower_details",
        verbose_name="محصول",
    )
    legacy_identity = models.BooleanField(default=False, editable=False)
    flower_type = models.CharField("نوع گل", max_length=120, blank=True)
    variety = models.CharField("رقم", max_length=120, blank=True)
    color = models.CharField("رنگ", max_length=80, blank=True)
    stem_length_cm = models.PositiveSmallIntegerField(
        "طول ساقه (سانتی‌متر)", blank=True, null=True, validators=[MinValueValidator(0)]
    )
    flower_grade = models.CharField(
        "درجه گل", max_length=20, choices=FlowerGrade.choices, blank=True
    )
    vase_life_days = models.PositiveSmallIntegerField(
        "ماندگاری در گلدان (روز)", blank=True, null=True, validators=[MinValueValidator(0)]
    )
    origin = models.CharField("مبدأ", max_length=120, blank=True)
    fragrance_level = models.CharField(
        "میزان رایحه", max_length=20, choices=FragranceLevel.choices, blank=True
    )
    seasonal_availability = models.CharField(
        "فصل عرضه", max_length=20, choices=SeasonalAvailability.choices, blank=True
    )
    bloom_opening_stage = models.CharField(
        "مرحله بازشدگی گل",
        max_length=20,
        choices=BloomOpeningStage.choices,
        blank=True,
    )
    care_notes = models.TextField("نکات نگهداری", blank=True)
    shipping_notes = models.TextField("نکات ارسال", blank=True)

    class Meta:
        verbose_name = "مشخصات گل شاخه‌ای"
        verbose_name_plural = "مشخصات گل‌های شاخه‌ای"
        constraints = (
            models.CheckConstraint(
                condition=Q(stem_length_cm__gte=0) | Q(stem_length_cm__isnull=True),
                name="cut_flower_stem_length_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(vase_life_days__gte=0) | Q(vase_life_days__isnull=True),
                name="cut_flower_vase_life_nonnegative",
            ),
        )

    def clean(self) -> None:
        super().clean()
        if self.product_id and self.product.product_type != Product.ProductType.CUT_FLOWER:
            raise ValidationError({"product": "مشخصات فقط برای گل شاخه‌ای مجاز است."})
        if self.product_id and self.product.product_type != Product.ProductType.CUT_FLOWER:
            raise ValidationError(
                {"product": "مشخصات گل شاخه‌ای فقط برای محصول از نوع گل شاخه‌ای مجاز است."}
            )

    def __str__(self) -> str:
        return f"مشخصات {self.product.name}"


class ArrangementDetails(models.Model):
    class ArrangementType(models.TextChoices):
        BOUQUET = "bouquet", "دسته‌گل"
        FLOWER_BOX = "flower_box", "باکس گل"
        BASKET = "basket", "سبد گل"

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="arrangement_details",
        verbose_name="محصول",
    )
    arrangement_type = models.CharField(
        "نوع گل‌آرایی", max_length=20, choices=ArrangementType.choices
    )
    approximate_dimensions = models.CharField("ابعاد تقریبی", max_length=120, blank=True)
    dominant_color_theme = models.CharField("تم رنگی غالب", max_length=120, blank=True)
    design_style = models.CharField("سبک طراحی", max_length=120, blank=True)
    care_notes = models.TextField("نکات نگهداری", blank=True)
    shipping_notes = models.TextField("نکات ارسال", blank=True)

    class Meta:
        verbose_name = "مشخصات گل‌آرایی"
        verbose_name_plural = "مشخصات گل‌آرایی‌ها"

    def clean(self) -> None:
        super().clean()
        if self.product_id and self.product.product_type != Product.ProductType.ARRANGEMENT:
            raise ValidationError(
                {"product": "مشخصات گل‌آرایی فقط برای محصول از نوع گل‌آرایی مجاز است."}
            )
        if self.product_id and (
            self.product.sale_unit != Product.SaleUnit.ITEM or self.product.unit_size != 1
        ):
            raise ValidationError(
                {"product": "گل‌آرایی کامل باید با واحد عدد و اندازه واحد ۱ فروخته شود."}
            )

    def __str__(self) -> str:
        return f"مشخصات {self.product.name}"


class ArrangementComposition(models.Model):
    arrangement = models.ForeignKey(
        ArrangementDetails,
        on_delete=models.CASCADE,
        related_name="composition",
        verbose_name="گل‌آرایی",
    )
    label = models.CharField("عنوان", max_length=180)
    stem_count = models.PositiveSmallIntegerField(
        "تعداد شاخه", blank=True, null=True, validators=[MinValueValidator(1)]
    )
    sort_order = models.PositiveIntegerField("ترتیب نمایش", default=0)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "جزء گل‌آرایی"
        verbose_name_plural = "اجزای گل‌آرایی"
        constraints = (
            models.CheckConstraint(
                condition=Q(stem_count__gte=1) | Q(stem_count__isnull=True),
                name="arrangement_composition_stem_count_positive",
            ),
        )

    def clean(self) -> None:
        super().clean()
        if not self.label.strip():
            raise ValidationError({"label": "عنوان جزء گل‌آرایی الزامی است."})

    def __str__(self) -> str:
        return self.label


class CutFlowerVariant(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="cut_flower_variants",
        verbose_name="محصول",
    )
    bloom = models.ForeignKey(Bloom, on_delete=models.PROTECT, null=True, blank=True, verbose_name="شکوفه")
    legacy_identity = models.BooleanField(default=False, editable=False)
    stem_length_cm = models.PositiveSmallIntegerField("طول ساقه (سانتی‌متر)", null=True, blank=True)
    flower_grade = models.CharField("درجه گل", max_length=20, choices=CutFlowerDetails.FlowerGrade.choices, blank=True)
    unit_size = models.PositiveIntegerField("تعداد در هر واحد فروش", default=1, validators=[MinValueValidator(1)])
    color = models.CharField("رنگ", max_length=80, blank=True)
    price = models.PositiveBigIntegerField(
        "قیمت هر واحد فروش (تومان)", validators=[MinValueValidator(0)]
    )
    stock_quantity = models.PositiveIntegerField(
        "موجودی واحد فروش", default=0, validators=[MinValueValidator(0)]
    )
    is_active = models.BooleanField("فعال", default=True)
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("زمان به‌روزرسانی", auto_now=True)

    class Meta:
        ordering = ("id",)
        verbose_name = "تنوع رنگ گل شاخه‌ای"
        verbose_name_plural = "تنوع‌های رنگ گل شاخه‌ای"
        constraints = (
            models.UniqueConstraint(fields=("product", "bloom"), name="unique_cut_flower_bloom"),
            models.CheckConstraint(condition=Q(price__gte=0), name="cut_flower_variant_price_nonnegative"),
            models.CheckConstraint(
                condition=Q(stock_quantity__gte=0), name="cut_flower_variant_stock_nonnegative"
            ),
        )

    @property
    def display_color(self):
        return self.bloom.color if self.bloom_id else self.color

    @property
    def is_in_stock(self) -> bool:
        return self.is_active and self.stock_quantity > 0

    def clean(self) -> None:
        super().clean()
        errors = {}
        if self.product_id and self.product.product_type != Product.ProductType.CUT_FLOWER:
            errors["product"] = "تنوع رنگ فقط برای محصول گل شاخه‌ای مجاز است."
        if not self.bloom_id and not self.legacy_identity:
            errors["bloom"] = "شکوفه را انتخاب کنید."
        if self.bloom_id:
            if self.bloom.product_id != self.product_id:
                errors["bloom"] = "شکوفه باید متعلق به همین محصول باشد."
        if not self.bloom_id and not self.color.strip():
            errors["color"] = "عنوان رنگ الزامی است."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.product_id and self.product.product_type != Product.ProductType.CUT_FLOWER:
            raise ValidationError({"product": "تنوع فقط برای گل شاخه‌ای مجاز است."})
        if self.bloom_id and self.bloom.product_id != self.product_id:
            raise ValidationError({"bloom": "شکوفه باید متعلق به همین محصول باشد."})
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.product.name} - {self.display_color}"


class Plant(Product):
    class Meta:
        proxy = True
        verbose_name = "گیاه"
        verbose_name_plural = "گیاهان"


class CutFlower(Product):
    class Meta:
        proxy = True
        verbose_name = "گل شاخه‌ای"
        verbose_name_plural = "گل‌های شاخه‌ای"


class Arrangement(Product):
    class Meta:
        proxy = True
        verbose_name = "گل‌آرایی"
        verbose_name_plural = "گل‌آرایی‌ها"


class Pot(models.Model):
    name = models.CharField("نام", max_length=180)
    material = models.CharField("جنس", max_length=80, blank=True)
    color = models.CharField("رنگ", max_length=80, blank=True)
    diameter_cm = models.PositiveSmallIntegerField("قطر (سانتی‌متر)", null=True, blank=True)
    height_cm = models.PositiveSmallIntegerField("ارتفاع (سانتی‌متر)", null=True, blank=True)
    image = UploadImageField("تصویر گلدان", upload_to="pots/%Y/%m/", blank=True)
    is_active = models.BooleanField("فعال", default=True)
    stock_quantity = models.PositiveIntegerField("موجودی مشترک", default=0)

    class Meta:
        ordering = ("name", "id")
        verbose_name = "گلدان تزئینی"
        verbose_name_plural = "گلدان‌های تزئینی"
        constraints = (models.CheckConstraint(condition=Q(stock_quantity__gte=0), name="pot_stock_nonnegative"),)

    def __str__(self):
        return self.name


class PlantPotAssignment(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="pot_assignments", verbose_name="گیاه")
    pot = models.ForeignKey(Pot, on_delete=models.CASCADE, related_name="plant_assignments", verbose_name="گلدان")
    additional_price = models.PositiveBigIntegerField("هزینه اضافی (تومان)", default=0)
    is_active = models.BooleanField("فعال", default=True)
    display_order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    combination_image = UploadImageField("تصویر همین گیاه در این گلدان", upload_to="plants/pot-combinations/%Y/%m/", blank=True)

    class Meta:
        ordering = ("display_order", "id")
        verbose_name = "گلدان سازگار گیاه"
        verbose_name_plural = "گلدان‌های سازگار گیاه"
        constraints = (
            models.UniqueConstraint(fields=("product", "pot"), name="unique_plant_pot"),
            models.CheckConstraint(condition=Q(additional_price__gte=0), name="plant_pot_price_nonnegative"),
        )

    def clean(self):
        super().clean()
        if self.product_id and self.product.product_type != Product.ProductType.PLANT:
            raise ValidationError({"product": "گلدان سازگار فقط برای گیاه مجاز است."})

    def __str__(self):
        return f"{self.product.name} — {self.pot.name}"


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="images", verbose_name="محصول"
    )
    image = models.CharField("مسیر تصویر موجود", max_length=255, blank=True)
    image_upload = UploadImageField(
        "آپلود تصویر", upload_to="products/images/%Y/%m/", blank=True,
        help_text="JPG / PNG / WebP، حداکثر ۵ مگابایت؛ جایگزین مسیر تصویر می‌شود.",
    )
    alt_text = models.CharField("متن جایگزین", max_length=180, blank=True)
    sort_order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "تصویر محصول"
        verbose_name_plural = "تصاویر محصول"

    def __str__(self) -> str:
        return f"تصویر {self.product}"

    def clean(self):
        super().clean()
        if not self.image and not self.image_upload:
            raise ValidationError({"image_upload": "تصویر یا مسیر تصویر را وارد کنید."})


class ProductReview(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="محصول",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="product_reviews",
        blank=True,
        null=True,
        verbose_name="کاربر",
    )
    reviewer_name = models.CharField("نام نویسنده", max_length=150)
    rating = models.PositiveSmallIntegerField(
        "امتیاز",
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    comment = models.TextField("متن دیدگاه")
    is_approved = models.BooleanField("تأیید شده", default=False)
    demo_key = models.CharField(
        "شناسه دیدگاه نمایشی",
        max_length=80,
        unique=True,
        blank=True,
        null=True,
        editable=False,
    )
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("زمان به‌روزرسانی", auto_now=True)

    class Meta:
        ordering = ("-created_at", "-id")
        verbose_name = "دیدگاه محصول"
        verbose_name_plural = "دیدگاه‌های محصولات"
        indexes = (
            models.Index(
                fields=("product", "is_approved", "-created_at", "-id"),
                name="prod_review_visible_idx",
            ),
        )
        constraints = (
            models.CheckConstraint(
                condition=Q(rating__gte=1, rating__lte=5),
                name="product_review_rating_1_5",
            ),
        )

    def __str__(self) -> str:
        return f"{self.reviewer_name} — {self.product} ({self.rating}/5)"


class HomeSlide(models.Model):
    admin_title = models.CharField(
        "عنوان داخلی",
        max_length=120,
        help_text="فقط برای شناسایی اسلاید در پنل مدیریت نمایش داده می‌شود.",
    )
    title = models.CharField("عنوان اصلی", max_length=120)
    mobile_image = UploadImageField(
        "تصویر موبایل",
        upload_to="home/slides/mobile/%Y/%m/",
        help_text=(
            "تصویر عمودی با نسبت حدود ۳:۴ (برای نمونه ۹۰۰×۱۲۰۰) پیشنهاد می‌شود؛ "
            "سوژه و فضای امن متن را در مرکز نگه دارید."
        ),
    )
    desktop_image = UploadImageField(
        "تصویر دسکتاپ",
        upload_to="home/slides/desktop/%Y/%m/",
        help_text=(
            "تصویر عریض با نسبت حدود ۸:۳ (برای نمونه ۱۶۰۰×۶۰۰) پیشنهاد می‌شود؛ "
            "سوژه و فضای امن متن را در مرکز نگه دارید."
        ),
    )
    image_alt = models.CharField(
        "متن جایگزین تصویر",
        max_length=180,
        help_text="تصویر را کوتاه و معنادار برای کاربران صفحه‌خوان توصیف کنید.",
    )
    cta_label = models.CharField("متن دکمه", max_length=60, blank=True)
    cta_url = models.CharField(
        "مقصد دکمه",
        max_length=500,
        blank=True,
        help_text="فقط مسیر داخلی فلوریسا را وارد کنید؛ مانند /shop?category=plants.",
    )
    button_background_color = models.CharField(
        "رنگ پس‌زمینه دکمه",
        max_length=7,
        default="#d4af37",
        validators=[
            RegexValidator(
                regex=r"^#[0-9a-fA-F]{6}$",
                message="رنگ باید با فرمت هگزادسیمال مانند #d4af37 وارد شود.",
            )
        ],
    )
    button_text_color = models.CharField(
        "رنگ متن دکمه",
        max_length=7,
        default="#121212",
        validators=[
            RegexValidator(
                regex=r"^#[0-9a-fA-F]{6}$",
                message="رنگ باید با فرمت هگزادسیمال مانند #121212 وارد شود.",
            )
        ],
    )
    title_text_color = models.CharField(
        "رنگ متن عنوان",
        max_length=7,
        default="#ffffff",
        validators=[
            RegexValidator(
                regex=r"^#[0-9a-fA-F]{6}$",
                message="رنگ باید با فرمت هگزادسیمال مانند #ffffff وارد شود.",
            )
        ],
    )
    sort_order = models.PositiveIntegerField("ترتیب نمایش", default=0)
    is_active = models.BooleanField("فعال", default=True)
    created_at = models.DateTimeField("زمان ایجاد", auto_now_add=True)
    updated_at = models.DateTimeField("زمان به‌روزرسانی", auto_now=True)

    class Meta:
        ordering = ("sort_order", "id")
        verbose_name = "اسلاید خانه"
        verbose_name_plural = "اسلایدهای خانه"

    def clean(self) -> None:
        super().clean()
        for field_name in (
            "admin_title",
            "title",
            "image_alt",
            "cta_label",
            "cta_url",
        ):
            value = getattr(self, field_name, "")
            if isinstance(value, str):
                setattr(self, field_name, value.strip())

        errors: dict[str, str] = {}
        for field_name in ("admin_title", "title", "image_alt"):
            if not getattr(self, field_name):
                errors[field_name] = "این فیلد نمی‌تواند خالی باشد."

        if bool(self.cta_label) != bool(self.cta_url):
            message = "متن و مقصد دکمه باید هر دو وارد شوند یا هر دو خالی باشند."
            errors["cta_label"] = message
            errors["cta_url"] = message

        if self.cta_url:
            parsed = urlsplit(self.cta_url)
            is_safe_internal_path = (
                self.cta_url.startswith("/")
                and not self.cta_url.startswith("//")
                and not parsed.scheme
                and not parsed.netloc
                and "\\" not in self.cta_url
                and not any(ord(character) < 32 for character in self.cta_url)
            )
            if not is_safe_internal_path:
                errors["cta_url"] = (
                    "مقصد دکمه باید یک مسیر داخلی امن باشد که با / شروع می‌شود."
                )

        if errors:
            raise ValidationError(errors)

    def __str__(self) -> str:
        return self.admin_title
