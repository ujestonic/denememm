from django.conf import settings
from django.db import models
from django.utils import timezone


class Sinav(models.Model):
    adi = models.CharField(max_length=255, verbose_name='Sınav Adı', default='AI-Proctor Sınavı')
    baslangic_zamani = models.DateTimeField(default=timezone.now, verbose_name='Başlangıç Zamanı')
    bitis_zamani = models.DateTimeField(null=True, blank=True, verbose_name='Bitiş Zamanı')
    ogrenci = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sinavlar', verbose_name='Öğrenci')

    class Meta:
        verbose_name = 'Sınav'
        verbose_name_plural = 'Sınavlar'
        ordering = ['-baslangic_zamani']

    def __str__(self):
        return f"{self.adi} - {self.ogrenci}"


class Ihlal(models.Model):
    IHLLAL_TIPLERI = [
        ('bakis', 'Ekrandan Bakış'),
        ('goz', 'Göz Kapalı'),
        ('telefon', 'Telefon Tespiti'),
        ('kulaklik', 'Kulaklık Tespiti'),
        ('kisi', 'Ekstra Kişi'),
    ]

    kullanici = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ihlaller', verbose_name='Kullanıcı')
    sinav = models.ForeignKey(Sinav, on_delete=models.CASCADE, related_name='ihlaller', verbose_name='Sınav')
    zaman = models.DateTimeField(default=timezone.now, verbose_name='Zaman')
    ihlal_tipi = models.CharField(max_length=50, choices=IHLLAL_TIPLERI, verbose_name='İhlal Tipi')
    aciklama = models.TextField(blank=True, verbose_name='Açıklama')
    ekran_goruntusu = models.ImageField(upload_to='ihlaller/', null=True, blank=True, verbose_name='Ekran Görüntüsü')

    class Meta:
        verbose_name = 'İhlal'
        verbose_name_plural = 'İhlaller'
        ordering = ['-zaman']

    def __str__(self):
        return f"{self.sinav} - {self.ihlal_tipi}"
