"""Zenodo sınav setini okur: doğru plaka yazısı dosya adında."""
from pathlib import Path

import cv2

from src.kurallar import temizle

KLASOR = Path(__file__).resolve().parent.parent / "data/raw/zenodo/Turkish_Licence_Plates_250"

# Dosya adı yanlış olan fotoğraflar. Fotoğrafa gözle bakılarak düzeltildi.
YANLIS_ADLAR = {
    "06BG198": "06BGR198",
    "06BIS629": "06BJS629",
    "06DF2090": "06BF2090",
    "06DP351": "06DP851",
    "06DTH92": "06DTG92",
    "06FH9483": "06FJ9483",
    "27EY914": "20EY914",
    "48M8411": "48M8441",
}
KOPYA = "35 ZN 433"          # "06 ZN 433" ile aynı fotoğraf


def zenodo_kutu(txt, w, h):
    # Bu setin etiketi YOLO sırasında değil: üst, sol, alt, sağ
    y1, x1, y2, x2 = [float(s) for s in txt.read_text().replace(",", " ").split()]
    return int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h)


def fotograflar():
    klasor = KLASOR / "images_with_texts"
    return sorted(f for f in klasor.iterdir()
                  if f.suffix.lower() == ".jpg" and f.stem != KOPYA)


def oku_foto(foto):
    """(resim, elle çizilmiş kutu, doğru plaka) döndürür."""
    resim = cv2.imread(str(foto))
    h, w = resim.shape[:2]
    kutu = zenodo_kutu(KLASOR / "yolo_labels_and_bbox" / f"{foto.stem}.txt", w, h)
    ad = temizle(foto.stem)
    return resim, kutu, YANLIS_ADLAR.get(ad, ad)
