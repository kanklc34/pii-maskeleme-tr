"""
Corpus denetimi: indirilen etiketli veri kümesi projenin araştırma sorularına
cevap verebilecek mi? Bunu veriye bakarak kontrol eder.

Beklenen satır biçimi (BTX24):
  {"text": "...", "label": [{"category": "tckn", "start": 36, "end": 47}, ...]}
"""
import json
import re
from collections import Counter

from .dogrulama import tckn_gecerli

# Corpus kategorisi -> bizim etiketimiz
KATEGORI_ESLEME = {
    "private_phone": "TELEFON",
    "tckn": "TC_KIMLIK",
    "private_email": "E_POSTA",
}
KESME = ("'", "\u2019")
ONERILEN_MIN_ORNEK = 100   # kesinlik/anma yorumlanabilsin diye kategori başına en az (önerilen değer)


def yukle(yol):
    """jsonl dosyasını okuyup [{'text':..., 'label':[...]}] listesi döndürür."""
    ornekler = []
    with open(yol, encoding="utf-8") as f:
        for no, satir in enumerate(f, 1):
            if not satir.strip():
                continue
            o = json.loads(satir)
            if "text" not in o or "label" not in o:
                raise ValueError(
                    f"{yol} satır {no}: 'text' ve 'label' alanları bekleniyordu, "
                    f"bulunan alanlar: {list(o)}."
                )
            etiket = o["label"]
            if isinstance(etiket, str):
                etiket = json.loads(etiket)
            ornekler.append({"text": o["text"], "label": etiket})
    return ornekler


def _sekil(parca):
    """Rakamları 9 yapıp biçimi gösterir: '0539-101-20-30' -> '9999-999-99-99'."""
    return re.sub(r"\d", "9", parca)


def _sablon(metin, etiketler):
    """Etiketli kısımları [KATEGORI] ile değiştirip cümle şablonunu çıkarır.
    Benzersiz şablon sayısı azsa veri tekrarlı/üretilmiş demektir."""
    parcalar, onceki = [], 0
    for e in sorted(etiketler, key=lambda x: x["start"]):
        if e["start"] < onceki:
            continue
        parcalar += [metin[onceki:e["start"]], f"[{e['category']}]"]
        onceki = e["end"]
    parcalar.append(metin[onceki:])
    return re.sub(r"\d", "9", "".join(parcalar))


def _cep_mi(parca):
    """Numara cep telefonu biçiminde mi (ülke kodu ve baştaki 0 atılınca 5 ile başlayan 10 hane)?"""
    d = re.sub(r"\D", "", parca)
    if d.startswith("0090"):
        d = d[4:]
    elif len(d) == 12 and d.startswith("90"):
        d = d[2:]
    if d.startswith("0"):
        d = d[1:]
    return len(d) == 10 and d.startswith("5")


def denetle(ornekler):
    kat, kesme_ekli, tc = Counter(), Counter(), Counter()
    tel_sekilleri, tc_diger = Counter(), Counter()
    cep, cep_degil, cep_degil_ornek = 0, 0, []
    diger_rakam = Counter()          # başka kategorilerdeki 10/11 haneli saf rakam dizileri
    diger_11_gecerli = 0
    sablonlar = set()
    etiketsiz = 0
    etiketsiz_11 = {"gecerli": 0, "gecersiz": 0}
    etiketsiz_10 = 0

    for o in ornekler:
        metin, etiketler = o["text"], o["label"]
        sablonlar.add(_sablon(metin, etiketler))
        if not etiketler:
            etiketsiz += 1
        for e in etiketler:
            c = e["category"]
            parca = metin[e["start"]:e["end"]]
            kat[c] += 1
            if metin[e["end"]:e["end"] + 1] in KESME:
                kesme_ekli[c] += 1
            if c == "tckn":
                if re.fullmatch(r"\d{11}", parca):
                    tc["11 hane, geçerli" if tckn_gecerli(parca) else "11 hane, GEÇERSİZ"] += 1
                else:
                    tc["diğer biçim (maskeli vb.)"] += 1
                    tc_diger[_sekil(parca)] += 1
            elif c == "private_phone":
                tel_sekilleri[_sekil(parca)] += 1
                if _cep_mi(parca):
                    cep += 1
                else:
                    cep_degil += 1
                    if len(cep_degil_ornek) < 8:
                        cep_degil_ornek.append(parca)
            elif re.fullmatch(r"\d{10,11}", parca):
                diger_rakam[f"{c}:{len(parca)} hane"] += 1
                if len(parca) == 11 and tckn_gecerli(parca):
                    diger_11_gecerli += 1
        isaretli = [(e["start"], e["end"]) for e in etiketler]
        for m in re.finditer(r"(?<!\d)\d{10,11}(?!\d)", metin):
            if any(b < m.end() and m.start() < s for b, s in isaretli):
                continue
            if len(m.group()) == 11:
                etiketsiz_11["gecerli" if tckn_gecerli(m.group()) else "gecersiz"] += 1
            else:
                etiketsiz_10 += 1

    return {
        "toplam": len(ornekler), "etiketsiz_ornek": etiketsiz, "sablon_sayisi": len(sablonlar),
        "kategori": dict(kat), "kesme_ekli": dict(kesme_ekli),
        "tckn": dict(tc), "tckn_diger_sekiller": tc_diger.most_common(12),
        "telefon_sekilleri": tel_sekilleri.most_common(12),
        "telefon_cep": cep, "telefon_cep_degil": cep_degil, "telefon_cep_degil_ornek": cep_degil_ornek,
        "diger_kategori_rakam": dict(diger_rakam), "diger_kategori_11_gecerli": diger_11_gecerli,
        "etiketsiz_11_hane": etiketsiz_11, "etiketsiz_10_hane": etiketsiz_10,
    }


