"""
Kendi test setimizi üretir: data/ozel_test_seti.jsonl  (tohum sabit, her çalıştırmada aynı dosya çıkar).

Neden kendi set? Corpus'ta (BTX24) şunlar eksikti (bkz. docs/KARAR_GUNLUGU.md):
  - kesme işaretli ekler (S2), hiç kişisel veri içermeyen cümleler (S1),
  - geçerli TC'ler ve geçersiz 11 haneli "zor negatifler" (S3).
Tüm değerler UYDURMADIR (rastgele üretilmiş); gerçek kişiye ait veri içermez.
TC'ler sağlama toplamı algoritmasıyla üretilir, "geçersiz" olanlar bilerek sağlama toplamını tutturmaz.
Etiket biçimi corpus'la aynı (category / start / end), böylece aynı ölçüm kodu çalışır.
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from pii_maske.dogrulama import tckn_gecerli  # noqa: E402

HEDEF = Path(__file__).resolve().parent.parent / "data" / "ozel_test_seti.jsonl"
rng = random.Random(2026)

TEL, TC, EP, VKN, SABIT = "private_phone", "tckn", "private_email", "vkn", "sabit_hat"


# ---------------------------------------------------------------- değer üreticileri
def tc_uret(gecerli=True):
    while True:
        d = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(8)]
        d10 = ((d[0] + d[2] + d[4] + d[6] + d[8]) * 7 - (d[1] + d[3] + d[5] + d[7])) % 10
        d.append(d10)
        d.append(sum(d) % 10)
        s = "".join(map(str, d))
        if gecerli:
            return s
        s = s[:10] + str((int(s[10]) + rng.randint(1, 9)) % 10)   # son haneyi boz
        if not tckn_gecerli(s):
            return s


def tc_gruplu(s, ayirici):
    return f"{s[:3]}{ayirici}{s[3:6]}{ayirici}{s[6:9]}{ayirici}{s[9:]}"


OPERATOR = ["530", "532", "533", "535", "536", "539", "541", "542", "543", "544", "545", "546", "550", "552", "553", "555", "559"]


def tel_uret(bicim):
    op = rng.choice(OPERATOR)
    a, b, c = (f"{rng.randint(0, 999):03d}", f"{rng.randint(0, 99):02d}", f"{rng.randint(0, 99):02d}")
    return {
        0: f"0{op} {a} {b} {c}",
        1: f"0{op}-{a}-{b}-{c}",
        2: f"0{op}{a}{b}{c}",
        3: f"0{op}.{a}.{b}.{c}",
        4: f"+90 {op} {a} {b} {c}",
        5: f"+90{op}{a}{b}{c}",
        6: f"({op}) {a} {b} {c}",
        7: f"{op} {a} {b} {c}",
        8: f"0 ({op}) {a} {b} {c}",          # corpus'ta çok görülen yazım (kalıp bunu kısmen yakalar)
    }[bicim]


YEREL = ["ali.veli", "ayse_yilmaz", "mehmet.kaya42", "çağrı.demir", "selin+haber", "ogrenci2026", "info", "iletisim.birimi"]
ALAN = ["example.com", "mail.example.org", "universite.edu.tr", "firma.com.tr", "posta.net"]


def ep_uret():
    return f"{rng.choice(YEREL)}@{rng.choice(ALAN)}"


def vkn_uret():
    return str(rng.choice([5, 5, 1, 2, 3, 4, 6, 7, 8, 9])) + "".join(str(rng.randint(0, 9)) for _ in range(9))


def n11_uret():
    return tc_uret(gecerli=False)   # 11 haneli ama TC değil (sipariş no vb.)


def sabit_uret():
    return f"0{rng.choice(['212', '216', '312', '232'])} {rng.randint(100, 999)} {rng.randint(10, 99)} {rng.randint(10, 99)}"


# ---------------------------------------------------------------- cümle kurucu
def kur(sablon, **degerler):
    """{T} {C} {E} {N} {V} {S} yer tutucularını doldurur, etiket konumlarını hesaplar.
    degerler: ad -> (değer, kategori veya None)"""
    metin, etiketler, son = "", [], 0
    for m in re.finditer(r"\{(\w)\}", sablon):
        metin += sablon[son:m.start()]
        deger, kat = degerler[m.group(1)]
        if kat:
            etiketler.append({"category": kat, "start": len(metin), "end": len(metin) + len(deger)})
        metin += deger
        son = m.end()
    metin += sablon[son:]
    return metin, etiketler


satirlar = []


def ekle(grup, sablon, **degerler):
    metin, et = kur(sablon, **degerler)
    satirlar.append({"text": metin, "label": et, "grup": grup})


# ---------------------------------------------------------------- telefon (33)
TEL_SAB = [
    "Müşteri temsilcisi {T} numarasını aradı.", "Bana {T}'den ulaşabilirsiniz.", "{T}'ye mesaj gönderildi.",
    "İletişim: {T}", "Yedek telefon olarak {T} yazıldı, lütfen kontrol edin.", "Acil durumda {T} numaralı hattı arayın.",
]
for i in range(33):
    ekle(f"telefon/bicim{i % 9}", TEL_SAB[i % 6], T=(tel_uret(i % 9), TEL))

# ---------------------------------------------------------------- TC (24)
TC_SAB = [
    "Başvuru sahibinin TC kimlik numarası {C}.", "{C}'ye ait kayıt bulunamadı.", "Kimlik no: {C}",
    "{C} numaralı kimlik sisteme işlendi.", "Öğrenci {C}'nin belgesi onaylandı.",
]
for i in range(24):
    s = tc_uret(True)
    deger = [s, tc_gruplu(s, " "), tc_gruplu(s, "-")][i % 3]
    ekle(f"tc/bicim{i % 3}", TC_SAB[i % 5], C=(deger, TC))

# ---------------------------------------------------------------- e-posta (20)
EP_SAB = [
    "Detaylar için {E} adresine yazın.", "{E}'a bildirim gitti.", "E-posta: {E}",
    "Mail adresi {E}.", "Lütfen {E}'dan yanıt bekleyin.",
]
for i in range(20):
    ekle("eposta", EP_SAB[i % 5], E=(ep_uret(), EP))
ekle("eposta/rakamli", "Yazışma {E} üzerinden yapıldı.", E=(f"0{rng.choice(OPERATOR)}{rng.randint(1000000, 9999999)}@mail.com", EP))
ekle("eposta/rakamli", "Adres: {E}", E=(f"{tc_uret(True)}@ogrenci.edu.tr", EP))

# ---------------------------------------------------------------- birden çok veri (10)
for i in range(10):
    ekle("coklu", [
        "Ayşe Hanım'ın TC no {C}, telefonu {T}, e-postası {E}.",
        "{E} ve {T} ile iletişime geçildi.",
        "Kayıt: TC {C}; tel {T}.",
    ][i % 3], C=(tc_uret(True), TC), T=(tel_uret(rng.randint(0, 8)), TEL), E=(ep_uret(), EP))

# ---------------------------------------------------------------- zor negatifler
for i in range(15):   # 11 haneli ama TC olmayan sayılar
    ekle("negatif/11hane", ["Sipariş no {N} oluşturuldu.", "Takip numarası {N}.", "Fatura seri no {N} ile kayıtlı."][i % 3],
         N=(n11_uret(), None))
for i in range(8):    # VKN: 10 haneli, bazıları 5 ile başlıyor (telefon kalıbına benzer)
    ekle("negatif/vkn", ["Vergi no {V} tanımlandı.", "Firma vergi numarası {V}."][i % 2], V=(vkn_uret(), VKN))
for i in range(5):    # sabit hat: kapsam dışı
    ekle("negatif/sabit", "Sabit hat {S} arandı.", S=(sabit_uret(), SABIT))
for m in [
    "Doğum tarihi 12.05.1992 olarak kayıtlı.", "Tutar 5.321.234,50 TL ödendi.", "Toplantı 14:30'da başlayacak.",
    "@ekip kanalına yazdım.", "ali@ yazıp bıraktı.", "Kampanya kodu ABC-12345 geçerli.", "Oda numarası 305, kat 3.",
    "Sayfa 1234567 kez görüntülendi.", "Fiyat 5@3 oldu.", "Ürün kodu 2026-11-18 tarihli.",
]:
    ekle("negatif/diger", m)
for m in [
    "Toplantı yarın saat onda yapılacak.", "Lütfen belgeleri eksiksiz getirin.", "Hava bugün çok güzel.",
    "Ders notları sisteme yüklendi.", "Rapor teslim tarihi uzatıldı.", "Kütüphane hafta sonu açık.",
    "Yeni dönem kayıtları başladı.", "Proje sunumları gelecek hafta.",
]:
    ekle("negatif/temiz", m)

# ---------------------------------------------------------------- M3 eklemeleri (sona eklendi; önceki satırlar değişmez)
def vkn5_uret():
    return "5" + "".join(str(rng.randint(0, 9)) for _ in range(9))


for i in range(6):   # 5 ile başlayan VKN, "vergi no" ibaresi numaranın hemen önünde DEĞİL: bağlam kuralı bunu kurtaramaz
    ekle("negatif/vkn-baglamsiz", ["{V} numaralı firmanın kaydı açıldı.", "Mükellef {V} için beyanname verildi.",
                                   "Şirketin {V} ile başvurusu alındı."][i % 3], V=(vkn5_uret(), VKN))
for i in range(4):   # TC ipucu kelimesi yakınında ama TC olmayan 11 haneli sayı: bağlam modunun bedeli
    ekle("negatif/11hane-ipuculu", ["Kimlik kartı teslim takip no {N} ile izlenebilir.",
                                    "TC belgesi başvuru referansı {N} olarak verildi."][i % 2], N=(n11_uret(), None))
for i in range(4):   # elle yazılırken hata yapılmış (sağlama toplamı tutmayan) ama TC niyetiyle yazılmış sayı
    ekle("tc/hatali-kayit", ["TC kimlik no: {C}", "{C} numaralı kimlik kartı"][i % 2], C=(n11_uret(), TC))

# ---------------------------------------------------------------- yaz
with open(HEDEF, "w", encoding="utf-8") as f:
    for s in satirlar:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")
print(f"{len(satirlar)} cümle -> {HEDEF}")
