import json
from pathlib import Path

from pii_maske.dogrulama import tckn_gecerli

YOL = Path(__file__).resolve().parent.parent / "data" / "ozel_test_seti.jsonl"


def _oku():
    return [json.loads(l) for l in YOL.read_text(encoding="utf-8").splitlines() if l.strip()]


def test_boyut_ve_gruplar():
    satirlar = _oku()
    assert len(satirlar) >= 100
    gruplar = {s["grup"].split("/")[0] for s in satirlar}
    assert {"telefon", "tc", "eposta", "coklu", "negatif"} <= gruplar


def test_etiket_konumlari_tutarli():
    for s in _oku():
        for e in s["label"]:
            assert 0 <= e["start"] < e["end"] <= len(s["text"])


def test_etiketli_tc_gecerli_negatif_11_hane_gecersiz():
    for s in _oku():
        for e in s["label"]:
            if e["category"] == "tckn" and s["grup"] != "tc/hatali-kayit":   # hatalı kayıtlar bilerek geçersiz
                assert tckn_gecerli("".join(c for c in s["text"][e["start"]:e["end"]] if c.isdigit()))
        if s["grup"] == "negatif/11hane":
            assert s["label"] == []


def test_hatali_kayit_tc_gercekten_gecersiz():
    for s in _oku():
        if s["grup"] == "tc/hatali-kayit":
            e = s["label"][0]
            assert not tckn_gecerli("".join(c for c in s["text"][e["start"]:e["end"]] if c.isdigit()))
