import pytest

from pii_maske import bul, maskele
from pii_maske.dogrulama import tckn_gecerli

# --- TC kimlik ---------------------------------------------------------------

def test_tc_gecerli_yakalanir():
    assert maskele("TC: 10000000146 kayıtlı") == "TC: [TC_KIMLIK] kayıtlı"


@pytest.mark.parametrize("yazim", ["100 000 001 46", "100-000-001-46"])
def test_tc_gruplu_yazim(yazim):
    assert [e.etiket for e in bul(f"No {yazim} girildi")] == ["TC_KIMLIK"]


def test_tc_kesme_isaretli_ek():
    assert maskele("10000000146'ya baktım") == "[TC_KIMLIK]'ya baktım"


def test_saglama_toplami_yanlis_pozitifi_eler():
    metin = "Sipariş no 12345678901 açıldı"       # 11 hane ama geçerli TC değil
    assert bul(metin, "saglama") == []
    assert bul(metin, "baglam") == []             # yakında TC ipucu yok
    assert [e.etiket for e in bul(metin, "bicim")] == ["TC_KIMLIK"]   # yalnızca biçim: yanlış alarm


def test_baglam_modu_ipucu_varsa_gecersiz_sayiyi_da_yakalar():
    assert [e.etiket for e in bul("TC kimlik no: 12345678901", "baglam")] == ["TC_KIMLIK"]
    assert [e.etiket for e in bul("12345678901 numaralı kimlik", "baglam")] == ["TC_KIMLIK"]
    assert [e.etiket for e in bul("T.C. No 12345678901", "baglam")] == ["TC_KIMLIK"]
    assert [e.etiket for e in bul("TCKN: 12345678901", "baglam")] == ["TC_KIMLIK"]
    assert bul("TC kimlik no: 12345678901", "saglama") == []        # sıkı modda hâlâ reddedilir


def test_baglam_ipucu_buyuk_harf_turkce():
    assert [e.etiket for e in bul("KİMLİK NO 12345678901", "baglam")] == ["TC_KIMLIK"]


def test_baglam_ipucu_uzakta_ise_etkisiz():
    metin = "TC ile ilgili toplantı bitti. " + "x" * 60 + " sipariş 12345678901"
    assert bul(metin, "baglam") == []


def test_tc_serbest_gruplama():
    for yazim in ["52082-685-179", "190-1591-7580", "1000 0000 146"]:
        assert [e.etiket for e in bul(f"TC {yazim} girildi", "bicim")] == ["TC_KIMLIK"]


def test_eski_bool_bayragi_calisir():
    assert bul("Sipariş no 12345678901", True) == []
    assert len(bul("Sipariş no 12345678901", False)) == 1


def test_gecersiz_mod_hata_verir():
    with pytest.raises(ValueError):
        bul("x", "yanlis")


def test_tc_12_hane_yakalanmaz():
    assert bul("Sayı 100000001460 yazıldı", "bicim") == []


# --- Öncelik / çakışma -----------------------------------------------------------

def test_telefon_11_hane_tc_sanilmaz():
    # 05321234567: 0 ile başlıyor, TC olamaz; telefon olarak yakalanmalı (sağlama kapalıyken bile)
    assert [e.etiket for e in bul("Ara 05321234567 lütfen", "bicim")] == ["TELEFON"]


def test_11_hane_5_ile_baslayan_telefon_degil():
    metin = "No 53212345678 girildi"             # telefonun fazlası değil, 11 haneli sayı
    assert [e.etiket for e in bul(metin, "bicim")] == ["TC_KIMLIK"]
    assert bul(metin, "saglama") == []


def test_eposta_icindeki_telefon_ayri_yakalanmaz():
    metin = "Yaz: 05321234567@mail.com adresine"
    assert [e.etiket for e in bul(metin)] == ["E_POSTA"]


# --- E-posta ---------------------------------------------------------------------

@pytest.mark.parametrize("adres", [
    "ali.veli@example.com", "ayse_yilmaz+iş@mail.example.com.tr", "çağrı@ünv.edu.tr", "a1@b.io",
])
def test_eposta_yakalanir(adres):
    assert [e.metin for e in bul(f"Yaz {adres} adresine")] == [adres]


def test_eposta_cumle_sonu_noktasi_disarida():
    e = bul("Adres ali@example.com.")[0]
    assert e.metin == "ali@example.com"


def test_eposta_kesme_isaretli_ek():
    assert maskele("ali@example.com'a yazdı") == "[E_POSTA]'a yazdı"


@pytest.mark.parametrize("metin", ["@kullanici etiketlendi", "ali@ yazdı", "fiyat 5@3 oldu"])
def test_eposta_olmayanlar(metin):
    assert bul(metin) == []
