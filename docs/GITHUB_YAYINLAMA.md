# GitHub'da yayınlama adımları

Amaç: sunumda bilgisayarınızı getirmeseniz bile, herhangi bir bilgisayardan (1) kodu açıp gösterebilmek, (2) canlı demoyu tarayıcıda çalıştırabilmek,
(3) eklentiyi birkaç dakikada kurabilmek.

## 1. Depoyu açın
(Depo zaten açıldıysa bu adımı atlayın: `github.com/kanklc34/pii-maskeleme-tr`. Yalnızca yeni ve değişen dosyaları yükleyin, mevcut `LICENSE` dosyasına dokunmayın.)

1. github.com → sağ üstte **+** → **New repository**.
2. Ad: `pii-maskeleme-tr`. Görünürlük: **Public** (Pages ve release'ler herkese açık olsun). "Add a README" kutusunu işaretlemeyin.
3. **Create repository**.

## 2. Dosyaları yükleyin
Proje klasörünün **içeriğini** (klasörün kendisini değil) depoya sürükleyin: **uploading an existing file** bağlantısı → dosyaları ve klasörleri sürükle → **Commit changes**.
Git biliyorsanız: `git init`, `git add .`, `git commit -m "İlk sürüm"`, `git remote add origin <adres>`, `git push -u origin main`.

Yüklemeyin: raporun Word/PDF dosyası (kapakta okul numaranız var), `data/raw/` içine indirdiğiniz BTX24 verisi (lisans gereği kaynak göstermek şartıyla paylaşılabilir ama büyüktür; `.gitignore` zaten dışarıda bırakır).

## 3. Canlı demoyu açın (GitHub Pages)
**Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main`, klasör `/ (root)` → Save.**
1-2 dakika sonra adres görünür: `https://<kullanıcı-adınız>.github.io/pii-maskeleme-tr/` (doğrudan canlı demoya yönlendirir).
Sunumdan önce bu adresi açıp bir örnek düğmesine tıklayarak deneyin.

## 4. İki ayrı release
**Releases → Create a new release.** İki kez, ayrı etiketlerle:

**Release 1: Tarayıcı eklentisi**
- Tag: `eklenti-1.0.0`  · Başlık: `Tarayıcı eklentisi 1.0.0`
- Dosya: `pii-maske-eklenti-1.0.0.zip` (sürükleyip bırakın)
- Açıklama: aşağıdaki "Eklenti açıklaması".

**Release 2: Python paketi ve ölçüm kodu**
- Tag: `paket-0.5.0`  · Başlık: `Python paketi ve ölçüm kodu`
- Dosya: `pii-maskeleme-tr-paket-0.5.0.zip`
- Açıklama: aşağıdaki "Paket açıklaması".

### Eklenti açıklaması
ChatGPT, Claude veya Gemini sohbet kutusuna yapıştırılan metindeki cep telefonu, T.C. kimlik numarası ve e-postayı sohbete gitmeden önce maskeleyen Chrome/Edge eklentisi.
Kurulum: zip'i bir klasöre çıkarın → `chrome://extensions` → Geliştirici modu → Paketlenmemiş öğe yükle → klasörü seçin.
Yalnızca yapıştırmayı denetler; ad-soyad ve adres maskelenmez. Hiçbir veri toplamaz veya göndermez.

### Paket açıklaması
Türkçe metinlerde kalıplı kişisel verileri düzenli ifadelerle bulup maskeleyen Python paketi, ölçüm betikleri, 149 cümlelik test seti, 72 test ve karar günlüğü.
Python 3.9+; yalnızca standart kütüphane. `python -m pii_maske.demo` ile yerel demo açılır.

## 5. Sunumdan önce kontrol listesi
- [ ] Pages adresi açılıyor, "Sahte CV" düğmesi çalışıyor.
- [ ] Eklenti zip'i **Releases** sayfasından indirilip temiz bir Chrome'a kurulabiliyor.
- [ ] `src/pii_maske/kaliplar.py`, `dogrulama.py`, `maskele.py` dosyaları GitHub'da tarayıcıdan açılıyor (kod gösterimi için).
- [ ] Telefonunuza ya da USB belleğe yedek: Pages adresi, iki zip, ve ChatGPT demosunun 30 saniyelik ekran kaydı.
- [ ] Okul bilgisayarında tarayıcı ilkesi eklenti kurulumunu engelliyorsa: web demosu ve ekran kaydı yedeğiniz.
