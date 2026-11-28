"""Kalıbın yakaladığı sayının GERÇEKTEN geçerli olup olmadığını kontrol eden kurallar."""


def tckn_gecerli(sayi):
    """T.C. kimlik numarası sağlama toplamı kuralı.

    Kurallar (11 hane d1..d11):
      1) d1 sıfır olamaz.
      2) d10 = ((d1+d3+d5+d7+d9) * 7 - (d2+d4+d6+d8)) mod 10
      3) d11 = (d1+d2+...+d10) mod 10
    Örnek: 10000000146 -> d10: (1+0+0+0+1)*7 = 14, 14 mod 10 = 4 ; d11: (1+1+4) mod 10 = 6
    """
    s = str(sayi)
    if len(s) != 11 or not s.isdigit() or s[0] == "0":
        return False
    d = [int(c) for c in s]
    tek = d[0] + d[2] + d[4] + d[6] + d[8]
    cift = d[1] + d[3] + d[5] + d[7]
    if (tek * 7 - cift) % 10 != d[9]:
        return False
    return sum(d[:10]) % 10 == d[10]
