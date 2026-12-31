from decimal import Decimal
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


def copy_prices(apps, schema_editor):
    for order in apps.get_model('inventory', 'Order').objects.select_related('product'):
        order.unit_price = order.product.price
        order.save(update_fields=['unit_price'])


class Migration(migrations.Migration):
    dependencies = [('inventory', '0002_order')]
    operations = [
        migrations.AlterField('product', 'quantity', models.PositiveIntegerField()),
        migrations.AlterField('product', 'reorder_level', models.PositiveIntegerField()),
        migrations.AlterField('product', 'price', models.DecimalField(max_digits=10, decimal_places=2, validators=[django.core.validators.MinValueValidator(Decimal('0'))])),
        migrations.AlterField('order', 'quantity', models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)])),
        migrations.AlterField('order', 'product', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='inventory.product')),
        migrations.AddField('order', 'unit_price', models.DecimalField(decimal_places=2, default=0, editable=False, max_digits=10), preserve_default=False),
        migrations.RunPython(copy_prices, migrations.RunPython.noop),
    ]
