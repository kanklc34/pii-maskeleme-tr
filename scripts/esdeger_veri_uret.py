"""Tarayıcı eklentisindeki JavaScript sürümünün (eklenti/maske.js) Python sürümüyle
aynı sonucu verdiğini denetlemek için beklenen çıktıları üretir.

Girdi metinleri: kendi test setinin 149 cümlesi, elle yazılmış sınır durumları ve
sabit tohumlu rastgele (fuzz) metinler. Beklenen çıktı her zaman Python sürümünden gelir.
Üretilen dosya: eklenti/test/esdeger_veri.json   (eklentiyi `node --test eklenti/test` ile sınarsınız)

Kullanım (proje kökünden):  python scripts/esdeger_veri_uret.py
"""
import json
import random
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from pii_maske import bul, maskele  # noqa: E402
from pii_maske.maskele import TC_MODLARI  # noqa: E402

TOHUM = 2026
FUZZ_SAYISI = 3000

KENAR_DURUMLAR = [
    "", " ", "metin yok", "0532 123 45 67", "+90 532 123 45 67", "(532) 123 45 67", "0 (532) 123 45 67",
    "05321234567@mail.com", "Ali.Veli+etiket@ornek.com.tr.", "çağrı_ş@üni.edu.tr",
    "10000000146", "12345678901", "TC kimlik no: 12345678901 girildi.", "T.C. 12345678901", "TCKN:12345678901",
    "KİMLİK NO 12345678901", "kımlık 12345678901", "NÜFUS 12345678901", "VATANDAŞ 12345678901",
    "Sipariş no 12345678901 oluşturuldu. TC kimlik no: 12345678901 girildi.",
    "Vergi no 5432109876", "VERGİ NO 5432109876", "Vergi Kimlik No: 5432109876", "VKN:5432109876", "vkn 5432109876",
    "VERGİ NUMARASI 5432109876", "Vergi no\n5432109876", "5432109876", "Vergi no 5432109876, tel 0 (532) 123 45 67.",
    "😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀 12345678901 kimlik",
    "kimlik 😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀 12345678901",
    "12345678901 😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀 TC",
    "٣٣٣٣٣٣٣٣٣٣٣", "10000000146٣", "١٠٠٠٠٠٠٠٠١٤٦", "05321234567٣", "٣0532 123 45 67",
    "123 456 789 01", "12345-678-901", "10000000146\n10000000146", "5321234567", "90 532 123 45 67",
    "0090 532 123 45 67", "0532.123.45.67", "0532-123-45-67'ye", "ali@trial", "a@b.c", "a@b.co",
]

TURKCE_HARFLER = "abcçdefgğhıijklmnoöprsştuüvyzABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ"
GURULTU = list(" \t\n-.+()@_'") + [" ", "😀", "ſ", "K", "٣", "İ", "ı"]


def rastgele_rakam(r, n):
    return "".join(r.choice("0123456789") for _ in range(n))


