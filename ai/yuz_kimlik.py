"""
Kimlik doğrulama yardımcıları. Yüklü kütüphanelere göre gerçek veya yalın kontroller yapar.
"""
import importlib.util
from io import BytesIO

import numpy as np
from PIL import Image


def _module_varsa(modul_adi: str) -> bool:
    return importlib.util.find_spec(modul_adi) is not None


_FACE_LIB_VAR = _module_varsa('face_recognition')
_CV2_VAR = _module_varsa('cv2')

if _FACE_LIB_VAR:
    import face_recognition  # type: ignore


def _resmi_ndarraye_cevir(girdi: bytes) -> np.ndarray:
    with Image.open(BytesIO(girdi)) as img:
        rgb = img.convert('RGB')
        return np.array(rgb)


def kimlik_dogrula(frame_bytes: bytes, referans_yuz: list | None = None) -> tuple[bool, str]:
    """
    Çerçevedeki yüzü tanır ve referanslarla eşleştirir.
    Kütüphaneler yoksa olumlu varsayım yapar.
    """
    if not _FACE_LIB_VAR:
        return True, 'Face Recognition yüklü değil, kimlik otomatik onaylandı.'

    frame = _resmi_ndarraye_cevir(frame_bytes)
    tanimlanan_yuzler = face_recognition.face_encodings(frame)
    if not tanimlanan_yuzler:
        return False, 'Yüz bulunamadı.'

    if not referans_yuz:
        return True, 'Referans yüz yok, tanıma başarılı varsayıldı.'

    eslesme_sonuclari = face_recognition.compare_faces(referans_yuz, tanimlanan_yuzler[0])
    if any(eslesme_sonuclari):
        return True, 'Kimlik doğrulaması başarılı.'
    return False, 'Kimlik doğrulaması başarısız.'
