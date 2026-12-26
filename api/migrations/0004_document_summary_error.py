
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0003_document_summary_document_summary_status'),
    ]

    operations = [
        migrations.AddField(
            model_name='document',
            name='summary_error',
            field=models.TextField(blank=True, null=True),
        ),
    ]
