# Sunumda kullanılacak örnek metinler

Tüm değerler uydurmadır (`example.com` alan adı örnek amaçlı ayrılmıştır). Aynı metinler canlı demoda
(`web/index.html`) "Gerçek hayat" düğmeleriyle de yüklenir; oradan "Metni panoya kopyala" ile alınabilir.

## 1. Sahte müşteri mesajı

```text
Sipariş no 12345678901 ile ilgili yardım istiyorum, kargom üç gündür gelmedi. Bana 0532 123 45 67 numarasından ya da deniz.ornek@example.com adresinden ulaşabilirsiniz. Kimlik doğrulama için T.C. kimlik numaram: 10000000146.
```

Beklenen (bağlam modu): sipariş numarası **korunur**; telefon, e-posta ve T.C. kimlik numarası maskelenir.

```text
Sipariş no 12345678901 ile ilgili yardım istiyorum, kargom üç gündür gelmedi. Bana [TELEFON] numarasından ya da [E_POSTA] adresinden ulaşabilirsiniz. Kimlik doğrulama için T.C. kimlik numaram: [TC_KIMLIK].
```

ChatGPT'ye eklenecek soru: `Bu mesaja kibar bir cevap yaz ve beni nasıl arayacağını da belirt.`

## 2. Sahte CV

```text
DENİZ ÖRNEK
Yazılım Mühendisliği Öğrencisi

İletişim
E-posta: deniz.ornek@example.com
Telefon: +90 532 123 45 67
Adres: Örnek Mahallesi, Deneme Sokak No: 12/4, Kadıköy / İstanbul
LinkedIn: linkedin.com/in/deniz-ornek

Eğitim
İstanbul Örnek Üniversitesi, Yazılım Mühendisliği (2023 - 2027), öğrenci no: 2301234567

Deneyim
Stajyer Yazılım Geliştirici, Örnek Teknoloji A.Ş. (Yaz 2026)
- Python ile veri temizleme betikleri yazdım.
- Müşteri destek ekibi için basit bir raporlama aracı geliştirdim.

Referans: Prof. Dr. Ayşe Deneme, ayse.deneme@example.edu.tr, 0533 555 01 23
```

Beklenen: iki e-posta ve iki telefon maskelenir. **Ad, adres ve LinkedIn adresi maskelenmeden kalır** (projenin kapsam dışı bıraktığı bilgiler); öğrenci numarası (10 hane, 5 ile başlamıyor) yanlışlıkla maskelenmez.

ChatGPT'ye eklenecek soru: `Bu CV'yi 3 maddede özetle ve iletişim bilgilerini ayrı bir satırda yaz.`

## Kendi CV'nizi denerseniz

Önce gerçek CV'yi hiçbir siteye göndermeden `web/index.html` sayfasına (veya eklentinin açılır penceresindeki "Burada deneyin" alanına) yapıştırıp
neyin maskelendiğine ve neyin kaldığına bakın. Ad, adres, okul ve işyeri her zaman kalır; yalnızca telefon, e-posta ve T.C. kimlik no maskelenir.
Ekranda gerçek bilgilerinizi göstermek istemiyorsanız sahte CV'yi kullanın.
