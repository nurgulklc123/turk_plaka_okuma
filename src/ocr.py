import cv2
from rapidocr import RapidOCR

okuyucu = RapidOCR()                     # modeli bir kez yükle, her plakada değil


def oku(plaka):
    if plaka.ndim == 2:                  # gri resimse 3 kanala çevir
        plaka = cv2.cvtColor(plaka, cv2.COLOR_GRAY2BGR)
    sonuc = okuyucu(plaka, use_det=False, use_cls=False)
    if not sonuc.txts:                   # hiçbir şey okuyamadıysa
        return "", 0.0
    return sonuc.txts[0], float(sonuc.scores[0])