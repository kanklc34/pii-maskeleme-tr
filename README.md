# pii-maskeleme-tr

Türkçe metinlerde **kalıplı** kişisel verileri (cep telefonu, T.C. kimlik numarası, e-posta) düzenli ifadelerle (regex) bulup maskeleyen küçük bir Python aracı. Aracın ne kadar doğru çalıştığını ölçen kod, tarayıcıda çalışan bir demo ve bir tarayıcı eklentisi de içerir. Doğal Dil İşlemeye Giriş dersi kapsamında geliştirilmiştir.

```text
Ali 10000000146, 0532 123 45 67, ali@example.com
→ Ali [TC_KIMLIK], [TELEFON], [E_POSTA]
```

Yalnızca standart kütüphane kullanır (ölçüm ve veri indirme betikleri için isteğe bağlı bağımlılıklar vardır).

## Hızlı başlangıç (bilgisayar kurmadan)

| Ne yapmak istiyorsunuz? | Nereden |
|---|---|
| Canlı demoyu tarayıcıda açmak (kurulum yok) | GitHub Pages: repo ayarlarında Pages açıldığında `…github.io/<repo-adı>/` adresi; ya da `web/index.html` dosyasını indirip çift tıklamak |
| Tarayıcı eklentisini kurmak | **Releases** sayfasındaki `pii-maske-eklenti-*.zip`; kurulum adımları `eklenti/README.md` içinde |
| Python paketini çalıştırmak | **Releases** sayfasındaki `pii-maskeleme-tr-paket-*.zip` ya da bu depoyu klonlamak |
| Sunumdaki örnek metinler | `sunum/ORNEK_METINLER.md` (hepsi uydurma değerler) |

## Kurulum

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[test]"
pytest                           # 72 test
```

## Kullanım

```bash
python -m pii_maske "Ali 10000000146, 0532 123 45 67, ali@example.com"
python -m pii_maske --tc-mod saglama "..."      # saglama | baglam (varsayılan) | bicim
python -m pii_maske.demo                        # tarayıcıda demo: http://127.0.0.1:8765
```

```python
from pii_maske import bul, maskele

