import pytest

from pii_maske.dogrulama import tckn_gecerli


@pytest.mark.parametrize("sayi", ["10000000146", "11111111110"])
def test_gecerli(sayi):
    assert tckn_gecerli(sayi)


@pytest.mark.parametrize("sayi", [
    "12345678901",   # sağlama toplamı tutmuyor
    "01234567890",   # 0 ile başlıyor
    "1234567890",    # 10 hane
    "123456789012",  # 12 hane
    "1000000014a",   # rakam olmayan karakter
])
def test_gecersiz(sayi):
    assert not tckn_gecerli(sayi)
