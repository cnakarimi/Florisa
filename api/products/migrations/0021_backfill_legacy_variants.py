from django.db import migrations


def backfill(apps, schema_editor):
    Details = apps.get_model("products", "CutFlowerDetails")
    Variant = apps.get_model("products", "CutFlowerVariant")
    Details.objects.using(schema_editor.connection.alias).update(legacy_identity=True)
    for variant in Variant.objects.using(schema_editor.connection.alias).select_related("product").iterator():
        details = Details.objects.using(schema_editor.connection.alias).filter(product_id=variant.product_id).first()
        variant.legacy_identity = True
        variant.unit_size = variant.product.unit_size
        variant.stem_length_cm = details.stem_length_cm if details else None
        variant.flower_grade = details.flower_grade if details else ""
        variant.save(using=schema_editor.connection.alias, update_fields=["legacy_identity", "unit_size", "stem_length_cm", "flower_grade"])


class Migration(migrations.Migration):
    dependencies = [("products", "0020_bloom_flower_and_more")]
    operations = [migrations.RunPython(backfill, migrations.RunPython.noop)]
