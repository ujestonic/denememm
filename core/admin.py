from django.contrib import admin
from .models import Sinav, Ihlal


@admin.register(Sinav)
class SinavAdmin(admin.ModelAdmin):
    list_display = ('adi', 'ogrenci', 'baslangic_zamani', 'bitis_zamani')
    search_fields = ('adi', 'ogrenci__username')
    list_filter = ('baslangic_zamani', 'bitis_zamani')


@admin.register(Ihlal)
class IhlalAdmin(admin.ModelAdmin):
    list_display = ('kullanici', 'sinav', 'ihlal_tipi', 'zaman')
    search_fields = ('kullanici__username', 'sinav__adi', 'ihlal_tipi')
    list_filter = ('ihlal_tipi', 'zaman')
    readonly_fields = ('ekran_goruntusu',)
