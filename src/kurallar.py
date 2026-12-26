"""Türk plaka kuralları: OCR'ın okuduğu yazıyı kontrol eder ve düzeltir.

Sözde kod:
    yazıyı temizle (boşluk, tire, nokta at; büyük harfe çevir)
    baştaki TR yazısını at (plakanın mavi bölümünden gelir)
    başta/sonda fazladan 1 karakter olabilir (mavi bant "L", çerçeve "1" okunur):
        atılmış hallerini de aday say
    her adayı olası her biçimde böl: 2 rakam + 1-3 harf + 2-5 rakam
    her bölmede yanlış yerdeki karakteri benzeriyle değiştir (O->0, 8->B ...)
    kurala uyanlardan en az değişiklik isteyeni seç
"""
import re

# Rakam olması gereken yerde görülen harf -> büyük ihtimalle hangi rakam?
HARFTEN_RAKAMA = {"O": "0", "D": "0", "Q": "0", "I": "1", "L": "1", "Z": "2",
                  "A": "4", "S": "5", "G": "6", "T": "7", "B": "8"}
# Harf olması gereken yerde görülen rakam -> büyük ihtimalle hangi harf?
RAKAMDAN_HARFE = {"0": "O", "1": "I", "2": "Z", "4": "A", "5": "S", "6": "G",
                  "7": "T", "8": "B"}
HARFLER = set("ABCDEFGHIJKLMNOPRSTUVYZ")          # Türk plakasında Q, W, X yok

# Harf sayısına göre sondaki rakam sayısı (standart sivil plakalar)
RAKAM_SAYISI = {1: (4, 5), 2: (3, 4), 3: (2, 3)}


def temizle(yazi):
    """Harf ve rakam dışındaki her şeyi atar, Türkçe harfleri sadeleştirir."""
    yazi = yazi.replace("i", "I").replace("ı", "I").upper()
    yazi = yazi.translate(str.maketrans("İÖÜŞÇĞ", "IOUSCG"))
    return re.sub(r"[^A-Z0-9]", "", yazi)


def gecerli_mi(plaka):
    """Yazı Türk plaka kuralına uyuyor mu?"""
    m = re.fullmatch(r"(\d{2})([A-Z]{1,3})(\d{2,5})", plaka)
    if not m:
        return False
    il, harf, rakam = m.groups()
    return (1 <= int(il) <= 81 and set(harf) <= HARFLER
            and len(rakam) in RAKAM_SAYISI[len(harf)])


def _cevir(parca, tablo, uygun):
    """Parçadaki uygunsuz karakterleri çevirir; (yeni yazı, değişiklik sayısı)."""
    yeni, degisen = "", 0
    for k in parca:
        if not uygun(k):
            if k not in tablo:
                return None, 0
            k, degisen = tablo[k], degisen + 1
        yeni += k
    return yeni, degisen


def duzelt(yazi):
    """OCR yazısını plaka kuralına uydurur. (plaka, geçerli mi) döndürür."""
    ham = temizle(yazi)
    if gecerli_mi(ham):                      # zaten kurala uyuyorsa dokunma
        return ham, True

    # (yazı, ceza): baştaki fazlalık sık görülür (mavi bant), cezası düşük;
    # sondaki karakter genelde gerçek bir rakamdır, onu atmanın cezası yüksek
    secenekler = [(ham, 0), (ham[1:], 0.5), (ham[:-1], 1.5), (ham[1:-1], 2)]
    if ham.startswith("TR"):
        secenekler.append((ham[2:], 0.5))

    adaylar = []
    for aday, ceza in secenekler:
        for harf_sayisi, rakamlar in RAKAM_SAYISI.items():
            if len(aday) - 2 - harf_sayisi not in rakamlar:
                continue
            il, d1 = _cevir(aday[:2], HARFTEN_RAKAMA, str.isdigit)
            harf, d2 = _cevir(aday[2:2 + harf_sayisi], RAKAMDAN_HARFE, HARFLER.__contains__)
            rakam, d3 = _cevir(aday[2 + harf_sayisi:], HARFTEN_RAKAMA, str.isdigit)
            if None in (il, harf, rakam):
                continue
            if gecerli_mi(il + harf + rakam):
                adaylar.append((ceza + d1 + d2 + d3, il + harf + rakam))
    if not adaylar:
        return ham, False
    return min(adaylar)[1], True


def bicimle(plaka):
    """34ABC123 -> 34 ABC 123"""
    m = re.fullmatch(r"(\d{2})([A-Z]+)(\d+)", plaka)
    return " ".join(m.groups()) if m else plaka
