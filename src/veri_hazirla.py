import random
from pathlib import Path

import cv2

KAYNAK = Path("data/raw/kaggle/images")
HEDEF = Path("data/yolo")


def parmak_izi(resim):
    gri = cv2.cvtColor(resim, cv2.COLOR_BGR2GRAY)
    kucuk = cv2.resize(gri, (17, 16), interpolation=cv2.INTER_AREA)
    return (kucuk[:, 1:] > kucuk[:, :-1]).tobytes()   # sağdaki soldakinden parlak mı?


def temiz_kutular(txt, w):
    temiz = []
    for satir in txt.read_text().splitlines():
        if not satir.strip():
            continue
        en = float(satir.split()[3])      # 4. sayı: genişlik oranı
        if en * w >= 10:                  # piksele çevir, darsa alma
            temiz.append(satir.strip())
    return temiz


def kucult(resim, uzun=1280):
    oran = uzun / max(resim.shape[:2])
    if oran >= 1:                         # zaten küçükse dokunma
        return resim
    return cv2.resize(resim, None, fx=oran, fy=oran, interpolation=cv2.INTER_AREA)


# 1) Blokları dağıt
bloklar = list(range(200))
random.seed(42)                           # hep aynı karıştırma çıksın
random.shuffle(bloklar)
bolum = {}
for sira, blok in enumerate(bloklar):
    bolum[blok] = "train" if sira < 140 else "val" if sira < 170 else "test"

for ad in ["train", "val", "test"]:
    (HEDEF / "images" / ad).mkdir(parents=True, exist_ok=True)
    (HEDEF / "labels" / ad).mkdir(parents=True, exist_ok=True)

# 2) Fotoğrafları işle
gorulen = set()
sayac = {"train": 0, "val": 0, "test": 0}
kopya = atilan = 0

for foto in sorted(KAYNAK.glob("*.jpg")):
    resim = cv2.imread(str(foto))
    iz = parmak_izi(resim)
    if iz in gorulen:
        kopya += 1
        continue
    gorulen.add(iz)

    txt = foto.with_suffix(".txt")
    toplam = len(txt.read_text().split()) // 5        # her kutu 5 sayı
    kutular = temiz_kutular(txt, resim.shape[1])
    atilan += toplam - len(kutular)

    ad = bolum[int(foto.stem) // 10]                  # 971 // 10 = 97. blok
    cv2.imwrite(str(HEDEF / "images" / ad / foto.name), kucult(resim))
    (HEDEF / "labels" / ad / txt.name).write_text("\n".join(kutular))
    sayac[ad] += 1

print("Fotoğraf:", sayac)
print("Atılan kopya:", kopya, "| atılan bozuk kutu:", atilan)