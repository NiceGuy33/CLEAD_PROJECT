# Generated manually for Find Mechanics Upgrade

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('autojobs', '0011_enhance_userprofile_and_notification'),
    ]

    operations = [
        migrations.AddField(
            model_name='mechanic',
            name='avatar',
            field=models.ImageField(blank=True, help_text='Profile picture', null=True, upload_to='mechanics/'),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='bio',
            field=models.TextField(blank=True, help_text='Short biography', max_length=500),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True, null=True),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='email',
            field=models.EmailField(blank=True, help_text='Email address', max_length=254),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='hourly_rate',
            field=models.DecimalField(blank=True, decimal_places=2, help_text='Hourly rate in PHP', max_digits=10, null=True),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='languages_spoken',
            field=models.JSONField(blank=True, default=list, help_text='Languages spoken, e.g. ["English", "Tagalog"]'),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='phone',
            field=models.CharField(blank=True, help_text='Direct contact number', max_length=50),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='response_time_hours',
            field=models.IntegerField(default=24, help_text='Average response time in hours'),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='specialties',
            field=models.JSONField(blank=True, default=list, help_text='List of specialties, e.g. ["Engine Repair", "Brake Service", "AC Repair"]'),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='updated_at',
            field=models.DateTimeField(auto_now=True, null=True),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='verified',
            field=models.BooleanField(default=False, help_text='Verified mechanic badge'),
        ),
        migrations.AddField(
            model_name='mechanic',
            name='years_experience',
            field=models.IntegerField(blank=True, help_text='Years of experience', null=True),
        ),
    ]

