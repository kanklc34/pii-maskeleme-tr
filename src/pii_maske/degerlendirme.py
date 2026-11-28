"""
Ölçüm: aracın bulduklarını etiketli (gold) veriyle karşılaştırır.

İki eşleşme ölçütü yan yana hesaplanır:
  TAM   : etiket aynı VE başlangıç/bitiş aynı (sıkı, ana ölçüt)
  ÖRTÜŞME: etiket aynı VE aralıklar kesişiyor (gevşek; sınır farkını görmek için)
Aradaki fark "sınır hatası" demektir (ör. etikette `0 (532) 123 45 67`, kalıp `(532) 123 45 67` bulur).

Tanımlar:  Kesinlik = TP/(TP+FP)   Anma = TP/(TP+FN)   F1 = 2·K·A/(K+A)
Kapsam: TELEFON, TC_KIMLIK, E_POSTA. Diğer corpus kategorileri (vkn, iban...) bizim için "başka kategori":
bir tahmin onlarla çakışırsa yanlış alarm sayılır ve nedeni bu şekilde kaydedilir.
Maskeli TC'ler (`1000*****46`) zaten maskelenmiş yazım olduğu için varsayılan olarak anma hesabından çıkarılır.
"""
import re
from collections import Counter, defaultdict

from .corpus import KATEGORI_ESLEME, _cep_mi
from .dogrulama import tckn_gecerli
from .maskele import bul

KAPSAM = ("TELEFON", "TC_KIMLIK", "E_POSTA")
TC_DESTEKLENEN = re.compile(r"[1-9](?:[ \u00a0-]?\d){10}")
MAX_ORNEK = 4


def _ort(a, b):
    return a[0] < b[1] and b[0] < a[1]


def _fn_nedeni(etiket, parca, tc_mod):
    """Kaçırılan (FN) bir etiketin muhtemel nedeni (S2 hata analizi)."""
    if etiket == "TC_KIMLIK":
        d = re.sub(r"\D", "", parca)
        if d.startswith("0"):
            return "0 ile başlıyor (geçersiz TC, etiket gürültüsü)"
        if len(d) == 11 and tc_mod == "saglama" and not tckn_gecerli(d):
            return "sağlama toplamı reddetti"
        if len(d) == 11 and tc_mod == "baglam" and not tckn_gecerli(d):
            return "sağlama toplamı reddetti ve yakında bağlam ipucu yok"
        if not TC_DESTEKLENEN.fullmatch(parca):
            return "desteklenmeyen yazım biçimi"
    if etiket == "E_POSTA" and "@" in parca and "." not in parca.split("@", 1)[1]:
        return "alan adında nokta yok (ör. @lab)"
    if etiket == "TELEFON" and not _cep_mi(parca):
        return "cep biçimi değil (etiket gürültüsü / sabit hat)"
    return "diğer"


