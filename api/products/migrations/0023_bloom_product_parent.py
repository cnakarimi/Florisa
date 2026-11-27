from django.db import migrations, models
import django.db.models.deletion


def map_parents(apps, schema_editor):
    alias = schema_editor.connection.alias
    Flower = apps.get_model("products", "Flower")
    Bloom = apps.get_model("products", "Bloom")
    Details = apps.get_model("products", "CutFlowerDetails")
    Variant = apps.get_model("products", "CutFlowerVariant")
    Product = apps.get_model("products", "Product")
    mappings = {}
    problems = []
    for flower in Flower.objects.using(alias).all():
        parents = set(Details.objects.using(alias).filter(flower_id=flower.pk).values_list("product_id", flat=True))
        parents.update(Variant.objects.using(alias).filter(bloom__flower_id=flower.pk).values_list("product_id", flat=True))
        if len(parents) > 1:
            problems.append(f"Flower {flower.pk}: multiple products {sorted(parents)}")
        elif parents:
            parent = next(iter(parents))
            if not Product.objects.using(alias).filter(pk=parent, product_type="cut_flower").exists():
                problems.append(f"Flower {flower.pk}: invalid parent {parent}")
            else:
                mappings[flower.pk] = parent
    for bloom in Bloom.objects.using(alias).all():
        if bloom.flower_id not in mappings:
            problems.append(f"Bloom {bloom.pk}: no unambiguous product for Flower {bloom.flower_id}")
    seen = set()
    for bloom in Bloom.objects.using(alias).all():
        key = (mappings.get(bloom.flower_id), bloom.color)
        if key in seen:
            problems.append(f"Bloom {bloom.pk}: duplicate product/color {key}")
        seen.add(key)
    if problems:
        raise RuntimeError("Bloom parent migration blocked; no old relationships removed: " + "; ".join(problems))
    for bloom in Bloom.objects.using(alias).all():
        bloom.product_id = mappings[bloom.flower_id]
        bloom.save(using=alias, update_fields=["product"])


class Migration(migrations.Migration):
    dependencies = [("products", "0022_alter_cutflowerdetails_flower_type_and_more")]
    operations = [
        migrations.AddField(model_name="bloom", name="product", field=models.ForeignKey(to="products.product", null=True, on_delete=django.db.models.deletion.PROTECT, related_name="blooms", limit_choices_to={"product_type": "cut_flower"}, verbose_name="گل شاخه‌ای")),
        migrations.RunPython(map_parents),
    ]
