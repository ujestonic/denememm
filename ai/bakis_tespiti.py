"""
Bakış ve baş pozisyonu tespiti. Mediapipe varsa gelişmiş izleme yapılır,
aksi halde basit metriklerle uyarı üretmez.
"""
import importlib.util
from io import BytesIO
from typing import List

import numpy as np
from PIL import Image


def _modul_varsa(modul_adi: str) -> bool:
    return importlib.util.find_spec(modul_adi) is not None


_MEDIAPIPE_VAR = _modul_varsa('mediapipe')
_CV2_VAR = _modul_varsa('cv2')

if _MEDIAPIPE_VAR:
    import mediapipe as mp  # type: ignore


def _resmi_ndarraye_cevir(girdi: bytes) -> np.ndarray:
    with Image.open(BytesIO(girdi)) as img:
        rgb = img.convert('RGB')
        return np.array(rgb)


def bakis_kontrolu(frame_bytes: bytes) -> List[dict]:
    """
    Göz kırpma ve bakış yönü basit kontrolü.
    """
    ihlaller: List[dict] = []
    if not _MEDIAPIPE_VAR:
        return ihlaller

    frame = _resmi_ndarraye_cevir(frame_bytes)
    mp_face_mesh = mp.solutions.face_mesh
    with mp_face_mesh.FaceMesh(static_image_mode=True) as face_mesh:
        sonuc = face_mesh.process(frame)
        if not sonuc.multi_face_landmarks:
            ihlaller.append({'tip': 'bakis', 'aciklama': 'Yüz algılanamadı, kamera dışı olabilir.'})
            return ihlaller

        # Basitçe tek yüz varsayarak birkaç nokta kontrolü
        for landmark in sonuc.multi_face_landmarks:
            # Göz kapanmasına yönelik kaba oran kontrolü (üst-alt farkı çok küçükse)
            sol_goz_yukseklik = abs(landmark.landmark[159].y - landmark.landmark[145].y)
            sag_goz_yukseklik = abs(landmark.landmark[386].y - landmark.landmark[374].y)
            if sol_goz_yukseklik < 0.002 or sag_goz_yukseklik < 0.002:
                ihlaller.append({'tip': 'goz', 'aciklama': 'Gözler uzun süre kapalı görünüyor.'})

            burun_noktasi = landmark.landmark[1].x
            if burun_noktasi < 0.2 or burun_noktasi > 0.8:
                ihlaller.append({'tip': 'bakis', 'aciklama': 'Ekrandan uzak veya yana bakış tespit edildi.'})
            break
    return ihlaller
