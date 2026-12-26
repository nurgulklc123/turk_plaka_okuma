"""Bütün zincir: plakayı bul -> kes -> oku -> kurallarla düzelt.

Tek fotoğraf için:  python -m src.plaka_oku foto.jpg
"""
import sys
from pathlib import Path

import cv2
from ultralytics import YOLO

from src.kurallar import bicimle, duzelt, temizle
from src.ocr import oku
from src.on_isleme import kes

MODEL = Path(__file__).resolve().parent.parent / "models/plaka.pt"
_yolo = None


def plaka_bul(resim, guven=0.10):           # eşik AYAR fotoğraflarında seçildi
    """Plaka kutularını en eminden başlayarak döndürür: [(kutu, güven)]"""
    global _yolo
    if _yolo is None:                        # modeli ilk kullanımda bir kez yükle
        _yolo = YOLO(str(MODEL))
    kutular = _yolo.predict(resim, conf=guven, verbose=False)[0].boxes
    bulunan = [([int(k) for k in kutu], g)
               for kutu, g in zip(kutular.xyxy.tolist(), kutular.conf.tolist())]
    return sorted(bulunan, key=lambda b: -b[1])


def plaka_oku(resim):
    sonuclar = []
    for kutu, bulma_guven in plaka_bul(resim):
        plaka = kes(resim, kutu)
        yazi, okuma_guven = oku(plaka)
        duzgun, gecerli = duzelt(yazi)
        sonuclar.append({"kutu": kutu, "resim": plaka, "ham": temizle(yazi),
                         "plaka": duzgun, "gecerli": gecerli,
                         "bulma_guven": bulma_guven, "okuma_guven": okuma_guven})
    # Önce kurala uyanlar, sonra modelin en emin oldukları
    return sorted(sonuclar, key=lambda s: (not s["gecerli"], -s["bulma_guven"]))


if __name__ == "__main__":
    for s in plaka_oku(cv2.imread(sys.argv[1])):
        print(bicimle(s["plaka"]), "| kurala uyuyor:", s["gecerli"],
              f"| okuma güveni: {s['okuma_guven']:.2f}")
