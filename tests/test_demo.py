import http.client
import json
import threading

import pytest

from pii_maske.demo import hesapla, sunucu_olustur


def test_hesapla_parcalar_metni_birlestirir():
    metin = "Ara 0532 123 45 67 lütfen"
    s = hesapla(metin)["modlar"]["baglam"]
    assert "".join(p["t"] for p in s["parcalar"]) == metin
    assert s["maskeli"] == "Ara [TELEFON] lütfen"
    assert [p["etiket"] for p in s["parcalar"]] == [None, "TELEFON", None]


def test_modlar_farkli_sonuc_verir():
    siparis = hesapla("Sipariş no 12345678901 oluşturuldu.")["modlar"]
    assert [len(siparis[m]["eslesmeler"]) for m in ("saglama", "baglam", "bicim")] == [0, 0, 1]
    tc = hesapla("TC kimlik no: 12345678901 girildi.")["modlar"]
    assert [len(tc[m]["eslesmeler"]) for m in ("saglama", "baglam", "bicim")] == [0, 1, 1]


def test_baglam_penceresi_cumle_sinirini_tanimaz():
    # BİLİNEN SINIR: ilk sayı da sağdaki 30 karakter içindeki "TC kimlik" ipucundan yararlanır.
    m = hesapla("Sipariş no 12345678901 oluşturuldu. TC kimlik no: 12345678901 girildi.")["modlar"]["baglam"]
    assert len(m["eslesmeler"]) == 2


@pytest.fixture()
def sunucu():
    srv = sunucu_olustur(0)   # 0: boş bir port seç
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_address[1]
    srv.shutdown()
    srv.server_close()


def _istek(port, yontem, yol, govde=None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.request(yontem, yol, body=govde, headers={"Content-Type": "application/json"})
    r = c.getresponse()
    return r.status, r.read().decode("utf-8")


def test_sayfa_ve_api(sunucu):
    durum, sayfa = _istek(sunucu, "GET", "/")
    assert durum == 200 and "Türkçe PII Maskeleme" in sayfa
    durum, yanit = _istek(sunucu, "POST", "/api/maskele", json.dumps({"metin": "ali@example.com"}))
    assert durum == 200
    assert json.loads(yanit)["modlar"]["baglam"]["maskeli"] == "[E_POSTA]"


def test_hatali_istek(sunucu):
    assert _istek(sunucu, "POST", "/api/maskele", "{}")[0] == 400
    assert _istek(sunucu, "POST", "/api/maskele", json.dumps({"metin": "x" * 20001}))[0] == 400
    assert _istek(sunucu, "GET", "/yok")[0] == 404
