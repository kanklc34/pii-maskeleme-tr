import json

from pii_maske.corpus import degerlendir_uygunluk, denetle, rapor_yaz, yukle


def _satir(metin, parca=None, kategori=None):
    if parca is None:
        return {"text": metin, "label": []}
    b = metin.index(parca)
    return {"text": metin, "label": [{"category": kategori, "start": b, "end": b + len(parca)}]}


def test_denetim(tmp_path):
    satirlar = [
        _satir("TC 10000000146 girildi", "10000000146", "tckn"),
        _satir("TC 12345678901 girildi", "12345678901", "tckn"),     # geçersiz
        _satir("TC 111111***10 girildi", "111111***10", "tckn"),     # maskeli
        _satir("Ara 0539-101-20-30'a", "0539-101-20-30", "private_phone"),
        _satir("Ara 0212 123 45 67", "0212 123 45 67", "private_phone"),   # sabit hat
        _satir("Vergi no 1421978094 tanimlandi", "1421978094", "vkn"),
        _satir("Hesap 98765432109 acildi", "98765432109", "account_number"),
        _satir("Sipariş no 98765432109 açıldı"),                      # etiketsiz 11 haneli
        _satir("Merhaba dünya"),
    ]
    yol = tmp_path / "x.jsonl"
    yol.write_text("\n".join(json.dumps(s, ensure_ascii=False) for s in satirlar), encoding="utf-8")
    s = denetle(yukle(yol))
    assert s["kategori"]["tckn"] == 3 and s["kategori"]["private_phone"] == 2
    assert s["tckn"]["11 hane, geçerli"] == 1
    assert s["tckn"]["11 hane, GEÇERSİZ"] == 1
    assert s["tckn"]["diğer biçim (maskeli vb.)"] == 1
    assert s["tckn_diger_sekiller"][0][0] == "999999***99"
    assert ("9999-999-99-99", 1) in s["telefon_sekilleri"]
    assert s["telefon_cep"] == 1 and s["telefon_cep_degil"] == 1
    assert s["kesme_ekli"]["private_phone"] == 1
    assert s["etiketsiz_ornek"] == 2
    assert s["etiketsiz_11_hane"]["gecersiz"] == 1
    assert s["diger_kategori_rakam"] == {"vkn:10 hane": 1, "account_number:11 hane": 1}
    assert s["sablon_sayisi"] <= len(satirlar)
    assert "# Corpus Denetimi" in rapor_yaz(s, "test")
    assert degerlendir_uygunluk(s)
