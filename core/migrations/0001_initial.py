from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Sinav',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('adi', models.CharField(default='AI-Proctor Sınavı', max_length=255, verbose_name='Sınav Adı')),
                ('baslangic_zamani', models.DateTimeField(default=django.utils.timezone.now, verbose_name='Başlangıç Zamanı')),
                ('bitis_zamani', models.DateTimeField(blank=True, null=True, verbose_name='Bitiş Zamanı')),
                ('ogrenci', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sinavlar', to=settings.AUTH_USER_MODEL, verbose_name='Öğrenci')),
            ],
            options={
                'verbose_name': 'Sınav',
                'verbose_name_plural': 'Sınavlar',
                'ordering': ['-baslangic_zamani'],
            },
        ),
        migrations.CreateModel(
            name='Ihlal',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('zaman', models.DateTimeField(default=django.utils.timezone.now, verbose_name='Zaman')),
                ('ihlal_tipi', models.CharField(choices=[('bakis', 'Ekrandan Bakış'), ('goz', 'Göz Kapalı'), ('telefon', 'Telefon Tespiti'), ('kulaklik', 'Kulaklık Tespiti'), ('kisi', 'Ekstra Kişi')], max_length=50, verbose_name='İhlal Tipi')),
                ('aciklama', models.TextField(blank=True, verbose_name='Açıklama')),
                ('ekran_goruntusu', models.ImageField(blank=True, null=True, upload_to='ihlaller/', verbose_name='Ekran Görüntüsü')),
                ('kullanici', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='ihlaller', to=settings.AUTH_USER_MODEL, verbose_name='Kullanıcı')),
                ('sinav', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='ihlaller', to='core.sinav', verbose_name='Sınav')),
            ],
            options={
                'verbose_name': 'İhlal',
                'verbose_name_plural': 'İhlaller',
                'ordering': ['-zaman'],
            },
        ),
    ]
