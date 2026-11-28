"""Bulma ve maskeleme işlevleri."""
from dataclasses import dataclass

from .kaliplar import KALIPLAR

TC_MODLARI = ("saglama", "baglam", "bicim")


@dataclass(frozen=True)
class Eslesme:
    """Bulunan bir kişisel veri: hangi etiket, metinde nerede, ne yazıyor."""
    etiket: str
    baslangic: int   # karakter indeksi (dahil)
    bitis: int       # karakter indeksi (hariç), corpus etiketleriyle aynı biçim
    metin: str


def tc_modu(tc_mod):
    """True -> "saglama", False -> "bicim" (eski bayrak uyumu); aksi halde geçerli bir mod adı olmalı."""
    if tc_mod is True:
        return "saglama"
    if tc_mod is False:
        return "bicim"
    if tc_mod not in TC_MODLARI:
        raise ValueError(f"tc_mod {TC_MODLARI} içinden biri olmalı, gelen: {tc_mod!r}")
    return tc_mod


def bul(metin, tc_mod="baglam"):
    """Metindeki eşleşmeleri başlangıç sırasına göre döndürür.

    tc_mod: TC'nin nasıl doğrulanacağı ("saglama" | "baglam" | "bicim"), bkz. kaliplar.py.
    TC doğrulama modlarının karşılaştırması (S3) bu parametreyle yapılır.

    Çakışma kuralı: kalıplar öncelik sırasıyla (KALIPLAR listesi) işlenir;
    bir eşleşme, daha öncelikli bir eşleşmenin üstüne biniyorsa atılır.
    """
    tc_mod = tc_modu(tc_mod)
    kabul = []
    for kalip in KALIPLAR:
        for m in kalip.regex.finditer(metin):
            if not kalip.kontrol(metin, m, tc_mod):
                continue
            if any(m.start() < e.bitis and e.baslangic < m.end() for e in kabul):
                continue   # daha öncelikli bir eşleşmeyle çakışıyor
            kabul.append(Eslesme(kalip.etiket, m.start(), m.end(), m.group()))
    return sorted(kabul, key=lambda e: e.baslangic)


def maskele(metin, tc_mod="baglam"):
    """Bulunan her eşleşmeyi [ETIKET] ile değiştirir."""
    parcalar, onceki = [], 0
    for e in bul(metin, tc_mod):
        parcalar.append(metin[onceki:e.baslangic])
        parcalar.append(f"[{e.etiket}]")
        onceki = e.bitis
    parcalar.append(metin[onceki:])
    return "".join(parcalar)
