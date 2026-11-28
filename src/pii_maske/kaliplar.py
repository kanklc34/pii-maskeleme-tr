"""
Kalıp (regex) tanımları. Her kalıp parçalara bölünüp yazıldı ki
her parçanın NEDEN orada olduğu açıklanabilsin.

KALIPLAR listesinin SIRASI öncelik sırasıdır (üstteki önce kazanır):
  1) E_POSTA   : içinde rakam olabilir (05321234567@mail.com), bütünüyle korunmalı
  2) TC_KIMLIK : 11 hane, 0 ile BAŞLAMAZ; doğrulama modu seçilebilir (aşağıya bakın)
  3) TELEFON   : cep numarası
Telefonun 11 haneli yazımı 0 ile başlar, TC ise hiç başlamaz; yani bu ikisi zaten ayrışır.

Her kalıbın bir `kontrol` işlevi var: regex bir aday bulur, kontrol "gerçekten öyle mi?" diye bakar.
TC için üç mod (tc_mod):
  "saglama": yalnızca sağlama toplamını geçenler TC sayılır (sıkı; yanlış alarm az, anma düşebilir)
  "bicim"  : 11 haneli her şey TC sayılır (gevşek; anma yüksek, yanlış alarm çok)
  "baglam" : sağlama toplamını geçen VEYA yakınında "TC/kimlik/nüfus/vatandaş" ipucu olan sayılar TC sayılır
"""
import re
from dataclasses import dataclass
from typing import Callable

from .dogrulama import tckn_gecerli


@dataclass(frozen=True)
class Kalip:
    etiket: str
    regex: "re.Pattern"
    kontrol: Callable   # (metin, eslesme, tc_mod) -> bool: aday gerçekten kabul edilsin mi?


def _her_zaman(metin, m, tc_mod):
    return True


# ---------------------------------------------------------------------------
# E-POSTA
# ---------------------------------------------------------------------------
# \w Türkçe harfleri (ç, ğ, ı, ö, ş, ü) ve rakamları da kapsar.
EPOSTA_DESENI = (
    r"(?<![\w.+-])"                 # solunda e-posta karakteri olmasın (ortadan başlamasın)
    r"[\w.+-]+"                     # yerel kısım: harf, rakam, nokta, artı, tire
    r"@"
    r"[\w-]+(?:\.[\w-]+)*"          # alan adı: kurum, alt alan adları (mail.example)
    r"\.[^\W\d_]{2,}"               # son nokta + en az 2 HARF (com, tr, org); cümle sonu noktası dışarıda kalır
    r"(?![\w-])"
)
EPOSTA = Kalip("E_POSTA", re.compile(EPOSTA_DESENI), _her_zaman)

# ---------------------------------------------------------------------------
# TC KİMLİK NO
# ---------------------------------------------------------------------------
# 11 hane; başta [1-9] (TC 0 ile başlamaz, bu da 05321234567 gibi telefonlarla karışmayı önler).
# Rakamlar arasında tek bir boşluk veya tire olabilir: yazım biçimi (3-3-3-2, 5-3-3 ...) serbest.
# Satır sonu ayırıcı sayılmaz (iki ayrı satırdaki sayılar birleşmesin).
TC_DESENI = r"(?<!\d)[1-9](?:[ \u00a0-]?\d){10}(?!\d)"

# Bağlam ipucu: TC, T.C., TCKN, kimlik, nüfus, vatandaş. İ/ı büyük-küçük harf farkı için sınıflar elle yazıldı.
TC_BAGLAM = re.compile(
    r"(?:(?<!\w)(?:t\.\s?c\.|tc|tckn)(?!\w)|k[iİıI]ml[iİıI]k|n[üÜuU]fus|vatanda[şŞsS])",
    re.IGNORECASE,
)
BAGLAM_ONCE, BAGLAM_SONRA = 40, 30   # adayın solunda 40, sağında 30 karaktere bakılır


def _tc_kontrol(metin, m, tc_mod):
    if tc_mod == "bicim":
        return True
    if tckn_gecerli(re.sub(r"\D", "", m.group())):
        return True
    if tc_mod == "baglam":
        pencere = metin[max(0, m.start() - BAGLAM_ONCE): m.end() + BAGLAM_SONRA]
        return TC_BAGLAM.search(pencere) is not None
    return False


TC_KIMLIK = Kalip("TC_KIMLIK", re.compile(TC_DESENI), _tc_kontrol)

# ---------------------------------------------------------------------------
# TELEFON (cep)
# Hedef: 0532 123 45 67 | 0532-123-45-67 | 05321234567 | 0532.123.45.67
#        +90 532 123 45 67 | +905321234567 | (532) 123 45 67 | 0 (532) 123 45 67
# ---------------------------------------------------------------------------
# Rakam grupları arasındaki olası ayırıcı: boşluk, tire veya nokta.
# Tire ters slash ile kaçırıldı: köşeli parantez içinde "-" aralık anlamına gelebilir.
AYIRICI = r"[\s\-.]?"

# Ülke kodu (isteğe bağlı): +90, 0090 veya 90, ardından olası ayırıcı.
ULKE_KODU = r"(?:(?:\+90|0090|90)" + AYIRICI + r")?"

# Operatör kısmı iki yazımdan biri:
#   0 (5XX)      : baştaki 0, boşluk, parantezli operatör kodu (corpus'ta çok görülen yazım)
#   (0)5XX / (5XX): 0 ve parantezler isteğe bağlı
OPERATOR_KISMI = r"(?:0\s?\(5\d{2}\)|\(?0?5\d{2}\)?)"

TELEFON_DESENI = (
    r"(?<!\d)"              # solunda rakam OLMASIN: uzun bir sayının ortasından başlamasın
    + ULKE_KODU
    + OPERATOR_KISMI
    + AYIRICI + r"\d{3}"
    + AYIRICI + r"\d{2}"
    + AYIRICI + r"\d{2}"
    + r"(?!\d)"             # sağında rakam OLMASIN: 11 haneli sayının ilk 10 hanesini almasın
)

# Çıplak 10 hane (5xxxxxxxxx) vergi kimlik numarasına (VKN) benzer. Hemen önünde "vergi no / VKN" yazıyorsa telefon sayma.
VKN_ONCE = re.compile(r"(?:vkn|vergi(?:\s+kimlik)?\s+(?:no|numara\w*))\W{0,3}$", re.IGNORECASE)


def _tel_kontrol(metin, m, tc_mod):
    if re.fullmatch(r"5\d{9}", m.group()):
        onceki = metin[max(0, m.start() - 40): m.start()]
        if VKN_ONCE.search(onceki):
            return False
    return True


TELEFON = Kalip("TELEFON", re.compile(TELEFON_DESENI), _tel_kontrol)

# Sıra = öncelik.
KALIPLAR = [EPOSTA, TC_KIMLIK, TELEFON]
