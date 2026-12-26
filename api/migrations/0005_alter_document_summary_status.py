
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0004_document_summary_error'),
    ]

    operations = [
        migrations.AlterField(
            model_name='document',
            name='summary_status',
            field=models.CharField(choices=[('pending', 'Pending'), ('processing', 'Processing'), ('completed', 'Completed'), ('failed', 'Failed')], default='pending', max_length=20),
        ),
    ]
