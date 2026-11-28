"""Telefon kalıbı testleri: hem yakalanması hem yakalanmaması gerekenler."""
import pytest

from pii_maske import bul, maskele

YAKALANMALI = [
    "Beni 0532 123 45 67 numarasından ara",
    "Beni 0532-123-45-67 numarasından ara",
    "Beni 05321234567 numarasından ara",
    "Beni 0532.123.45.67 numarasından ara",
    "Beni +90 532 123 45 67 numarasından ara",
    "Beni +905321234567 numarasından ara",
    "Beni (532) 123 45 67 numarasından ara",
    "Beni 0 (532) 123 45 67 numarasından ara",     # corpus'ta çok görülen yazım
    "0532 123 45 67'ye mesaj attı",        # kesme işaretli ek
    "0532 123 45 67'li hat kapandı",       # kesme işaretli ek
]

YAKALANMAMALI = [                          # yanlış alarm testleri
    "Doğum tarihi 12.05.1992 olarak kayıtlı",
    "Tutar 5.321.234,50 TL ödendi",
    "TC kimlik no 53212345678 sisteme girildi",   # 11 haneli, 5 ile başlıyor
    "Sipariş no 1234567890 oluşturuldu",
    "Sabit hat 0212 123 45 67 arandı",            # sabit hat bilinçli kapsam dışı
]


@pytest.mark.parametrize("metin", YAKALANMALI)
def test_yakalanmali(metin):
    assert len([e for e in bul(metin) if e.etiket == "TELEFON"]) == 1


@pytest.mark.parametrize("metin", YAKALANMAMALI)
def test_yakalanmamali(metin):
    assert [e for e in bul(metin) if e.etiket == "TELEFON"] == []


def test_maskeleme_ek_korunur():
    assert maskele("0532 123 45 67'ye yazdı") == "[TELEFON]'ye yazdı"


def test_konum_dogru():
    m = "Ara: 0532 123 45 67 lütfen"
    e = bul(m)[0]
    assert m[e.baslangic:e.bitis] == "0532 123 45 67"


def test_baslangic_0_parantezli_yazim_tam_yakalanir():
    m = "Ara: 0 (532) 123 45 67 lütfen"
    e = bul(m)[0]
    assert m[e.baslangic:e.bitis] == "0 (532) 123 45 67"


def test_vkn_vergi_no_ibaresi_telefon_sayilmaz():
    assert bul("Vergi no 5044224852 tanımlandı") == []
    assert bul("Firma VKN: 5044224852") == []
    assert [e.etiket for e in bul("Ara 5044224852 lütfen")] == ["TELEFON"]            # ibare yoksa telefon
    assert [e.etiket for e in bul("Vergi dairesi telefonu 0532 123 45 67")] == ["TELEFON"]   # ibare hemen önünde değil
