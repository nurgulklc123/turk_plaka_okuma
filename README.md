# Türk Plakası Okuma

Araç fotoğrafındaki plakayı bulan, okuyan ve Türk plaka kurallarıyla düzelten uçtan uca bir görüntü işleme projesi.

![Arayüz](reports/figures/arayuz.png)

## Nasıl çalışıyor?

```
fotoğraf -> plakayı bul (YOLO11n) -> kes -> oku (PaddleOCR) -> kurallarla düzelt -> 06 AC 7127
```

1. **Bulma:** COCO ile eğitilmiş YOLO11n modeline plakaları öğrettim (ince ayar).
2. **Okuma:** PaddleOCR'ın hazır okuma modeli, RapidOCR paketiyle. Plakanın yeri zaten bilindiği için yazı arama aşaması kapalı.
3. **Düzeltme:** Türk plakası 2 rakam + 1-3 harf + 2-5 rakamdır. Harf yerinde rakam varsa benzeriyle değişir (`34 A8C 123` -> `34 ABC 123`), mavi bandın yol açtığı fazladan karakter atılır (`L06GKS42` -> `06GKS42`).

## Sonuçlar

**Plakayı bulma** (eğitimde görülmemiş 286 Kaggle fotoğrafı)

| Precision | Recall | mAP50 | mAP50-95 |
|---|---|---|---|
| 0,993 | 0,982 | 0,988 | 0,817 |

**Plakayı okuma** (başka bir veri seti olan Zenodo'dan 125 test fotoğrafı)

| Adım | Tamamı doğru okunan plaka | Karakter hatası |
|---|---|---|
| OCR (plaka yeri elle verilmiş) | %74,4 | %10,0 |
| OCR + kurallar (plaka yeri elle verilmiş) | %77,6 | %9,0 |
| **Baştan sona** (plakayı da model buluyor) | **%79,2** | %11,7 |

Baştan sona sonucun daha yüksek olması şaşırtıcı görünebilir: veri setinde elle çizilmiş bazı kutular kaymış, modelin kutuları plakaya daha iyi oturuyor.

Sonuç kurala uyuyorsa (fotoğrafların %86,4'ü) okunan plaka %91,7 doğru.

## Öğrendiklerim

- **Ön işleme her zaman işe yaramaz.** Büyütme, gri ton, kontrast ve siyah-beyazı 124 ayar fotoğrafında denedim. En iyisi plakaya hiç dokunmamak oldu (%82,3), siyah-beyaz %51,6'ya düşürdü.
- **Test verisi de yanlış olabilir.** Yanlış görünen okumalara gözle bakınca 8 fotoğrafın dosya adının hatalı, 1 fotoğrafın kopya olduğunu gördüm. Liste `src/zenodo.py` içinde. Düzeltmeseydim baştan sona sonuç %78,4 çıkacaktı.
- **Bir veri setindeki başarı diğerine aynen taşınmaz.** Bulma modeli Kaggle'da plakaların %98'ini bulurken Zenodo'da 125 fotoğrafın 12'sinde hiç plaka bulamadı.

## Sınırlar

- Uzak, bulanık, karanlık ve çok eğik plakalarda hata artıyor.
- Kurallar harfi harfle karıştırmayı (`V` / `Y`) fark edemez.
- Yalnızca standart sivil plaka biçimi destekleniyor.
- Okuma testi 125 fotoğraflık; bir fotoğraf sonucu 0,8 puan değiştirir.

## Kurulum

```bash
git clone https://github.com/nurgulklc123/turk_plaka_okuma.git
cd turk_plaka_okuma
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

```bash
streamlit run app/app.py            # arayüz
python -m src.plaka_oku foto.jpg    # tek fotoğraf
python -m pytest tests              # kural testleri
```

Eğitimi ve ölçümü tekrarlamak için veri setleri gerekir (`data/raw/kaggle`, `data/raw/zenodo`):

```bash
python src/kontrol.py               # resim-etiket kontrolü
python src/veri_hazirla.py          # temizleme ve bölme
python src/egit.py                  # eğitim (Mac / MPS)
python -m src.degerlendir           # okuma ölçümü
```

## Klasörler

| Yer | İçerik |
|---|---|
| `src/` | veri hazırlama, eğitim, okuma, kurallar, ölçüm |
| `app/` | Streamlit arayüzü |
| `notebooks/` | veri tanıma, ön işleme, OCR denemeleri |
| `reports/` | sonuç tabloları ve görseller |
| `models/plaka.pt` | eğitilmiş plaka bulma modeli |

## Veri

- Eğitim: Kaggle'dan 1955 etiketli araç fotoğrafı. 15 kopya fotoğraf ve 8 bozuk kutu temizlendikten sonra eğitim / doğrulama / test = 1355 / 299 / 286.
- Okuma testi: Zenodo, *Turkish License Plate 250*. Yalnızca ticari olmayan akademik kullanım içindir.

Veri setleri repoda yoktur. Plaka kişisel veri sayılabileceği için arayüzde plakayı gizleyip indirme seçeneği vardır.
