"""
YOLOv8 ile telefon, kulaklık ve ekstra kişi tespiti.
Model yoksa temel uyarılar döndürülmez.
"""
import importlib.util
from io import BytesIO
from typing import List

import numpy as np
from PIL import Image


def _modul_varsa(modul_adi: str) -> bool:
    return importlib.util.find_spec(modul_adi) is not None


_ULTRALYTICS_VAR = _modul_varsa('ultralytics')
_CV2_VAR = _modul_varsa('cv2')

YOLO = None
MODEL = None
if _ULTRALYTICS_VAR:
    from ultralytics import YOLO  # type: ignore
    try:
        MODEL = YOLO('yolov8n.pt')
    except Exception:
        MODEL = None


def _resmi_ndarraye_cevir(girdi: bytes) -> np.ndarray:
    with Image.open(BytesIO(girdi)) as img:
        rgb = img.convert('RGB')
        return np.array(rgb)


def nesne_kontrolu(frame_bytes: bytes) -> List[dict]:
    ihlaller: List[dict] = []
    if not MODEL:
        return ihlaller

    frame = _resmi_ndarraye_cevir(frame_bytes)
    sonuclar = MODEL.predict(frame, verbose=False)
    if not sonuclar:
        return ihlaller

    ilk_sonuc = sonuclar[0]
    for box in ilk_sonuc.boxes:
        cls = int(box.cls[0])
        etiket = ilk_sonuc.names.get(cls, '').lower()
        if 'cell phone' in etiket:
            ihlaller.append({'tip': 'telefon', 'aciklama': 'Mobil telefon tespit edildi.'})
        if 'person' in etiket and len(ilk_sonuc.boxes) > 1:
            ihlaller.append({'tip': 'kisi', 'aciklama': 'Birden fazla kişi tespit edildi.'})
        if 'headphones' in etiket or 'headset' in etiket:
            ihlaller.append({'tip': 'kulaklik', 'aciklama': 'Kulaklık veya headset tespit edildi.'})
    return ihlaller
