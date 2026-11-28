# Karar Günlüğü

Her adımda: ne yapıldı, neden, ne çıktı.

---

## Telefon kalıbı

**Yapılan:** `kaliplar.py` içinde `TELEFON_DESENI` yazıldı, `tests/test_telefon.py` ile 14 cümlede
(9 yakalanmalı, 5 yakalanmamalı) ve 2 ek testle denendi: 16/16 geçti.

**Kalıbın parçaları ve nedenleri**

| Parça | Anlamı | Neden |
|---|---|---|
| `[\s\-.]?` | boşluk, tire veya nokta; olabilir de olmayabilir de | Aynı numara 0532 123 45 67, 0532-123-45-67, 05321234567 gibi yazılıyor |
| `(?:\+90\|0090\|90)` + ayırıcı, hepsi isteğe bağlı | ülke kodu | +90 532... yazımı için |
| `\(?0?5\d{2}\)?` | (0)5XX, parantez ve 0 isteğe bağlı | Cep numaraları 5 ile başlar; (532) 123... yazımı için |
| `\d{3}` `\d{2}` `\d{2}` | 3+2+2 hane | Numaranın kalan 7 hanesi |
| `(?<!\d)` | solunda rakam olmasın | Uzun bir sayının ortasından telefon çıkarmasın |
| `(?!\d)` | sağında rakam olmasın | 11 haneli TC numarasının ilk 10 hanesini telefon sanmasın |

**Kararlar**
- Sadece cep numaraları kapsandı. Sabit hat (0212...) bilerek dışarıda; kapsam sınırı olarak belgelenmiştir.
- Kesme işaretli ekler (`'ye`, `'li`) sorun çıkarmadı: kesme işareti rakam değil, `(?!\d)` engellenmiyor.
- Kalıplar `KALIPLAR` sözlüğünde, sıra = öncelik. TC ve e-posta aynı yapıya eklenecek.
- Eşleşme konumları karakter indeksi (başlangıç, bitiş-hariç): corpus etiket biçimiyle uyumlu, ölçüm kolay olsun diye.

**Açık sorular**
- TC ile telefon aynı rakam dizisine uyarsa hangisi kazanacak? (M1)
- BTX24 lisansı ve verinin sentetik mi gerçek mi olduğu: `scripts/veri_indir.py` ile doğrulanacak.

---

## TC sağlama toplamı ve corpus denetimi

**Yapılan:** `dogrulama.tckn_gecerli()` yazıldı; `corpus.py` ve `scripts/corpus_denetle.py` ile corpus'un
projenin 3 araştırma sorusunu karşılayıp karşılamadığını kontrol eden denetim eklendi. 24 test geçiyor.

**Neden:** Soru 3 (sağlama toplamı eklenince yanlış pozitifler ne kadar azalıyor?) ancak corpus'ta geçerli ve
geçersiz 11 haneli sayılar varsa ölçülebilir. Sentetik corpus'larda TC'ler rastgele üretilmiş olabilir; bunu
varsaymak yerine veriye bakarak kontrol ediyoruz.

**Sağlama toplamı kuralı:** d1 ≠ 0; d10 = ((d1+d3+d5+d7+d9)·7 − (d2+d4+d6+d8)) mod 10; d11 = (d1+…+d10) mod 10.
Doğrulama: 10000000146 ve 11111111110 geçerli, 12345678901 geçersiz.

---

## Corpus denetimi bulguları: BTX24

