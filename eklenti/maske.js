/*
 * maske.js: pii_maske Python paketinin (src/pii_maske/) JavaScript karşılığı.
 *
 * Aynı kalıplar, aynı kontrol işlevleri, aynı öncelik sırası. Python sürümüyle
 * aynı sonucu verdiği test/ klasöründeki testlerle denetlenir
 * (test/esdeger_veri.json dosyasındaki beklenen çıktılar Python sürümünden üretilmiştir).
 *
 * Python'dan farklı yazılan yerler ve nedenleri:
 *   - Python'da \w ve \d Unicode'dur; JavaScript'te \w ve \d yalnızca ASCII'dir.
 *     Bu yüzden \w yerine [\p{L}\p{N}_], \d yerine \p{Nd} yazıldı ("u" bayrağı).
 *   - Python'da re.IGNORECASE, "i" harfini "İ" ve "ı" ile de eşler; JavaScript eşlemez.
 *     "vergi" ve "kimlik" sözcüklerindeki "i" bu yüzden [iİıI] sınıfıyla yazıldı.
 *   - Python metni kod noktası (code point) olarak, JavaScript UTF-16 birimi olarak sayar.
 *     Bağlam penceresi (solda 40, sağda 30 karakter) emoji içeren metinde kayabilirdi;
 *     pencere bu yüzden kod noktası sayılarak hesaplanır.
 */