def degerlendir(ornekler, tc_mod="baglam", maskeli_haric=True):
    s = {e: {"gold": 0, "pred": 0, "tp_tam": 0, "tp_ort": 0, "fp_neden": Counter(), "fn_neden": Counter(),
             "fp_ornek": defaultdict(list), "fn_ornek": defaultdict(list), "sinir": []} for e in KAPSAM}
    maskeli = gurultulu = 0
    for o in ornekler:
        metin = o["text"]
        gold = {e: [] for e in KAPSAM}
        diger = []
        for l in o["label"]:
            c, b, e_ = l["category"], l["start"], l["end"]
            parca = metin[b:e_]
            et = KATEGORI_ESLEME.get(c)
            if et is None:
                diger.append((c, b, e_))
            elif et == "E_POSTA" and "@" not in parca:   # etiket gürültüsü: e-posta etiketi ama içinde @ yok
                gurultulu += 1
                diger.append(("etiket_gurultusu", b, e_))
            elif maskeli_haric and et == "TC_KIMLIK" and "*" in parca:
                maskeli += 1
                diger.append(("maskeli_tckn", b, e_))
            else:
                gold[et].append((b, e_))
        pred = {e: [] for e in KAPSAM}
        for m in bul(metin, tc_mod):
            pred[m.etiket].append((m.baslangic, m.bitis))

        for et in KAPSAM:
            r = s[et]
            g, p = gold[et], sorted(pred[et])
            r["gold"] += len(g)
            r["pred"] += len(p)
            eslesen_g, yanlis_p = set(), []
            for pp in p:
                for i, gg in enumerate(g):
                    if i not in eslesen_g and _ort(pp, gg):
                        eslesen_g.add(i)
                        r["tp_ort"] += 1
                        if pp == gg:
                            r["tp_tam"] += 1
                        elif len(r["sinir"]) < 10:
                            r["sinir"].append((metin[gg[0]:gg[1]], metin[pp[0]:pp[1]]))
                        break
                else:
                    yanlis_p.append(pp)
            for pp in yanlis_p:
                kat = next((c for c, b, e_ in diger if _ort(pp, (b, e_))), None)
                if kat is None:   # kapsamdaki BAŞKA bir etiketin (ör. bulamadığımız bir e-postanın) içinde mi kaldı?
                    kat = next((o for o in KAPSAM if o != et and any(_ort(pp, gg) for gg in gold[o])), None)
                neden = f"başka kategoriyle karışma: {kat}" if kat else "etiketsiz yerde yakaladı"
                r["fp_neden"][neden] += 1
                if len(r["fp_ornek"][neden]) < MAX_ORNEK:
                    r["fp_ornek"][neden].append(metin[pp[0]:pp[1]])
            for i, gg in enumerate(g):
                if i not in eslesen_g:
                    parca = metin[gg[0]:gg[1]]
                    neden = _fn_nedeni(et, parca, tc_mod)
                    r["fn_neden"][neden] += 1
                    if len(r["fn_ornek"][neden]) < MAX_ORNEK:
                        r["fn_ornek"][neden].append(parca)
    return {"etiket": s, "maskeli_haric": maskeli, "gurultulu_eposta": gurultulu,
            "toplam": len(ornekler), "tc_mod": tc_mod}


def metrikler(r, olcut="tam"):
    tp = r["tp_" + olcut]
    fp, fn = r["pred"] - tp, r["gold"] - tp
    k = tp / (tp + fp) if tp + fp else None
    a = tp / (tp + fn) if tp + fn else None
    f = 2 * k * a / (k + a) if k and a else (0.0 if k is not None and a is not None else None)
    return {"tp": tp, "fp": fp, "fn": fn, "kesinlik": k, "anma": a, "f1": f}


def _y(x):
    return "-" if x is None else f"{x:.3f}"


def tablo(sonuc):
    satir = ["| Kategori | Gold | Tahmin | TP | FP | FN | Kesinlik | Anma | F1 | Örtüşmede K / A / F1 |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for et in KAPSAM:
        r = sonuc["etiket"][et]
        t, o = metrikler(r, "tam"), metrikler(r, "ort")
        satir.append(f"| {et} | {r['gold']} | {r['pred']} | {t['tp']} | {t['fp']} | {t['fn']} | "
                     f"{_y(t['kesinlik'])} | {_y(t['anma'])} | {_y(t['f1'])} | "
                     f"{_y(o['kesinlik'])} / {_y(o['anma'])} / {_y(o['f1'])} |")
    return "\n".join(satir)


def hata_analizi(sonuc):
    out = []
    for et in KAPSAM:
        r = sonuc["etiket"][et]
        if not (r["fp_neden"] or r["fn_neden"] or r["sinir"]):
            continue
        out.append(f"### {et}")
        for neden, n in r["fn_neden"].most_common():
            out.append(f"- KAÇIRILDI (FN) ×{n}: {neden}. Örnek: {r['fn_ornek'][neden]}")
        for neden, n in r["fp_neden"].most_common():
            out.append(f"- YANLIŞ ALARM (FP) ×{n}: {neden}. Örnek: {r['fp_ornek'][neden]}")
        if r["sinir"]:
            out.append(f"- SINIR FARKI (tam eşleşmede hata, örtüşmede doğru), ilk örnekler (etiket → kalıp): {r['sinir'][:3]}")
        out.append("")
    return "\n".join(out)


def rapor_yaz(sonuc, baslik):
    out = [f"## {baslik} (TC modu: {sonuc['tc_mod']})", "",
           f"Cümle: {sonuc['toplam']}  |  Anma dışı bırakılan: maskeli TC {sonuc['maskeli_haric']}, "
           f"gürültülü e-posta etiketi (içinde @ yok) {sonuc['gurultulu_eposta']}", "",
           tablo(sonuc), "", hata_analizi(sonuc)]
    return "\n".join(out)
