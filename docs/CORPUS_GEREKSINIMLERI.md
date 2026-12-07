# Corpus gereksinimleri

Projenin 3 araştırma sorusunu ölçebilmek için seçilen corpus şunları karşılamalı.
`scripts/corpus_denetle.py` bu listeyi veriye bakarak otomatik kontrol eder.

| # | Araştırma sorusu | Corpus'ta ne olmalı | Yetmezse |
|---|---|---|---|
| S1 | Kalıplar etiketli veride kişisel verilerin ne kadarını yakalıyor (kesinlik, anma)? | TELEFON, TC, E-POSTA için karakter konumlu etiketler; her birinden yeterli örnek; hiç kişisel veri içermeyen cümleler (yanlış alarm için) | Kendi setimizle tamamlanır |
| S2 | Hangi durumlarda hata yapıyor (kesme işareti, yazım biçimleri, rakam karışması)? | Kesme işaretli ekli, farklı biçimli numaralar, rakam dizisine benzeyen etiketsiz sayılar | Kendi sette bilinçli "zor örnekler" |
| S3 | TC için sağlama toplamı eklenince yanlış pozitifler ne kadar azalıyor? | Hem geçerli TC'ler hem de TC'ye benzeyen ama geçersiz 11 haneli sayılar | Kendi sette geçerli TC (algoritmayla üretilmiş) ve geçersiz 11 haneli sayılar |

## Ek koşullar
- **Lisans** ve **kaynak** (kim hazırlamış, ne zaman).
- **Gerçek mi sentetik mi?** Sentetikse sonuçlar gerçek metne olduğu gibi genellenemez; sınırlılık olarak belgelenir.
- **Etiket biçimi:** karakter konumu (başlangıç, bitiş), bizim `Eslesme` biçimiyle aynı.

## Gerçek mi sentetik mi? (doğrulandı)
BTX24 veri kartı: tamamen sentetik, etiketleme ve dil üretimi `machine-generated`, yazar Boran Toktay.

## Bilinen risk
Sentetik veri kümelerinde TC numaraları çoğu zaman rastgele üretilir ve sağlama toplamını geçmez.
Bu durumda S3'te kural eklemek anmayı düşürür. Denetim bunu "UYARI" olarak gösterir;
çözüm: kendi test setimizde geçerli TC kullanmak ve bu durumu tartışmak (bu da değerli bir bulgudur).

## Denetim sonucu (BTX24)
Kaynak: `BTX24/turkish-privacy-pii-ner`, CC-BY-4.0, 103.923 cümle. Ayrıntı: `KARAR_GUNLUGU.md`.

| Soru | Durum | Not |
|---|---|---|
| S1 | Karşılıyor (kısmen) | Telefon/TC/e-posta bol; temiz (kişisel veri içermeyen) cümle yok, kendi setten eklenir |
| S2 | Kısmen | Yazım biçimleri bol; kesme işaretli ek yok, kendi set şart |
| S3 | Corpus tek başına yetmez | TC'lerin ~%91'i geçersiz; kendi sette geçerli TC + geçersiz 11 haneli negatifler şart |

Karar: BTX24 ana corpus olarak **kalıyor**; eksikler kendi test setiyle tamamlanıyor.
