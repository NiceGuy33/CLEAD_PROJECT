from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('autojobs', '0012_enhance_mechanic'),
    ]

    operations = [
        migrations.AddField(
            model_name='booking',
            name='duration_minutes',
            field=models.IntegerField(default=60),
        ),
    ]
