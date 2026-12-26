"""Okuma başarısını ölçer.

Sözde kod:
    fotoğrafların yarısı AYAR, yarısı TEST
    AYAR: ön işleme yöntemlerini dene, en iyisini gör
    TEST: her adımın ne kattığını ölç
        1) sadece OCR              (plakanın yeri elle verilmiş)
        2) OCR + plaka kuralları   (plakanın yeri elle verilmiş)
        3) baştan sona             (plakayı da kendi modelimiz buluyor)

Çalıştırma:  python -m src.degerlendir
"""
import random
from pathlib import Path

import pandas as pd

from src.kurallar import duzelt, gecerli_mi, temizle
from src.ocr import oku
from src.on_isleme import buyut, gri, kes, kontrast, siyah_beyaz
from src.plaka_oku import plaka_bul, plaka_oku
from src.zenodo import fotograflar, oku_foto

YONTEMLER = {
    "olduğu gibi": lambda p: p,
    "büyütülmüş": buyut,
    "gri": lambda p: gri(buyut(p)),
    "kontrast": lambda p: kontrast(buyut(p)),
    "siyah-beyaz": lambda p: siyah_beyaz(buyut(p)),
}


def uzaklik(a, b):
    """Levenshtein: a'yı b yapmak için kaç karakter ekle/sil/değiştir gerekir?"""
    onceki = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        simdiki = [i]
        for j, y in enumerate(b, 1):
            simdiki.append(min(onceki[j] + 1, simdiki[-1] + 1, onceki[j - 1] + (x != y)))
        onceki = simdiki
    return onceki[-1]


def skor(dogru, okunan):
    tam = sum(d == o for d, o in zip(dogru, okunan)) / len(dogru)
    hata = sum(uzaklik(d, o) for d, o in zip(dogru, okunan)) / sum(map(len, dogru))
    return {"tam_plaka": round(tam, 3), "karakter_hatasi": round(hata, 3)}


def main():
    rapor = Path("reports")
    veri = [oku_foto(f) for f in fotograflar()]
    random.seed(42)
    random.shuffle(veri)
    yari = len(veri) // 2
    ayar, test = veri[:yari], veri[yari:]
    print(f"Ayar: {len(ayar)} | test: {len(test)}")

    # 1) AYAR: hangi ön işleme daha iyi?
    dogru = [d for _, _, d in ayar]
    satirlar = []
    for ad, islem in YONTEMLER.items():
        okunan = [duzelt(oku(islem(kes(r, k)))[0])[0] for r, k, _ in ayar]
        satirlar.append({"yontem": ad, **skor(dogru, okunan)})
    tablo = pd.DataFrame(satirlar)
    tablo.to_csv(rapor / "on_isleme_karsilastirma.csv", index=False)
    print(tablo.to_string(index=False), "\n")

    # AYAR: plaka bulma eşiği ne olsun? (kaç fotoğrafta en az bir kutu var)
    bulma = [max((g for _, g in plaka_bul(r, guven=0.05)), default=0) for r, _, _ in ayar]
    for esik in [0.05, 0.10, 0.25, 0.50]:
        print(f"bulma eşiği {esik:.2f}: {sum(g >= esik for g in bulma)}/{len(ayar)} fotoğraf")
    print()

    # 2) TEST: adım adım (seçilen yöntem: olduğu gibi)
    dogru = [d for _, _, d in test]
    ham = [temizle(oku(kes(r, k))[0]) for r, k, _ in test]
    kuralli = [duzelt(y)[0] for y in ham]
    sonuc = [plaka_oku(r) for r, _, _ in test]
    son = [s[0]["plaka"] if s else "" for s in sonuc]
    tablo = pd.DataFrame([
        {"adim": "OCR (yer verilmiş)", **skor(dogru, ham)},
        {"adim": "OCR + kurallar (yer verilmiş)", **skor(dogru, kuralli)},
        {"adim": "baştan sona", **skor(dogru, son)},
    ])
    tablo.to_csv(rapor / "okuma_sonuclari.csv", index=False)
    print(tablo.to_string(index=False), "\n")

    # 3) Sistem ne zaman güvenilir?
    print("Plaka bulunamayan foto:", sum(not s for s in sonuc))
    print("Kurala uymayan sonuç  :", sum(not gecerli_mi(o) for o in son))
    satirlar = []
    for esik in [0, 0.8, 0.9, 0.95]:
        kabul = [(d, s[0]) for d, s in zip(dogru, sonuc)
                 if s and s[0]["gecerli"] and s[0]["okuma_guven"] >= esik]
        satirlar.append({"guven_esigi": esik, "kabul_edilen": round(len(kabul) / len(test), 3),
                         "kabulde_dogru": round(sum(d == s["plaka"] for d, s in kabul)
                                                / max(1, len(kabul)), 3)})
    tablo = pd.DataFrame(satirlar)
    tablo.to_csv(rapor / "guven_esigi.csv", index=False)
    print(tablo.to_string(index=False))

    Path("outputs").mkdir(exist_ok=True)
    pd.DataFrame({"dogru": dogru, "ocr": ham, "kurallar": kuralli, "bastan_sona": son}
                 ).to_csv("outputs/okuma_ayrinti.csv", index=False)


if __name__ == "__main__":
    main()
