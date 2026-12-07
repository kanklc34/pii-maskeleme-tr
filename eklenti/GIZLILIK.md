# PII Maske gizlilik açıklaması

**PII Maske hiçbir veri toplamaz, saklamaz veya göndermez.**

- Yapıştırdığınız metin yalnızca tarayıcınızda, eklentinin kendi kodunda işlenir. Eklenti hiçbir ağ isteği yapmaz; üçüncü taraf sunucu, analiz veya reklam hizmeti yoktur.
- Metnin kendisi hiçbir yerde saklanmaz.
- Tarayıcıda yalnızca üç ayar saklanır (koruma açık/kapalı, T.C. kimlik modu, bugüne kadar maskelenen toplam adet). Bunlar `chrome.storage.local` içindedir, cihazınızdan çıkmaz ve eklentiyi kaldırınca silinir.
- Eklenti yalnızca `chatgpt.com`, `chat.openai.com`, `claude.ai` ve `gemini.google.com` sayfalarında çalışır ve yalnızca yapıştırma olayında panodaki metne bakar.
- Maskeleme eksiksiz değildir: ad-soyad ve adres gibi kalıpsız bilgiler ile elle yazılan metin maskelenmez.
