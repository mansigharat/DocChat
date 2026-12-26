
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0006_chunk'),
    ]

    operations = [
        migrations.AddField(
            model_name='chunk',
            name='page_number',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