**Kaynak:** Hugging Face `BTX24/turkish-privacy-pii-ner`, lisans **CC-BY-4.0** (kaynak gösterme zorunlu; Kaynakça'ya yazılacak).
103.923 cümle (train 83.138 / validation 10.392 / test 10.393), 10 kategori. Kendi bilgisayarımızda indirilip denetlendi.

**Bulgular (ham sayılar `data/raw/CORPUS_DENETIM.md`'de):**
1. **Telefon, TC, e-posta için örnek bol:** telefon 10.665, TC 10.000, e-posta 10.000. S1 için yeterli.
2. **TC'lerin çoğu sağlama toplamını geçmiyor:** 11 haneli etiketli TC'lerin 495'i geçerli, 5.040'ı geçersiz (%8,9 geçerli).
   Rastgele 11 haneli bir sayının geçme ihtimali yaklaşık %1; yani üretici çoğunlukla geçersiz numara yazmış.
   **Sonuç:** corpus'ta kural eklemek anmayı çok düşürür. Bu bir hata değil, corpus'un özelliği; ayrı bir bulgudur.
3. **Etiketli TC'lerin 4.465'i 11 haneli saf rakam değil** (maskeli vb.). Biçimleri incelenecek (kalıp bunları yakalayabilir mi?).
4. **Hiç kişisel veri içermeyen cümle yok** (0). Yanlış alarm ancak diğer kategorilerden (VKN, hesap no vb.) ölçülebilir.
   Temiz cümleleri kendi setimizden ekleyeceğiz.
5. **Kesme işaretli ek neredeyse yok** (telefon/e-posta/TC için 0, TC'de 1); yalnızca kişi adlarında 674. S2'nin bu kısmı
   corpus'la ölçülemez, **kendi test setimiz şart**.
6. **Telefon yazımları zengin:** 7 ana biçim (`0532 123 45 67`, `+90 ...`, `0 (532) ...`, `0532-123-...`, 10/11 hane bitişik...).
   Mevcut kalıbın hepsini yakaladığı görülüyor, ama `0 (532) 123 45 67` için yalnızca `(532) 123 45 67` kısmını yakalıyor
   (baştaki `0 ` dışarıda kalıyor). Yani **eşleşme tam mı, örtüşme mi sayılacak** kararı sonuçları değiştirecek (M2'de karar).

**Yöntem kararı:** Kalıpları yazarken/ayarlarken yalnızca *train* bölümüne bakacağız; *validation* ara kontrol,
*test* bölümü en sonda yalnızca bir kez ölçüm için kullanılacak (kuralları test'e göre ayarlamamak için).

**S3 için iki deney planı:**
- (a) Corpus'ta: biçim-only vs biçim + sağlama toplamı. Beklenti: kesinlik artar ama anma düşer (corpus TC'leri geçersiz).
- (b) Kendi setimizde: algoritmayla üretilmiş geçerli TC'ler ve geçersiz 11 haneli sayılar (sipariş no vb.). Burada kuralın
  yanlış pozitifleri azaltma etkisi temiz ölçülür.
İkisi yan yana tartışılır: kuralın gerçek faydası vs. corpus sınırlılığı.

---

## Corpus denetimi, ikinci tur

- **Veri kartı:** veri "tamamen sentetik" olarak tanıtılıyor; kartta etiketleme ve dil üretimi `machine-generated`, yazar Boran Toktay, CC-BY-4.0.
- **Çeşitlilik:** 103.923 cümlede 41.644 benzersiz cümle şablonu (rakamlar ve etiketli kısımlar çıkarılınca). Yani çeşitlilik var ama veri hâlâ şablonlardan türetilmiş.
- **TC'nin "diğer biçimleri" (4.465):** 3.037'si rakamlı ama ayırıcılı (`999 999 999 99` 1.396, `99999-999-999` 1.051, `999-9999-9999` 403, `9999 9999 999` 187),
  1.428'i yıldızlı/maskeli (`9999*****99` vb.). Maskeli olanlar zaten maskelenmiş yazım; rakam kalıbı onları bulamaz ve bulmamalı.
- **Telefon:** 16 cep-dışı etiket aslında 11 haneli, 5 ile başlayan uydurma değerler (`53900000000`): etiket gürültüsü (%0,15).
- **VKN:** 5.600 örnek 10 haneli saf rakam; 5 ile başlayanlar telefon kalıbına benzeyeceği için doğal yanlış alarm adayı.
- **E-posta etiketlerinden 18'i yalnızca 11 haneli rakamdan oluşuyor:** etiket gürültüsü. Ölçümde not edilecek.

---

## TC kimlik, e-posta, öncelik sırası

**Yapılan:** `kaliplar.py`'ye `TC_KIMLIK` ve `E_POSTA` kalıpları, `Kalip` sınıfı ve öncelik sırası; `maskele.py`'de çakışma çözümü
ve `tc_saglama` bayrağı; `python -m pii_maske "metin"` komutu. 42 test geçiyor.

**Öncelik sırası: E-POSTA > TC_KIMLIK > TELEFON.** Aynı rakam dizisine birden fazla kalıp uyabilir (araştırma sorusu S2).
- E-posta en üstte: yerel kısmında rakam olabilir (`05321234567@mail.com`); bütünü e-posta, içindeki rakam telefon sayılmaz.
- TC ile telefon karışmaz: TC `[1-9]` ile başlar, telefonun 11 haneli yazımı `0` ile başlar. Kalıplar kendiliğinden ayrışıyor.
- Çakışma kuralı: önceliği yüksek eşleşme kazanır, onunla çakışan düşük öncelikli eşleşme atılır.

**TC kalıbı:** `[1-9]\d{10}` (bitişik) veya `[1-9]\d{2}[\s-]\d{3}[\s-]\d{3}[\s-]\d{2}` (3-3-3-2 gruplu), solunda ve sağında rakam olmasın.
Bulunan sayı ayırıcılardan arındırılıp sağlama toplamına sokuluyor; kural `tc_saglama=False` ile kapatılabiliyor (Soru 3 deneyi).
Bilinçli karar: corpus'taki diğer gruplu yazımları (`99999-999-999`, `999-9999-9999`, `9999 9999 999`) yakalamıyoruz; insanların alışkın olduğu
tek gruplama 3-3-3-2. Kaçırılanlar S2 hata analizinde "yazım biçimi" kategorisi olacak. İsterse sonra genişletilmiş kalıpla karşılaştırırız.

**E-posta kalıbı:** yerel kısım `[\w.+-]+`, `@`, alan adı `[\w-]+(?:\.[\w-]+)*`, son nokta + en az 2 HARF. Cümle sonundaki nokta dışarıda kalıyor,
Türkçe harfler `\w` ile destekleniyor, kesme işaretli ek (`'a`) bitişi bozmuyor.

---

## Kendi test seti ve ölçüm modülü

**Kendi test seti (`data/ozel_test_seti.jsonl`, 135 cümle, `scripts/ozel_set_uret.py` ile üretilir, tohum sabit):**
telefon 33 (9 yazım biçimi, çoğu kesme işaretli ekle), TC 24 (bitişik, boşluklu, tireli; hepsi algoritmayla üretilmiş GEÇERLİ TC),
e-posta 22 (2'si rakamlı yerel kısım), çok veri içeren 10, negatif 46 (15 adet 11 haneli ama TC olmayan sipariş no vb., 8 VKN,
5 sabit hat, 10 karışık, 8 temiz cümle). Tüm değerler uydurma; gerçek kişi verisi yok.
**Neden:** corpus'ta kesme işaretli ek, temiz cümle ve geçerli TC / geçersiz 11 haneli zor negatif eksikti (S1, S2, S3).

**Ölçüm (`degerlendirme.py`, `scripts/olc.py`):** Kesinlik = TP/(TP+FP), Anma = TP/(TP+FN), F1.
İki eşleşme ölçütü yan yana: TAM (etiket + başlangıç/bitiş aynı; ana tablo) ve ÖRTÜŞME (etiket aynı + aralık kesişiyor).
Fark = sınır hatası. Hatalar nedenlerine göre sınıflanıyor (S2): sağlama toplamı reddetti, desteklenmeyen yazım biçimi,
başka kategoriyle karışma (ör. VKN), etiketsiz yerde yakaladı, sınır farkı. Maskeli TC'ler anma dışı bırakılıyor.
**Not:** eşleşme ölçütü kararı varsayılan olarak "ikisini birden raporla" şeklinde alındı (tam eşleşme ana ölçüt, örtüşme yan sütun).

**Kendi sette sonuç (TC sağlama açık):**
| Kategori | Kesinlik | Anma | F1 (tam) | Örtüşmede F1 |
|---|---|---|---|---|
| TELEFON | 0,867 | 0,907 | 0,886 | 0,977 |
| TC_KIMLIK | 1,000 | 1,000 | 1,000 | 1,000 |
| E_POSTA | 1,000 | 1,000 | 1,000 | 1,000 |

**Yorum ve sınırlılık:**
- TC ve e-postada 1,000 bir genelleme iddiası DEĞİL: set kalıpları yazan kişiler tarafından, bilinen yazımlarla hazırlandı.
  Gerçek sınama corpus'ta (M3). Bu sonuç "kalıplar tasarlandığı gibi çalışıyor" demek.
- **S3 (kendi sette):** sağlama toplamı kapalıyken TC'de 15 yanlış alarm (sipariş no vb. 11 haneli sayılar), kesinlik 0,674; açıkken 0 yanlış alarm,
  kesinlik 1,000, anma değişmiyor (1,000). Kural yanlış pozitifleri tamamen eledi.
- **Telefon hataları:** (i) 2 VKN (5 ile başlayan 10 haneli) telefon sanıldı, bu kalıbın gerçek sınırı;
  (ii) `0 (546) 951 45 48` yazımında kalıp baştaki `0 ` olmadan `(546) 951 45 48`'i buluyor: 4 sınır hatası,
  tam eşleşmede hata, örtüşmede doğru. Corpus'ta bu yazım 1.650 örnek, M3'te büyük etkisi beklenir.
  Düzeltme (kalıpta `0 (` yazımına izin vermek) sonraki sürümde (v0.4.0) train üzerinden değerlendirilmiştir.

---

## Corpus ölçümü, hata analizi ve iyileştirmeler

### Taban çizgisi: kalıp sürümü v0.3.0, BTX24 validation (10.392 cümle), tam eşleşme
| Kategori | Gold | Tahmin | TP | FP | FN | Kesinlik | Anma | F1 | Örtüşmede F1 |
|---|---|---|---|---|---|---|---|---|---|
| TELEFON | 1045 | 1118 | 878 | 240 | 167 | 0,785 | 0,840 | 0,812 | 0,966 |
| TC_KIMLIK (sağlama açık) | 851 | 41 | 41 | 0 | 810 | 1,000 | 0,048 | 0,092 | 0,092 |
| TC_KIMLIK (sağlama kapalı) | 851 | 618 | 618 | 0 | 233 | 1,000 | 0,726 | 0,841 | 0,841 |
| E_POSTA | 994 | 969 | 969 | 0 | 25 | 1,000 | 0,975 | 0,987 | 0,987 |
(Anma dışı: 149 maskeli TC.)

### Hata analizi (S2) ve her hatanın kalıba etkisi
1. **Telefon sınır hataları (167):** örtüşmede anma 1,000; hatanın tamamı `0 (535) 600 30 40` yazımında baştaki `0 `ın dışarıda kalması.
   **Düzeltme:** operatör kısmı `0\s?\(5\d{2}\)` yazımını da kabul ediyor.
2. **Telefon yanlış alarmı (73 gerçek):** 68 VKN, 3 IBAN, 2 etiket gürültüsü. VKN'ler 5 ile başlayan çıplak 10 haneli sayılar.
   **Düzeltme:** çıplak 10 haneli aday, hemen önünde `vergi no / vergi numarası / VKN` yazıyorsa telefon sayılmıyor.
   Sınır: ibare numaranın hemen önünde değilse kural kurtaramaz (kendi sette 6 örnek bilerek bu durumda).
3. **TC'de sağlama toplamı ikilemi:** sağlama açıkken anma 0,048 (805 etiket "sağlama toplamı reddetti"), kapalıyken 0,726.
   Corpus'ta negatif 11 haneli sayı olmadığı için yanlış alarm iki modda da 0; yani kuralın faydası corpus'ta ölçülemiyor.
   **Çözüm: üçüncü mod "bağlam":** sağlama toplamını geçen VEYA yakınında (solda 40, sağda 30 karakter) TC / T.C. / TCKN / kimlik / nüfus / vatandaş
   ipucu olan 11 haneli sayı TC sayılır.
4. **TC yazım biçimi (233):** `52082-685-179` (5-3-3), `190-1591-7580` (3-4-4) gibi gruplamalar. **Düzeltme:** rakamlar arasında tek boşluk/tire
   serbest (`[1-9](?:[ -]?\d){10}`); yanlış alarm riski sağlama/bağlam doğrulamasıyla kontrol altında.
   Kalan: `062 197 388 14` gibi 0 ile başlayan "TC"ler geçersiz (TC 0 ile başlamaz): etiket gürültüsü olarak sınıflanıyor.
5. **E-posta kaçırmaları (25):** `@lab`, `@test` gibi noktasız alan adları ve etiketi yalnızca rakamdan oluşan e-postalar (etiket gürültüsü).
   **Kalıp değişmedi:** noktasız alan adını kabul etmek yanlış alarm riskini artırır (`A@B`), bu yüzden bilinçli sınır olarak raporlanacak.
   Etiket gürültüsü artık anma dışı bırakılıp sayısı raporlanıyor. Ölçüm kodu "alan adında nokta yok" nedenini ayrı sayacak.

**Yöntem notu (önemli):** bu düzeltmeler *validation* hatalarına bakarak yapıldı. Genelleme için: önce `--bolum train` ile doğrulanacak,
nihai rakamlar `--bolum test` ile **tek sefer** alınacak. Taban çizgisi ile yeni sürüm aynı bölümlerde karşılaştırılacak.

### Kalıp sürümü v0.4.0: kendi test setinde (149 cümle; sete 14 cümle eklendi: 6 ibaresiz VKN, 4 ipuculu ama TC olmayan sayı, 4 hatalı yazılmış TC)
| Mod (TC) | FP | FN | Kesinlik | Anma | F1 |
|---|---|---|---|---|---|
| saglama | 0 | 4 | 1,000 | 0,886 | 0,939 |
| baglam | 4 | 0 | 0,897 | 1,000 | 0,946 |
| bicim | 19 | 0 | 0,648 | 1,000 | 0,787 |
Telefon: anma 1,000 (sınır hatası 0), 6 yanlış alarm = ibaresiz VKN (kuralın bilinen sınırı).

**Yorum (dikkat):** üç mod bir *ödünleşim* gösteriyor: sağlama = yanlış alarm yok ama düzgün yazılmamış gerçek TC'yi kaçırır;
biçim = hiçbirini kaçırmaz ama sipariş no gibi sayıları da maskeler; bağlam = ikisinin arası, ipucu kelimesi yakınındaki yanlış sayılara bedel öder
(kendi sette 4 yanlış alarm). Hangisinin "en iyi" göründüğü, sete koyduğumuz zor örnek oranına bağlı; bu yüzden F1 yerine FP/FN sayıları yorumlanmalı.
Gerçek uygulamada seçim, kaçırmanın mı yanlış alarmın mı daha maliyetli olduğuna bağlı (KVKK bağlamında kaçırmak genelde daha riskli).

---

## Sonuçlar: kalıp sürümü v0.4.0 (BTX24 validation + train)

**Kalıplar bu noktada DONDURULDU** (sonraki sürümlerde tahmin davranışı değişmeyecek; yalnızca ölçüm ve demo). Nihai rakam test bölümünden tek sefer alınacak.

### v0.3.0 → v0.4.0, validation (tam eşleşme)
| | v0.3.0 | v0.4.0 |
|---|---|---|
| TELEFON kesinlik / anma / F1 | 0,785 / 0,840 / 0,812 | **0,971 / 1,000 / 0,985** |
| TELEFON FP / FN | 240 / 167 | 31 / 0 |
| TC (sağlama) anma / F1 | 0,048 / 0,092 | 0,054 / 0,103 |
| TC (bağlam) anma / F1 | (mod yoktu) | **0,910 / 0,953** |
| E_POSTA anma / F1 | 0,975 / 0,987 | 0,976 / 0,988 |

### Genelleme: v0.4.0, validation vs train (bağlam modu, tam eşleşme)
| Kategori | Validation K / A / F1 | Train K / A / F1 |
|---|---|---|
| TELEFON | 0,971 / 1,000 / 0,985 | 0,971 / 0,998 / 0,984 |
| TC_KIMLIK | 1,000 / 0,910 / 0,953 | 1,000 / 0,901 / 0,948 |
| E_POSTA | 1,000 / 0,976 / 0,988 | 1,000 / 0,971 / 0,985 |
Validation ve train birbirine çok yakın: kalıpları validation hatalarına bakarak ayarlamak sonucu şişirmedi.

### S3: TC doğrulama modları
| Veri | Mod | FP | FN | Kesinlik | Anma | F1 |
|---|---|---|---|---|---|---|
| Train (corpus) | saglama | 1 | 6421 | 0,998 | 0,061 | 0,115 |
| Train (corpus) | baglam | 1 | 680 | 1,000 | 0,901 | 0,948 |
| Train (corpus) | bicim | 15 | 675 | 0,998 | 0,901 | 0,947 |
| Kendi set | saglama | 0 | 4 | 1,000 | 0,886 | 0,939 |
| Kendi set | baglam | 4 | 0 | 0,897 | 1,000 | 0,946 |
| Kendi set | bicim | 19 | 0 | 0,648 | 1,000 | 0,787 |

**Yorum:**
- Sağlama toplamı yanlış alarmı gerçekten azaltıyor: kendi sette 19 → 0; corpus'ta 15 → 1 (bu 15, "telefon" diye etiketlenmiş ama 11 haneli, 5 ile başlayan
  `54600000000` gibi etiket gürültüsü değerleri; biçim modunda TC sanılıyorlar). Ama sentetik TC'lerin çoğu geçersiz olduğu için sıkı modda anma çöküyor (0,061).
- Bağlam modu pratik denge: corpus'ta anma 0,901 ve yanlış alarm 1. Kendi sette maliyeti 4 yanlış alarm (ipucu kelimesi yakınındaki TC olmayan sayılar).
- **Bağlam penceresi cümle sınırını tanımıyor** (demo ile bulundu): "Sipariş no 12345678901 oluşturuldu. TC kimlik no: ..." metninde ilk sayı da sağdaki
  30 karakter içindeki ipucundan yararlanıyor. Bilinen sınır; gelecek çalışma: pencereyi cümle sonuyla kesmek.
- Kalan TC kaçırmalarının neredeyse hepsi etiket gürültüsü: 0 ile başlayan "TC"ler (train 675/680, validation 75/77). TC 0 ile başlayamaz.
  Bunlar anmadan çıkarılsa anma: train 0,999, validation 0,997.

### Etiket gürültüsü özeti (BTX24)
- TC etiketi 0 ile başlıyor (imkânsız): train 675, validation 75
- E-posta etiketi içinde `@` yok (yalnızca rakam): train 16, validation 1
- Telefon etiketi 11 haneli, 5 ile başlayan: train 15
- Maskeli TC (yıldızlı) anma dışı: train 1.119, validation 149

### Kalan hataların nedenleri (train, v0.4.0)
- **TELEFON FP 257:** 206 VKN (ibaresiz 5 ile başlayan 10 hane), 18 IBAN içindeki rakam dizileri, 16 e-posta etiketi gürültüsü, 17 "etiketsiz yerde".
  Son grubun büyük olasılıkla e-postanın yerel kısmında kalan 11 haneli rakamlar olduğu düşünülüyor (e-posta noktasız alan adı yüzünden bulunamayınca telefon sanılıyor);
  ölçüm kodu bu durumu artık "başka kategoriyle karışma: E_POSTA" olarak ayrı sayıyor.
- **E_POSTA FN 229:** 228'i noktasız alan adı (`@test`, `@beta`, `@sandbox`, `@staging`). Bilinçli sınır (kabul etmek `A@B` yanlış alarmı riskini artırır).
- **TC FP 1:** `55000000000` (rastlantıyla sağlama toplamını geçen 11 haneli sayı).

---

## Canlı demo

`python -m pii_maske.demo` (yalnızca standart kütüphane): tarayıcıda metin yazılır; maskeli metin, orijinal metinde vurgulanan bulunanlar, konum tablosu ve
üç TC modunun karşılaştırması görünür. Sunucu yalnızca 127.0.0.1'e açık; metin dışarı çıkmaz. Hazır örnekler: hepsi bir arada, sipariş no (TC değil),
TC ipucu var, bağlam penceresinin sınırı, VKN + parantezli telefon, e-posta içinde rakam.
Kalıp davranışı değişmedi (v0.4.0 ile aynı); 72 test.