(function (kok) {
  'use strict';

  // ---------------------------------------------------------------------------
  // Karakter sınıfları (Python'daki \w, \d ve [^\W\d_] karşılıkları)
  // ---------------------------------------------------------------------------
  const W = '\\p{L}\\p{N}_';          // \w
  const D = '\\p{Nd}';                // \d
  const HARF = '\\p{L}\\p{Nl}\\p{No}'; // [^\W\d_]: rakam ve alt çizgi olmayan \w
  const I = '[iİıI]';                 // Python re.IGNORECASE altında "i" bunların hepsini eşler

  // ---------------------------------------------------------------------------
  // E-POSTA
  // ---------------------------------------------------------------------------
  const EPOSTA_DESENI =
    `(?<![${W}.+-])` +                 // solunda e-posta karakteri olmasın
    `[${W}.+-]+` +                     // yerel kısım
    '@' +
    `[${W}-]+(?:\\.[${W}-]+)*` +       // alan adı
    `\\.[${HARF}]{2,}` +               // son nokta + en az 2 harf
    `(?![${W}-])`;

  // ---------------------------------------------------------------------------
  // T.C. KİMLİK NO
  // ---------------------------------------------------------------------------
  const TC_DESENI = `(?<!${D})[1-9](?:[ \\u00a0-]?${D}){10}(?!${D})`;

  const TC_BAGLAM = new RegExp(
    `(?:(?<![${W}])(?:t\\.\\s?c\\.|tc|tckn)(?![${W}])|k${I}ml${I}k|n[üÜuU]fus|vatanda[şŞsS])`,
    'iu'
  );
  const BAGLAM_ONCE = 40;   // adayın solunda 40 karaktere bakılır
  const BAGLAM_SONRA = 30;  // adayın sağında 30 karaktere bakılır

  // ---------------------------------------------------------------------------
  // TELEFON (cep)
  // ---------------------------------------------------------------------------
  const AYIRICI = '[\\s\\-.]?';
  const ULKE_KODU = `(?:(?:\\+90|0090|90)${AYIRICI})?`;
  const OPERATOR_KISMI = `(?:0\\s?\\(5${D}{2}\\)|\\(?0?5${D}{2}\\)?)`;
  const TELEFON_DESENI =
    `(?<!${D})` +
    ULKE_KODU +
    OPERATOR_KISMI +
    AYIRICI + `${D}{3}` +
    AYIRICI + `${D}{2}` +
    AYIRICI + `${D}{2}` +
    `(?!${D})`;

  const VKN_ONCE = new RegExp(
    `(?:vkn|verg${I}(?:\\s+k${I}ml${I}k)?\\s+(?:no|numara[${W}]*))[^${W}]{0,3}$`,
    'iu'
  );
  const CIPLAK_10_HANE = new RegExp(`^5${D}{9}$`, 'u');
  const RAKAM_DISI = new RegExp(`[^${D}]`, 'gu');
  const TEK_RAKAM = new RegExp(`^${D}$`, 'u');

  // ---------------------------------------------------------------------------
  // Yardımcılar
  // ---------------------------------------------------------------------------
  const yuksekMi = (c) => c >= 0xd800 && c <= 0xdbff;
  const alcakMi = (c) => c >= 0xdc00 && c <= 0xdfff;

  /** idx'ten n kod noktası geriye gider, UTF-16 indeksini döndürür. */
  function kodNoktasiGeri(metin, idx, n) {
    let i = idx;
    while (n > 0 && i > 0) {
      i--;
      if (i > 0 && alcakMi(metin.charCodeAt(i)) && yuksekMi(metin.charCodeAt(i - 1))) i--;
      n--;
    }
    return i;
  }

  /** idx'ten n kod noktası ileri gider, UTF-16 indeksini döndürür. */
  function kodNoktasiIleri(metin, idx, n) {
    let i = idx;
    const son = metin.length;
    while (n > 0 && i < son) {
      i += (yuksekMi(metin.charCodeAt(i)) && i + 1 < son && alcakMi(metin.charCodeAt(i + 1))) ? 2 : 1;
      n--;
    }
    return i;
  }

  /** Bir Unicode ondalık rakamın (Nd) değeri. ASCII dışı rakamlar da Python int() gibi çözülür. */
  function rakamDegeri(karakter) {
    const kn = karakter.codePointAt(0);
    if (kn >= 48 && kn <= 57) return kn - 48;
    let bas = kn;
    while (bas > 0 && TEK_RAKAM.test(String.fromCodePoint(bas - 1))) bas--;
    return (kn - bas) % 10;
  }

  // ---------------------------------------------------------------------------
  // Doğrulama (dogrulama.py: tckn_gecerli)
  // ---------------------------------------------------------------------------
  /**
   * T.C. kimlik numarası sağlama toplamı.
   * d1 sıfır olamaz; d10 = ((d1+d3+d5+d7+d9)*7 - (d2+d4+d6+d8)) mod 10; d11 = (d1..d10 toplamı) mod 10.
   */
  function tcknGecerli(sayi) {
    const harfler = Array.from(String(sayi));
    if (harfler.length !== 11 || !harfler.every((h) => TEK_RAKAM.test(h))) return false;
    const d = harfler.map(rakamDegeri);
    if (d[0] === 0) return false;
    const tek = d[0] + d[2] + d[4] + d[6] + d[8];
    const cift = d[1] + d[3] + d[5] + d[7];
    // JavaScript'te % işareti negatif sayıda negatif kalır; Python'daki mod için düzeltilir.
    const mod10 = (x) => ((x % 10) + 10) % 10;
    if (mod10(tek * 7 - cift) !== d[9]) return false;
    return mod10(d.slice(0, 10).reduce((a, b) => a + b, 0)) === d[10];
  }

  // ---------------------------------------------------------------------------
  // Kalıplar (kaliplar.py)
  // ---------------------------------------------------------------------------
  const herZaman = () => true;

  function tcKontrol(metin, m, tcMod) {
    if (tcMod === 'bicim') return true;
    if (tcknGecerli(m[0].replace(RAKAM_DISI, ''))) return true;
    if (tcMod === 'baglam') {
      const bas = kodNoktasiGeri(metin, m.index, BAGLAM_ONCE);
      const bit = kodNoktasiIleri(metin, m.index + m[0].length, BAGLAM_SONRA);
      return TC_BAGLAM.test(metin.slice(bas, bit));
    }
    return false;
  }

  function telKontrol(metin, m) {
    if (CIPLAK_10_HANE.test(m[0])) {
      const onceki = metin.slice(kodNoktasiGeri(metin, m.index, 40), m.index);
      if (VKN_ONCE.test(onceki)) return false;
    }
    return true;
  }

  // Sıra = öncelik: e-posta > T.C. > telefon
  const KALIPLAR = [
    { etiket: 'E_POSTA', regex: new RegExp(EPOSTA_DESENI, 'gu'), kontrol: herZaman },
    { etiket: 'TC_KIMLIK', regex: new RegExp(TC_DESENI, 'gu'), kontrol: tcKontrol },
    { etiket: 'TELEFON', regex: new RegExp(TELEFON_DESENI, 'gu'), kontrol: telKontrol },
  ];

  // ---------------------------------------------------------------------------
  // Bulma ve maskeleme (maskele.py)
  // ---------------------------------------------------------------------------
  const TC_MODLARI = ['saglama', 'baglam', 'bicim'];

  function tcModu(tcMod) {
    if (!TC_MODLARI.includes(tcMod)) {
      throw new Error(`tcMod ${JSON.stringify(TC_MODLARI)} içinden biri olmalı, gelen: ${String(tcMod)}`);
    }
    return tcMod;
  }

  /**
   * Metindeki eşleşmeleri başlangıç sırasına göre döndürür.
   * Çakışma kuralı: kalıplar öncelik sırasıyla işlenir; daha öncelikli bir eşleşmenin
   * üstüne binen eşleşme atılır.
   */
  function bul(metin, tcMod = 'baglam') {
    tcMod = tcModu(tcMod);
    const kabul = [];
    for (const kalip of KALIPLAR) {
      for (const m of metin.matchAll(kalip.regex)) {
        if (!kalip.kontrol(metin, m, tcMod)) continue;
        const baslangic = m.index;
        const bitis = baslangic + m[0].length;
        if (kabul.some((e) => baslangic < e.bitis && e.baslangic < bitis)) continue;
        kabul.push({ etiket: kalip.etiket, baslangic, bitis, metin: m[0] });
      }
    }
    return kabul.sort((a, b) => a.baslangic - b.baslangic);
  }

  /** Bulunan her eşleşmeyi [ETIKET] ile değiştirir. */
  function maskele(metin, tcMod = 'baglam') {
    let sonuc = '';
    let onceki = 0;
    for (const e of bul(metin, tcMod)) {
      sonuc += metin.slice(onceki, e.baslangic) + `[${e.etiket}]`;
      onceki = e.bitis;
    }
    return sonuc + metin.slice(onceki);
  }

  /** Eşleşmeleri etikete göre sayar: { TELEFON: 1, E_POSTA: 2 } */
  function say(eslesmeler) {
    const sayim = {};
    for (const e of eslesmeler) sayim[e.etiket] = (sayim[e.etiket] || 0) + 1;
    return sayim;
  }

  const disari = { bul, maskele, say, tcknGecerli, TC_MODLARI };
  if (typeof module !== 'undefined' && module.exports) module.exports = disari;
  kok.PiiMaske = disari;
})(typeof globalThis !== 'undefined' ? globalThis : this);