def degerlendir_uygunluk(s):
    """Önerideki sorulara göre kontrol listesi: (durum, açıklama) satırları."""
    k, tc = s["kategori"], s["tckn"]
    satirlar = []
    for c, ad in KATEGORI_ESLEME.items():
        n = k.get(c, 0)
        satirlar.append(("OK " if n >= ONERILEN_MIN_ORNEK else "UYARI",
                         f"S1: {ad} için etiketli örnek: {n} (öneri ≥ {ONERILEN_MIN_ORNEK})"))
    n_neg = s["etiketsiz_ornek"]
    satirlar.append(("OK " if n_neg >= ONERILEN_MIN_ORNEK else "UYARI",
                     f"S1: Hiç kişisel veri içermeyen cümle: {n_neg} "
                     "(sıfırsa: yanlış alarm yalnızca diğer kategorilerden ölçülür, kendi sette temiz cümleler gerekir)"))
    kesme = sum(s["kesme_ekli"].get(c, 0) for c in KATEGORI_ESLEME)
    satirlar.append(("OK " if kesme >= 20 else "UYARI",
                     f"S2: Kesme işaretiyle ek alan etiketli veri sayısı: {kesme} "
                     "(az ise kendi test setimizle tamamlanacak)"))
    gecerli = tc.get("11 hane, geçerli", 0)
    gecersiz = tc.get("11 hane, GEÇERSİZ", 0)
    if gecerli + gecersiz == 0:
        satirlar.append(("UYARI", "S3: Etiketli 11 haneli TC bulunamadı; sağlama toplamı etkisi ölçülemez."))
    elif gecerli / (gecerli + gecersiz) < 0.5:
        oran = 100 * gecerli / (gecerli + gecersiz)
        satirlar.append(("UYARI", f"S3: Etiketli 11 haneli TC'lerin yalnızca %{oran:.1f}'i sağlama toplamını geçiyor "
                         f"({gecerli} geçerli, {gecersiz} geçersiz): kural eklemek anmayı düşürür. "
                         "Kendi sette geçerli TC şart."))
    else:
        satirlar.append(("OK ", f"S3: Etiketli TC: {gecerli} geçerli, {gecersiz} geçersiz"))
    diger11 = sum(n for a, n in s["diger_kategori_rakam"].items() if a.endswith("11 hane"))
    satirlar.append(("OK " if diger11 >= 20 else "UYARI",
                     f"S3: Diğer kategorilerde 11 haneli saf rakam dizisi (doğal zor negatif): {diger11} "
                     f"(bunlardan sağlama toplamını geçen: {s['diger_kategori_11_gecerli']})"))
    satirlar.append(("OK " if s["sablon_sayisi"] > 0.3 * s["toplam"] else "UYARI",
                     f"Genel: {s['toplam']} cümlede {s['sablon_sayisi']} benzersiz cümle şablonu "
                     "(az ise veri tekrarlı/sentetik, sonuçlar gerçek metne genellenemez)"))
    return satirlar


def rapor_yaz(s, lisans="(bilinmiyor)"):
    """Denetim sonucunu markdown olarak döndürür (yöntem belgesine girdi)."""
    out = ["# Corpus Denetimi", "", f"- Lisans: {lisans}", f"- Toplam örnek: {s['toplam']}",
           f"- Benzersiz cümle şablonu: {s['sablon_sayisi']}", ""]
    out += ["## Kategori sayıları", "", "| Kategori | Sayı | Kesme işaretli ek alan |", "|---|---|---|"]
    for c, n in sorted(s["kategori"].items(), key=lambda x: -x[1]):
        out.append(f"| {c} | {n} | {s['kesme_ekli'].get(c, 0)} |")
    out += ["", "## TC kimlik etiketleri", ""] + [f"- {a}: {n}" for a, n in s["tckn"].items()]
    out += ["", "TC etiketi olup 11 haneli saf rakam OLMAYAN biçimler (rakam=9):", ""]
    out += [f"- `{a}`: {n}" for a, n in s["tckn_diger_sekiller"]]
    out += ["", "## Telefon yazım biçimleri (rakam=9)", ""] + [f"- `{a}`: {n}" for a, n in s["telefon_sekilleri"]]
    out += ["", f"- Cep biçimi (5 ile başlayan): {s['telefon_cep']}, cep OLMAYAN: {s['telefon_cep_degil']}",
            f"- Cep olmayan örnekler: {s['telefon_cep_degil_ornek']}"]
    out += ["", "## Zor negatifler", "",
            f"- Diğer kategorilerdeki 10/11 haneli saf rakam dizileri: {s['diger_kategori_rakam']}",
            f"- Bunlardan sağlama toplamını geçen 11 haneliler: {s['diger_kategori_11_gecerli']}",
            f"- Hiç etiketsiz yerdeki 11 haneli: {s['etiketsiz_11_hane']}, 10 haneli: {s['etiketsiz_10_hane']}"]
    out += ["", "## Önerideki sorulara uygunluk", ""]
    out += [f"- [{d}] {a}" for d, a in degerlendir_uygunluk(s)]
    return "\n".join(out) + "\n"
