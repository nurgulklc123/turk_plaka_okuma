import cv2


def kes(resim, kutu, pay=0.05):
    x1, y1, x2, y2 = kutu
    px = int((x2 - x1) * pay)            # sağa sola eklenecek pay
    py = int((y2 - y1) * pay)            # yukarı aşağı eklenecek pay
    h, w = resim.shape[:2]
    ust, alt = max(0, y1 - py), min(h, y2 + py)
    sol, sag = max(0, x1 - px), min(w, x2 + px)
    return resim[ust:alt, sol:sag]       # önce satırlar (y), sonra sütunlar (x)


def buyut(plaka, hedef=96):
    h, w = plaka.shape[:2]
    if h >= hedef:                       # zaten büyükse dokunma
        return plaka
    oran = hedef / h
    return cv2.resize(plaka, None, fx=oran, fy=oran, interpolation=cv2.INTER_CUBIC)
def gri(plaka):
    return cv2.cvtColor(plaka, cv2.COLOR_BGR2GRAY)


def kontrast(plaka):
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))   # 8x8 kareye böl
    return clahe.apply(gri(plaka))


def siyah_beyaz(plaka):
    _, sonuc = cv2.threshold(gri(plaka), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return sonuc