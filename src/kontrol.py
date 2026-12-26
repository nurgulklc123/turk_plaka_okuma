#veri seti kontrolu etiketsiz resim var mı diye kontrol edildi
from pathlib import Path

for ad in ["kaggle", "zenodo"]:
    klasor = Path("data/raw") / ad

    resimler = set()
    for dosya in klasor.rglob("*"):
        if dosya.suffix.lower() == ".jpg" and "_bbox" not in dosya.stem:
            resimler.add(dosya.stem)

    etiketler = set()
    for dosya in klasor.rglob("*.txt"):
        etiketler.add(dosya.stem)

    print(ad)
    print("  resim :", len(resimler))
    print("  etiket:", len(etiketler))
    print("  etiketsiz resim:", len(resimler - etiketler))
