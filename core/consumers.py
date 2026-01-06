import base64
import os
import time
from typing import List

from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.contrib.auth.models import AnonymousUser
from django.core.files.base import ContentFile
from django.utils import timezone

from ai.bakis_tespiti import bakis_kontrolu
from ai.nesne_tespiti import nesne_kontrolu
from ai.yuz_kimlik import kimlik_dogrula
from .models import Ihlal, Sinav


class SinavConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        self.sinav_id = self.scope['url_route']['kwargs'].get('sinav_id')
        self.grup_adi = f'sinav_{self.sinav_id}'
        await self.channel_layer.group_add(self.grup_adi, self.channel_name)
        await self.accept()
        await self.send_json({'tip': 'baglanti', 'mesaj': 'Gözetim başlatıldı.'})

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.grup_adi, self.channel_name)

    async def receive_json(self, content, **kwargs):
        if content.get('tip') == 'ping':
            await self.send_json({'tip': 'pong'})
            return

        frame = content.get('frame')
        kimlik = content.get('kimlik')

        if frame:
            temiz_b64 = frame.split(',')[-1]
            try:
                image_bytes = base64.b64decode(temiz_b64)
            except Exception:
                await self.send_json({'tip': 'hata', 'mesaj': 'Görüntü çözümleme başarısız.'})
                return

            ihlaller = await self._analiz_et(image_bytes)
            if ihlaller:
                kaydedilenler = await self._ihlalleri_kaydet(ihlaller, image_bytes)
                await self.channel_layer.group_send(
                    self.grup_adi,
                    {
                        'type': 'ihlal_mesaji',
                        'ihlaller': kaydedilenler,
                        'zaman': timezone.now().isoformat(),
                    },
                )

        if kimlik:
            temiz_kimlik = kimlik.split(',')[-1]
            try:
                kimlik_bytes = base64.b64decode(temiz_kimlik)
            except Exception:
                await self.send_json({'tip': 'kimlik', 'durum': False, 'mesaj': 'Kimlik çözümleme hatası.'})
                return
            dogrulama, mesaj = kimlik_dogrula(kimlik_bytes)
            await self.send_json({'tip': 'kimlik', 'durum': dogrulama, 'mesaj': mesaj})

    async def ihlal_mesaji(self, event):
        await self.send_json(
            {
                'tip': 'ihlal',
                'ihlaller': event.get('ihlaller', []),
                'zaman': event.get('zaman'),
            }
        )

    async def _analiz_et(self, image_bytes: bytes) -> List[dict]:
        ihlaller: List[dict] = []
        bakis_ihlalleri = bakis_kontrolu(image_bytes)
        nesne_ihlalleri = nesne_kontrolu(image_bytes)
        ihlaller.extend(bakis_ihlalleri)
        ihlaller.extend(nesne_ihlalleri)
        return ihlaller

    @database_sync_to_async
    def _ihlalleri_kaydet(self, ihlaller: List[dict], image_bytes: bytes) -> List[dict]:
        sinav = Sinav.objects.filter(id=self.sinav_id).first()
        if not sinav:
            return []
        kaydedilenler: List[dict] = []
        for ihlal in ihlaller:
            dosya_adi = f'ihlaller/sinav_{self.sinav_id}_{int(time.time())}.png'
            content = ContentFile(image_bytes, name=os.path.basename(dosya_adi))
            kayit = Ihlal.objects.create(
                kullanici=sinav.ogrenci,
                sinav=sinav,
                ihlal_tipi=ihlal.get('tip', 'bakis'),
                aciklama=ihlal.get('aciklama', ''),
                ekran_goruntusu=content,
            )
            kaydedilenler.append(
                {
                    'tip': kayit.ihlal_tipi,
                    'aciklama': kayit.aciklama,
                    'zaman': kayit.zaman.strftime('%H:%M:%S'),
                    'ekran': kayit.ekran_goruntusu.url if kayit.ekran_goruntusu else '',
                }
            )
        return kaydedilenler