maskele("Ara: 0532 123 45 67")                  # 'Ara: [TELEFON]'
bul("TC kimlik no: 10000000146")                # eşleşmelerin etiketi ve karakter konumları
maskele("Sipariş no 12345678901", tc_mod="bicim")
```

Demo yalnızca kendi bilgisayarınızdan (127.0.0.1) erişilebilir; metin dışarı gönderilmez.

## Tarayıcı eklentisi

`eklenti/` klasörü, aynı kalıpların JavaScript karşılığını bir Chrome/Edge eklentisi olarak sunar: ChatGPT, Claude veya Gemini sohbet kutusuna yapıştırılan metindeki telefon, T.C. kimlik no ve e-posta, sohbete gitmeden önce maskelenir. Kurulum, sınırlar ve testler için `eklenti/README.md`.

## Nasıl çalışır?

Her kalıp iki parçadan oluşur: bir **regex** aday bulur, bir **kontrol işlevi** adayın gerçekten kişisel veri olup olmadığına karar verir. Aynı rakam dizisine birden fazla kalıp uyarsa öncelik sırası belirler: **e-posta > T.C. kimlik > telefon**.

T.C. kimlik numarası için üç doğrulama modu vardır:

| Mod | Kural | Ödünleşim |
|---|---|---|
| `saglama` | Yalnızca sağlama toplamını geçen 11 haneli sayılar | Yanlış alarm az; hatalı yazılmış gerçek T.C. kaçar |
| `baglam` (varsayılan) | Sağlama toplamını geçen **veya** yakınında (solda 40, sağda 30 karakter) "TC", "kimlik", "nüfus" gibi bir ipucu olan sayılar | Dengeli; ipucu yakınındaki T.C. olmayan sayı da maskelenir |
| `bicim` | 11 haneli her sayı | Hiçbirini kaçırmaz; sipariş no gibi sayılar da maskelenir |

Telefonda `5` ile başlayan çıplak 10 haneli sayının hemen önünde "vergi no" ya da "VKN" yazıyorsa telefon sayılmaz.

## Ölçüm

Üç araştırma sorusu: **S1** kalıplar etiketli veride kişisel verilerin ne kadarını doğru yakalıyor (kesinlik, anma)? **S2** hangi durumlarda hata yapıyor ve nedenleri neler? **S3** T.C. için sağlama toplamı eklenince yanlış pozitifler ne kadar azalıyor?

```bash
python scripts/ozel_set_uret.py                          # kendi test setini üretir (149 cümle)
python scripts/olc.py --veri ozel                        # kendi sette ölçüm
python scripts/veri_indir.py                             # BTX24 veri kümesini indirir (pip install -e ".[veri]")
python scripts/olc.py --veri corpus --bolum validation   # corpus'ta ölçüm
```

Kalıplar train/validation bölümlerine bakılarak geliştirilmiştir; test bölümü kalıplar dondurulduktan sonra bir kez çalıştırılmıştır.

BTX24 test bölümü, `baglam` modu, tam eşleşme:

| Kategori | Kesinlik | Anma | F1 |
|---|---|---|---|
| Telefon | 0,977 | 0,999 | 0,988 |
| T.C. kimlik | 1,000 | 0,916 | 0,956 |
| E-posta | 1,000 | 0,973 | 0,986 |

Bu sonuçlar sentetik veriyle elde edilmiştir ve gerçek metne aynen genellenmez. Kalan hataların büyük bölümü verideki etiket hatalarından (ör. 0 ile başlayan "T.C." etiketleri) gelir. Ayrıntılar için `docs/KARAR_GUNLUGU.md` dosyasına bakın.

## Sınırlar

- Yalnızca kalıplı veriler kapsanır: **ad-soyad ve adres bulunmaz** (regex ile güvenilir yakalanamaz).
- Telefonda yalnızca cep numaraları (5 ile başlayanlar) kapsanır; sabit hat kapsam dışıdır.
- Noktasız e-posta alan adları (`kullanici@test`) desteklenmez.
- Bağlam modunda ipucu penceresi cümle sınırını tanımaz.
- "Vergi no / VKN" kuralı, ibare numaranın hemen önünde değilse çalışmaz.

## Proje yapısı

| Yol | İçerik |
|---|---|
| `src/pii_maske/kaliplar.py` | Kalıplar (regex) ve kontrol işlevleri, öncelik listesi |
| `src/pii_maske/maskele.py` | `bul()` ve `maskele()` |
| `src/pii_maske/dogrulama.py` | T.C. kimlik sağlama toplamı |
| `src/pii_maske/degerlendirme.py` | Kesinlik, anma, F1; tam ve örtüşme eşleşmesi; hata nedeni sınıflaması |
| `src/pii_maske/corpus.py` | Veri kümesi yükleme ve denetimi |
| `src/pii_maske/demo.py` | Tarayıcı demosu |
| `scripts/` | Veri indirme, veri denetimi, test seti üretimi, ölçüm |
| `data/ozel_test_seti.jsonl` | Kendi test setimiz (uydurma değerler, gerçek kişi verisi yok) |
| `tests/` | Birim testleri |
| `docs/` | Karar günlüğü, corpus gereksinimleri |

## Veri ve atıf

Ölçümde [BTX24 / Turkish Privacy PII NER Dataset](https://huggingface.co/datasets/BTX24/turkish-privacy-pii-ner) (Boran Toktay, CC BY 4.0) kullanılmıştır. Veri depoya dahil değildir; `scripts/veri_indir.py` ile indirilir. Veri kartına göre tamamen sentetiktir.

## Notlar

- Kod, yapay zekâ desteğiyle geliştirilmiştir.
- Lisans: MIT (`LICENSE` dosyası).
