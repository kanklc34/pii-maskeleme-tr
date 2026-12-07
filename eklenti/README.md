# PII Maske: tarayıcı eklentisi

ChatGPT, Claude veya Gemini sohbet kutusuna metin yapıştırdığınızda, metindeki **cep telefonu, T.C. kimlik numarası ve e-postayı** sohbete gitmeden önce `[TELEFON]`, `[TC_KIMLIK]`, `[E_POSTA]` ile değiştirir. Orijinal metin sayfaya ulaşmaz. Her şey tarayıcınızda çalışır; hiçbir sunucuya veri gönderilmez.

```text
Yapıştırdığınız : Bana 0532 123 45 67 ya da ali.veli@example.com adresinden ulaşın.
Sohbete giden   : Bana [TELEFON] ya da [E_POSTA] adresinden ulaşın.
```

Kalıplar, projenin Python paketindeki (`src/pii_maske/`) kalıpların JavaScript karşılığıdır (`maske.js`). Aynı kalıplar, aynı kontrol işlevleri, aynı öncelik sırası (e-posta > T.C. > telefon). Ölçümler (kesinlik, anma) Python sürümüyle yapılmıştır; JavaScript sürümünün aynı sonucu verdiği aşağıdaki testlerle denetlenir.

## Windows'ta Chrome (veya Edge) ile kurulum

1. Bu `eklenti` klasörünü bilgisayarınıza çıkarın (zip ise önce açın).
2. Chrome'da adres çubuğuna `chrome://extensions` yazın (Edge: `edge://extensions`).
3. Sağ üstten **Geliştirici modu**nu açın.
4. **Paketlenmemiş öğe yükle**'ye tıklayıp `eklenti` klasörünü seçin (içinde `manifest.json` görünen klasör).
5. Araç çubuğundaki yapboz simgesinden **PII Maske**'yi sabitleyin.

Klasörü sildiğinizde veya taşıdığınızda eklenti çalışmaz; yerinde bırakın.

## Kullanım

- Simgeye tıklayınca açılan pencerede koruma açılıp kapanır, T.C. kimlik modu seçilir (**bağlam**, sağlama, biçim; anlamları projenin raporunda açıklanmıştır) ve "Burada deneyin" alanında metin canlı denenir.
- Bir sohbet sayfasında kişisel veri içeren metin yapıştırınca alt ortada kısa bir bildirim görünür: "2 kişisel veri maskelendi (1 telefon, 1 e-posta)".
- Metinde kişisel veri yoksa yapıştırmaya hiç dokunulmaz.

## Sınırlar (bilerek)

- Yalnızca **yapıştırmayı** denetler. Elle yazılan metin, sürükle-bırak ve dosya yükleme maskelenmez.
- Yalnızca telefon, T.C. kimlik no ve e-posta. **Ad-soyad ve adres maskelenmez.**
- Çalıştığı siteler: `chatgpt.com`, `chat.openai.com`, `claude.ai`, `gemini.google.com`. Başka siteye eklemek için `manifest.json` içindeki `matches` listesine yazın.
- Projedeki sınırların hepsi geçerlidir (bağlam penceresi cümle sınırını tanımaz, VKN kuralı yalnızca ibare hemen önündeyse çalışır vb.).
- Sitelerin sohbet kutusu zamanla değişebilir. Eklenti, sitenin kendi yapıştırma koduna maskeli metni vererek çalışır; bir site yapıştırmayı farklı işlerse çalışmayabilir.

## Testler

```bash
python scripts/esdeger_veri_uret.py     # Python sürümünden beklenen çıktıları üretir (isteğe bağlı; üretilmiş hali depoda)
cd eklenti && node --test               # JavaScript sürümü Python sürümüyle aynı mı? (Node 20+)
python test/e2e_tarayici.py . test_sayfasi   # isteğe bağlı: gerçek Chrome'da yapıştırma (playwright, Chrome gerekir)
```

`esdeger.test.js`, kendi test setinin 149 cümlesini, 48 elle yazılmış sınır durumunu ve 3000 sabit tohumlu rastgele metni üç T.C. modunda Python çıktısıyla karşılaştırır (Türkçe İ/ı, emoji, ASCII dışı rakamlar dahil).

## Dosyalar

| Dosya | Ne yapar |
|---|---|
| `manifest.json` | Eklentinin kimliği: adı, izinleri (yalnızca `storage`), hangi sitelerde çalışacağı |
| `maske.js` | Python paketinin JavaScript karşılığı: kalıplar, sağlama toplamı, `bul()`, `maskele()` |
| `icerik.js` | Sohbet sayfasına yerleşir; yapıştırma olayını yakalar, maskeler, bildirim gösterir |
| `popup.html`, `popup.css`, `popup.js` | Simgeye tıklayınca açılan pencere: ayarlar ve deneme alanı |
| `icons/` | Simgeler (16, 32, 48, 128 piksel) |
| `GIZLILIK.md` | Gizlilik açıklaması |
| `STORE_BILGI.md` | Chrome Web Store başvurusu için hazır metinler |
| `test/`, `test_sayfasi/` | JavaScript testi, Python'dan üretilmiş beklenen çıktılar, tarayıcı testi ve test sayfası |
