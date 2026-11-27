from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("products", "0023_bloom_product_parent")]
    operations = [
        migrations.RemoveConstraint(model_name="bloom", name="unique_bloom_flower_color"),
        migrations.RemoveField(model_name="bloom", name="flower"),
        migrations.RemoveField(model_name="cutflowerdetails", name="flower"),
        migrations.AlterField(model_name="bloom", name="product", field=models.ForeignKey(to="products.product", on_delete=django.db.models.deletion.PROTECT, related_name="blooms", limit_choices_to={"product_type": "cut_flower"}, verbose_name="گل شاخه‌ای")),
        migrations.AddConstraint(model_name="bloom", constraint=models.UniqueConstraint(fields=("product", "color"), name="unique_bloom_product_color")),
        migrations.DeleteModel(name="Flower"),
    ]