def tc_uret(r, gecerli):
    if gecerli:
        d = [r.randint(1, 9)] + [r.randint(0, 9) for _ in range(8)]
        d.append(((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10)
        d.append(sum(d) % 10)
        return "".join(map(str, d))
    return str(r.randint(1, 9)) + rastgele_rakam(r, 10)


def gruplu(r, s, kalip):
    ayirici = r.choice([" ", "-", " "])
    parcalar, i = [], 0
    for k in kalip:
        parcalar.append(s[i:i + k])
        i += k
    return ayirici.join(parcalar)


def jeton(r):
    tur = r.randrange(9)
    if tur == 0:  # telefon
        a = rastgele_rakam(r, 3)
        b, c, d = rastgele_rakam(r, 3), rastgele_rakam(r, 2), rastgele_rakam(r, 2)
        ay = r.choice(["", " ", "-", "."])
        bas = r.choice(["0", "+90 ", "0090", "90", "", "0 (", "("])
        op = "5" + a[:2]
        if bas in ("0 (", "("):
            return f"{bas}{op}) {b}{ay}{c}{ay}{d}"
        return f"{bas}{op}{ay}{b}{ay}{c}{ay}{d}"
    if tur == 1:  # TC (geçerli/geçersiz, bitişik/gruplu)
        s = tc_uret(r, r.random() < 0.5)
        return r.choice([s, gruplu(r, s, (3, 3, 3, 2)), gruplu(r, s, (5, 3, 3)), gruplu(r, s, (3, 4, 4))])
    if tur == 2:  # e-posta
        yerel = "".join(r.choice(TURKCE_HARFLER + "0123456789._+-") for _ in range(r.randint(1, 10)))
        alan = "".join(r.choice(TURKCE_HARFLER.lower()) for _ in range(r.randint(1, 8)))
        uz = r.choice(["com", "com.tr", "org", "edu.tr", "c", "", "x1"])
        return f"{yerel}@{alan}" + (f".{uz}" if uz else "")
    if tur == 3:  # VKN, ibareli/ibaresiz
        ibare = r.choice(["", "", "vergi no ", "Vergi No: ", "VERGİ NO ", "vergi kimlik no ", "VKN:", "vkn ", "Vergi Numarası ",
                          "vergi numarasi ", "vergıno "])
        return ibare + "5" + rastgele_rakam(r, 9)
    if tur == 4:  # TC ipucu
        return r.choice(["TC", "T.C.", "t. c.", "TCKN", "kimlik", "KİMLİK", "Kımlık", "nüfus", "NÜFUS", "vatandaş", "VATANDAŞ",
                         "TC1", "aTC", "tcx"])
    if tur == 5:  # 11 haneli sayı
        return str(r.randint(0, 9)) + rastgele_rakam(r, 10)
    if tur == 6:  # sözcük
        return "".join(r.choice(TURKCE_HARFLER) for _ in range(r.randint(1, 9)))
    if tur == 7:  # rastgele rakam dizisi
        return rastgele_rakam(r, r.randint(1, 14))
    return "".join(r.choice(GURULTU) for _ in range(r.randint(1, 4)))


def fuzz_metin(r):
    parcalar = []
    for _ in range(r.randint(1, 6)):
        parcalar.append(jeton(r))
        parcalar.append(r.choice([" ", " ", "", ", ", ". ", ": ", "\n", "'", "😀 ", "- "]))
    return "".join(parcalar)


def kayit(metin, ayrintili=False):
    beklenen = {}
    for mod in TC_MODLARI:
        sonuc = {"maskeli": maskele(metin, mod)}
        if ayrintili:
            sonuc["bulunan"] = [[e.etiket, e.metin] for e in bul(metin, mod)]
        beklenen[mod] = sonuc
    return {"metin": metin, "beklenen": beklenen}


def main():
    r = random.Random(TOHUM)
    kayitlar = []
    with open(KOK / "data" / "ozel_test_seti.jsonl", encoding="utf-8") as f:
        for satir in f:
            k = kayit(json.loads(satir)["text"], ayrintili=True)
            k["grup"] = "ozel_set"
            kayitlar.append(k)
    for metin in KENAR_DURUMLAR:
        k = kayit(metin, ayrintili=True)
        k["grup"] = "kenar"
        kayitlar.append(k)
    for _ in range(FUZZ_SAYISI):
        k = kayit(fuzz_metin(r))
        k["grup"] = "fuzz"
        kayitlar.append(k)
    cikti = KOK / "eklenti" / "test" / "esdeger_veri.json"
    with open(cikti, "w", encoding="utf-8") as f:
        json.dump({"tohum": TOHUM, "kayitlar": kayitlar}, f, ensure_ascii=False)
    sayilar = {}
    for k in kayitlar:
        sayilar[k["grup"]] = sayilar.get(k["grup"], 0) + 1
    print(f"{len(kayitlar)} metin yazıldı: {sayilar} -> {cikti}")


if __name__ == "__main__":
    main()
