from django.urls import path
from django.contrib.auth.decorators import login_required
from django.views.generic import RedirectView
from . import views

urlpatterns = [
    path('', RedirectView.as_view(pattern_name='sinav_baslat', permanent=False), name='anasayfa'),
    path('giris/', views.giris, name='giris'),
    path('cikis/', views.cikis, name='cikis'),
    path('kayit/', views.kayit, name='kayit'),
    path('sinav/', views.sinav_baslat, name='sinav_baslat'),
    path('sinav/<int:sinav_id>/bitir/', views.sinav_bitir, name='sinav_bitir'),
    path('sinav/<int:sinav_id>/rapor/', views.sinav_raporu, name='sinav_raporu'),
    path('canli-izleme/', views.canli_izleme, name='canli_izleme'),
]
