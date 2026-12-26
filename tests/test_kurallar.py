import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.kurallar import bicimle, duzelt, gecerli_mi, temizle  # noqa: E402


@pytest.mark.parametrize("plaka", ["34ABC123", "31AB1234", "06A1234", "81ZZ999", "01ABC12"])
def test_gecerli(plaka):
    assert gecerli_mi(plaka)


@pytest.mark.parametrize("plaka", ["82ABC123", "00AB123", "34QX123", "34ABCD12", "ABC123", ""])
def test_gecersiz(plaka):
    assert not gecerli_mi(plaka)


@pytest.mark.parametrize("okunan, beklenen", [
    ("34 ABC 123", "34ABC123"),
    ("3A ABC 123", "34ABC123"),      # A yerine 4
    ("O6 AB 1234", "06AB1234"),      # O yerine 0
    ("34 A8C 123", "34ABC123"),      # 8 yerine B
    ("TR 31 AB 123", "31AB123"),     # TR yazısı atılır
    ("34-abc-12S", "34ABC125"),
    ("L06GKS42", "06GKS42"),         # baştaki fazlalık (mavi bant) atılır
    ("06TMA10|", "06TMA10"),
    ("106AV20287", "06AV2028"),      # iki uçtaki fazlalık atılır
])
def test_duzelt(okunan, beklenen):
    assert duzelt(okunan) == (beklenen, True)


def test_duzeltilemeyen_oldugu_gibi_kalir():
    assert duzelt("MERHABA") == ("MERHABA", False)


def test_temizle_ve_bicimle():
    assert temizle(" 34·ğı-1 ") == "34GI1"
    assert bicimle("34ABC123") == "34 ABC 123"
