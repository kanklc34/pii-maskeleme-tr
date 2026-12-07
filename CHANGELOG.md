# Değişiklik Günlüğü

## Tarayıcı eklentisi (eklenti/)
- Yapıştırılan metni sohbet sitelerine gitmeden maskeleyen Chrome/Edge eklentisi; kalıplar `eklenti/maske.js` içinde
- JavaScript sürümü Python sürümüyle 3197 metin üzerinde karşılaştırılır (`scripts/esdeger_veri_uret.py`, `eklenti/test/`)
- Python paketinin davranışı değişmedi

## 0.5.0
- Canlı demo: `python -m pii_maske.demo`
- Ölçüm: bulunamayan e-postanın içinde kalan telefon yanlış alarmları ayrı sınıflanır

## 0.4.0
- Telefon: `0 (5XX) ...` yazımı; çıplak 10 haneli sayının önünde "vergi no / VKN" varsa telefon sayılmaz
- T.C. kimlik: üç doğrulama modu (`saglama`, `baglam`, `bicim`); rakamlar arasında tek boşluk veya tire serbest
- Ölçüm: etiket gürültüsü anma dışı, hata nedeni sınıflaması, modların karşılaştırması
- Kendi test seti 149 cümleye çıkarıldı

## 0.3.0
- Kendi test seti ve ölçüm modülü (kesinlik, anma, F1; tam ve örtüşme eşleşmesi)

## 0.2.0
- T.C. kimlik ve e-posta kalıpları, kalıp önceliği ve çakışma çözümü

## 0.1.x
- Telefon kalıbı, T.C. sağlama toplamı, veri kümesi denetimi
