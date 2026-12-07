# Chrome Web Store başvurusu için hazır metinler

Başvuruyu yalnızca siz yapabilirsiniz: geliştirici hesabı açmak (tek seferlik 5 dolar kayıt ücreti, Google hesabı), paketi yüklemek ve incelemeye göndermek sizin adınıza yapılır. İnceleme süresini önceden bilemeyiz; sunumdan önce yayınlanmasına güvenmeyin, eklentiyi "Paketlenmemiş öğe yükle" ile kullanın.

**Paket:** `eklenti` klasörünün **içeriğini** zip'leyin (`manifest.json` zip'in kökünde olmalı). `test/` ve `test_sayfasi/` klasörlerini paketten çıkarın.

## Ad
PII Maske

## Kısa açıklama (en çok 132 karakter; manifest'tekiyle aynı)
Yapıştırılan metindeki telefon, T.C. kimlik no ve e-postayı yapay zekâ sohbetine gitmeden önce maskeler. Cihazda çalışır.

## Ayrıntılı açıklama
ChatGPT, Claude veya Gemini sohbet kutusuna metin yapıştırdığınızda, metindeki cep telefonu, T.C. kimlik numarası ve e-posta adreslerini sohbete gitmeden önce [TELEFON], [TC_KIMLIK] ve [E_POSTA] ile değiştirir.

• Her şey tarayıcınızda çalışır; metin hiçbir sunucuya gönderilmez.
• T.C. kimlik numarası için sağlama toplamı kuralı ve bağlam ipuçları kullanılır; sipariş numarası gibi sayılar gereksiz yere maskelenmez. Üç mod seçilebilir.
• Kişisel veri içermeyen metinlere dokunulmaz.
• Açılır pencerede metni canlı deneyebilirsiniz.

Sınırlar: yalnızca yapıştırmayı denetler; ad-soyad ve adres maskelenmez; hiçbir maskeleme yöntemi eksiksiz değildir.

Bu eklenti, Doğal Dil İşlemeye Giriş dersi kapsamındaki bir projenin parçasıdır.

## Tek amaç (single purpose)
Yapay zekâ sohbet sitelerine yapıştırılan metindeki telefon, T.C. kimlik numarası ve e-postayı yapıştırma sırasında maskelemek.

## İzin gerekçeleri
- **storage:** Koruma açık/kapalı ayarını, T.C. modunu ve maskelenen toplam adedi bu tarayıcıda saklamak için.
- **İçerik betiği, siteler (chatgpt.com, chat.openai.com, claude.ai, gemini.google.com):** Bu sitelerde yapıştırma olayını görüp panodaki metni maskeleyerek sohbet kutusuna vermek için. Başka site, geniş ana bilgisayar izni veya uzaktan kod yoktur.

## Veri kullanımı beyanı
Kullanıcı verisi toplanmaz, satılmaz, aktarılmaz. Yapıştırılan metin yalnızca cihazda, bellek içinde işlenir. Gizlilik politikası: `GIZLILIK.md` içeriğini herkese açık bir sayfada (ör. GitHub deposu) yayınlayıp bağlantısını girin; mağaza kullanıcı verisini işleyen eklentilerde politika bağlantısı isteyebilir.

## Görseller (sizin hazırlamanız gerekir)
En az bir ekran görüntüsü (1280x800 veya 640x400). Öneri: açılır pencere ve bir sohbet sayfasında bildirim.
