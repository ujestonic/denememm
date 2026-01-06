import base64
from datetime import datetime
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Ihlal, Sinav


def giris(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect('sinav_baslat')

    form = AuthenticationForm(request, data=request.POST or None)
    form.fields['username'].widget.attrs.update({'placeholder': 'Kullanıcı Adı'})
    form.fields['password'].widget.attrs.update({'placeholder': 'Şifre'})
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, 'Hoş geldiniz, başarılar dileriz!')
        return redirect('sinav_baslat')

    return render(request, 'core/giris.html', {'form': form})


def cikis(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect('giris')


def kayit(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect('sinav_baslat')

    form = UserCreationForm(request.POST or None)
    form.fields['username'].widget.attrs.update({'placeholder': 'Kullanıcı Adı'})
    form.fields['password1'].widget.attrs.update({'placeholder': 'Şifre'})
    form.fields['password2'].widget.attrs.update({'placeholder': 'Şifre Tekrar'})
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Kayıt tamamlandı. Sisteme giriş yaptınız.')
        return redirect('sinav_baslat')
    return render(request, 'core/kayit.html', {'form': form})


@login_required
def sinav_baslat(request: HttpRequest) -> HttpResponse:
    aktif_sinav = Sinav.objects.filter(ogrenci=request.user, bitis_zamani__isnull=True).first()
    if request.method == 'POST':
        if not aktif_sinav:
            aktif_sinav = Sinav.objects.create(ogrenci=request.user, baslangic_zamani=timezone.now())
            messages.info(request, 'Sınav başlatıldı ve gözetim aktif.')
        else:
            messages.warning(request, 'Zaten devam eden bir sınavınız var.')

    return render(
        request,
        'core/sinav_baslat.html',
        {
            'sinav': aktif_sinav,
        },
    )


@login_required
def sinav_bitir(request: HttpRequest, sinav_id: int) -> HttpResponse:
    sinav = get_object_or_404(Sinav, id=sinav_id, ogrenci=request.user)
    if not sinav.bitis_zamani:
        sinav.bitis_zamani = timezone.now()
        sinav.save()
        messages.success(request, 'Sınav başarıyla sonlandırıldı.')
    return redirect('sinav_raporu', sinav_id=sinav.id)


@login_required
def sinav_raporu(request: HttpRequest, sinav_id: int) -> HttpResponse:
    sinav = get_object_or_404(Sinav, id=sinav_id)
    ihlaller = sinav.ihlaller.all()
    return render(
        request,
        'core/sinav_raporu.html',
        {
            'sinav': sinav,
            'ihlaller': ihlaller,
        },
    )


@login_required
def canli_izleme(request: HttpRequest) -> HttpResponse:
    sinavlar = Sinav.objects.all() if request.user.is_staff else Sinav.objects.filter(ogrenci=request.user)
    return render(
        request,
        'core/canli_izleme.html',
        {
            'sinavlar': sinavlar,
        },
    )
