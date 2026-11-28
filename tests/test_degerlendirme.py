from pii_maske.degerlendirme import degerlendir, metrikler


def _o(metin, parca=None, kat=None):
    if parca is None:
        return {"text": metin, "label": []}
    b = metin.index(parca)
    return {"text": metin, "label": [{"category": kat, "start": b, "end": b + len(parca)}]}


def test_tam_eslesme():
    s = degerlendir([_o("Ara 0532 123 45 67 lütfen", "0532 123 45 67", "private_phone")])
    r = s["etiket"]["TELEFON"]
    assert (r["gold"], r["pred"], r["tp_tam"], r["tp_ort"]) == (1, 1, 1, 1)
    assert metrikler(r)["f1"] == 1.0


def test_sinir_farki_tam_da_hata_ortusmede_dogru():
    # etiket "tel: " önekini de kapsıyor, kalıp yalnızca numarayı buluyor
    s = degerlendir([_o("Ara tel: 0532 123 45 67 lütfen", "tel: 0532 123 45 67", "private_phone")])
    r = s["etiket"]["TELEFON"]
    assert r["tp_tam"] == 0 and r["tp_ort"] == 1
    assert r["sinir"][0] == ("tel: 0532 123 45 67", "0532 123 45 67")


def test_parantezli_yazim_artik_tam_eslesir():
    s = degerlendir([_o("Ara 0 (532) 123 45 67 lütfen", "0 (532) 123 45 67", "private_phone")])
    assert s["etiket"]["TELEFON"]["tp_tam"] == 1


def test_saglama_toplami_yanlis_alarmi_azaltir():
    veri = [_o("Sipariş 12345678901 açıldı")]
    assert degerlendir(veri, "saglama")["etiket"]["TC_KIMLIK"]["pred"] == 0
    kapali = degerlendir(veri, "bicim")["etiket"]["TC_KIMLIK"]
    assert kapali["pred"] == 1 and kapali["fp_neden"]["etiketsiz yerde yakaladı"] == 1


def test_saglama_toplami_anmayi_dusurur_nedeni_kaydedilir():
    veri = [_o("TC 12345678901 girildi", "12345678901", "tckn")]   # etiketli ama geçersiz (corpus'taki durum)
    r = degerlendir(veri, "saglama")["etiket"]["TC_KIMLIK"]
    assert r["tp_tam"] == 0 and r["fn_neden"]["sağlama toplamı reddetti"] == 1


def test_maskeli_tc_anmadan_cikar():
    s = degerlendir([_o("TC 1000*****46 girildi", "1000*****46", "tckn")])
    assert s["maskeli_haric"] == 1 and s["etiket"]["TC_KIMLIK"]["gold"] == 0


def test_baska_kategoriyle_karisma():
    s = degerlendir([_o("Kayit 5044224852 tanimlandi", "5044224852", "vkn")])   # "vergi no" ibaresi yok
    assert s["etiket"]["TELEFON"]["fp_neden"]["başka kategoriyle karışma: vkn"] == 1
    s2 = degerlendir([_o("Vergi no 5044224852 tanimlandi", "5044224852", "vkn")])  # ibare var: kural kurtarır
    assert s2["etiket"]["TELEFON"]["pred"] == 0


def test_baglam_modu_etiketli_gecersiz_tc_yi_kurtarir():
    veri = [_o("TC kimlik no 12345678901 girildi", "12345678901", "tckn")]
    assert degerlendir(veri, "saglama")["etiket"]["TC_KIMLIK"]["tp_tam"] == 0
    assert degerlendir(veri, "baglam")["etiket"]["TC_KIMLIK"]["tp_tam"] == 1


def test_gurultulu_eposta_etiketi_anmadan_cikar():
    s = degerlendir([_o("Adres 05518889900 yazıldı", "05518889900", "private_email")])
    assert s["gurultulu_eposta"] == 1 and s["etiket"]["E_POSTA"]["gold"] == 0
    assert s["etiket"]["TELEFON"]["fp_neden"]["başka kategoriyle karışma: etiket_gurultusu"] == 1


def test_eposta_noktasiz_alan_adi_nedeni():
    s = degerlendir([_o("Mail berk-sahin2024@lab yazdı", "berk-sahin2024@lab", "private_email")])
    assert s["etiket"]["E_POSTA"]["fn_neden"]["alan adında nokta yok (ör. @lab)"] == 1


def test_sifirla_baslayan_tc_nedeni():
    s = degerlendir([_o("TC 062 197 388 14 girildi", "062 197 388 14", "tckn")], "bicim")
    assert "0 ile başlıyor (geçersiz TC, etiket gürültüsü)" in s["etiket"]["TC_KIMLIK"]["fn_neden"]


def test_bulunamayan_epostanin_icindeki_telefon_nedeni():
    # alan adında nokta yok: e-posta kalıbı bulamaz, yerel kısımdaki 11 hane telefon sanılır
    s = degerlendir([_o("Adres 05216916557@test yazıldı", "05216916557@test", "private_email")])
    assert s["etiket"]["TELEFON"]["fp_neden"]["başka kategoriyle karışma: E_POSTA"] == 1
