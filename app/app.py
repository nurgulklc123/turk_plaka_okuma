"""Türk plakası okuma arayüzü.

Sözde kod:
    kullanıcı fotoğraf yükler -> plakayı bul, oku, düzelt
    kutulu fotoğrafı, kesilen plakayı, okunan yazıyı göster
    isterse plakası gizlenmiş fotoğrafı indirsin

Çalıştırma (proje klasöründe):  streamlit run app/app.py
"""
import sys
from pathlib import Path

import cv2
import numpy as np
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.kurallar import bicimle  # noqa: E402
from src.plaka_oku import MODEL, plaka_oku  # noqa: E402

st.set_page_config(page_title="Türk Plakası Okuma", layout="wide")
st.title("Türk Plakası Okuma")
st.caption("YOLO11n plakayı bulur, PaddleOCR okur, Türk plaka kuralları düzeltir.")

if not MODEL.exists():
    st.error("Model bulunamadı: models/plaka.pt. README'deki kurulum adımlarına bak.")
    st.stop()

dosya = st.file_uploader("Araç fotoğrafı yükle", type=["jpg", "jpeg", "png"])
if dosya is None:
    st.info("Başlamak için plakası görünen bir araç fotoğrafı yükle.")
    st.stop()

resim = cv2.imdecode(np.frombuffer(dosya.getvalue(), np.uint8), cv2.IMREAD_COLOR)
if resim is None:
    st.error("Fotoğraf açılamadı.")
    st.stop()

with st.spinner("Plaka okunuyor..."):
    sonuclar = plaka_oku(resim)

if not sonuclar:
    st.warning("Plaka bulunamadı. Daha yakından çekilmiş bir fotoğraf dene.")
    st.stop()

cizili, gizli = resim.copy(), resim.copy()
for s in sonuclar:
    x1, y1, x2, y2 = s["kutu"]
    cv2.rectangle(cizili, (x1, y1), (x2, y2), (0, 200, 0), max(2, resim.shape[1] // 300))
    bolge = gizli[y1:y2, x1:x2]
    if bolge.size:                           # plakayı 8x2 kareye indirip geri büyüt: okunmaz olur
        kucuk = cv2.resize(bolge, (8, 2), interpolation=cv2.INTER_AREA)
        gizli[y1:y2, x1:x2] = cv2.resize(kucuk, (x2 - x1, y2 - y1),
                                         interpolation=cv2.INTER_NEAREST)

sol, sag = st.columns([3, 2])
sol.image(cizili, channels="BGR")
for s in sonuclar:
    sag.image(s["resim"], channels="BGR", width=320)
    sag.metric("Plaka", bicimle(s["plaka"]) or "okunamadı")
    if s["gecerli"]:
        sag.success("Türk plaka kuralına uyuyor")
    else:
        sag.warning("Kurala uymuyor, gözle kontrol et")
    sag.caption(f"OCR'ın ilk okuduğu: {s['ham'] or '-'} · bulma güveni %{s['bulma_guven'] * 100:.0f}"
                f" · okuma güveni %{s['okuma_guven'] * 100:.0f}")

_, veri = cv2.imencode(".jpg", gizli)
sag.download_button("Plakası gizlenmiş fotoğrafı indir", veri.tobytes(), "gizli.jpg", "image/jpeg")
