"""Eklentiyi gerçek Chrome'a yükleyip yapıştırmayı dener (isteğe bağlı uçtan uca test).

Gerekenler: playwright (pip install playwright), Chrome, ve test sayfası klasörü
(index.html: bir textarea, bir contenteditable, bir ProseMirror editörü, bir input).
Kullanım:  python e2e_tarayici.py <eklenti_klasoru> <site_klasoru> [ekran_goruntusu_klasoru]

Eklenti yalnızca ChatGPT, Claude ve Gemini sitelerinde çalışır. Bu betik eklentiyi geçici bir klasöre kopyalar,
kopyadaki manifest'e http://127.0.0.1/* eşleşmesini ve sabit bir anahtar (sabit eklenti kimliği) ekler;
asıl eklenti klasörüne dokunmaz.
"""
import base64
import hashlib
import http.server
import json
import shutil
import socketserver
import sys
import tempfile
import threading
from functools import partial
from pathlib import Path

from playwright.sync_api import sync_playwright

ASIL_EKLENTI, SITE = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
EKRAN = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else None
PORT = 0   # 0: boş bir port seçilir

KISISEL = ("Sipariş no 12345678901 hazır, kargo yarın çıkıyor. "
           "Bana 0532 123 45 67 ya da ali.veli@example.com adresinden ulaşın. T.C. kimlik no: 10000000146.")
BEKLENEN = ("Sipariş no 12345678901 hazır, kargo yarın çıkıyor. "
            "Bana [TELEFON] ya da [E_POSTA] adresinden ulaşın. T.C. kimlik no: [TC_KIMLIK].")  # bağlam modu
TEMIZ = "Bugün hava çok güzel, toplantı saat 15:30'da."

sonuclar = []


def hazirla():
    """Eklentinin test kopyasını ve kimliğini döndürür."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    kopya = Path(tempfile.mkdtemp(prefix="eklenti_test_")) / "eklenti"
    shutil.copytree(ASIL_EKLENTI, kopya, ignore=shutil.ignore_patterns("test", "test_sayfasi"))
    anahtar = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    der = anahtar.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    kimlik = "".join(chr(ord("a") + int(h, 16)) for h in hashlib.sha256(der).hexdigest()[:32])
    manifest = json.loads((kopya / "manifest.json").read_text(encoding="utf-8"))
    manifest["key"] = base64.b64encode(der).decode()
    manifest["content_scripts"][0]["matches"].append("http://127.0.0.1/*")
    (kopya / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return kopya, kimlik


def kontrol(ad, gelen, beklenen):
    ok = gelen == beklenen
    sonuclar.append(ok)
    print(("GEÇTİ " if ok else "KALDI ") + ad)
    if not ok:
        print("   beklenen:", repr(beklenen))
        print("   gelen   :", repr(gelen))


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Sunucu(socketserver.TCPServer):
    allow_reuse_address = True


def main():
    sunucu = Sunucu(("127.0.0.1", PORT), partial(Sessiz, directory=str(SITE)))
    port = sunucu.server_address[1]
    threading.Thread(target=sunucu.serve_forever, daemon=True).start()
    EKLENTI, ext_id = hazirla()
    profil = Path(tempfile.mkdtemp(prefix="e2e_profil_"))
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(profil), channel="chrome", headless=True,
            args=[f"--disable-extensions-except={EKLENTI}", f"--load-extension={EKLENTI}", "--headless=new"],
        )
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=f"http://127.0.0.1:{port}")
        sayfa = ctx.new_page()
        sayfa.goto(f"http://127.0.0.1:{port}/index.html")
        sayfa.wait_for_timeout(500)

        def panoya(metin):
            sayfa.evaluate("t => navigator.clipboard.writeText(t)", metin)

        def yapistir(secici):
            sayfa.click(secici)
            sayfa.keyboard.press("Control+A")
            sayfa.keyboard.press("Delete")
            sayfa.keyboard.press("Control+V")
            sayfa.wait_for_timeout(250)

        for ad, secici, oku in [
            ("textarea", "#ta", lambda: sayfa.input_value("#ta")),
            ("input", "#inp", lambda: sayfa.input_value("#inp")),
            ("contenteditable (kendi paste işleyicisi var)", "#ce", lambda: sayfa.inner_text("#ce")),
            ("ProseMirror editörü", "#pm .ProseMirror", lambda: sayfa.evaluate("window.pmMetin()")),
        ]:
            panoya(KISISEL)
            yapistir(secici)
            kontrol(f"{ad}: kişisel veri maskelendi", oku(), BEKLENEN)
            panoya(TEMIZ)
            yapistir(secici)
            kontrol(f"{ad}: temiz metin aynen yapıştı", oku(), TEMIZ)

        # Bildirim kutusu (shadow DOM kapalı olduğundan varlığı ev öğesinden kontrol edilir)
        panoya(KISISEL)
        yapistir("#ta")
        kontrol("bildirim öğesi sayfada", sayfa.locator("[data-pii-maske]").count(), 1)

        # Kapalıyken dokunmamalı: ayarı depolamadan değiştir
        print("eklenti kimliği:", ext_id)

        pop = ctx.new_page()
        pop.set_viewport_size({"width": 400, "height": 640})
        pop.goto(f"chrome-extension://{ext_id}/popup.html")
        pop.wait_for_timeout(400)
        pop.click("#ornek")
        pop.wait_for_timeout(200)
        kontrol("açılır pencere: örnek maskeleniyor (bağlam)", pop.inner_text("#cikti"), BEKLENEN)
        pop.check("input[name=mod][value=bicim]")
        pop.wait_for_timeout(200)
        kontrol("açılır pencere: biçim modunda sipariş no da maskelenir",
                pop.inner_text("#cikti"),
                BEKLENEN.replace("Sipariş no 12345678901", "Sipariş no [TC_KIMLIK]"))
        if EKRAN:
            EKRAN.mkdir(parents=True, exist_ok=True)
            pop.check("input[name=mod][value=baglam]")
            pop.wait_for_timeout(200)
            pop.screenshot(path=str(EKRAN / "acilir_pencere.png"), full_page=True)
        kontrol("açılır pencere: toplam sayaç artmış", int(pop.inner_text("#toplam")) >= 5, True)

        # Koruma kapatılınca yapıştırma aynen geçmeli
        pop.bring_to_front()
        if pop.is_checked("#etkin"):
            pop.click(".kaydirici")  # asıl onay kutusu görünmez; görünen anahtara tıklanır
        pop.wait_for_timeout(300)
        sayfa.bring_to_front()
        sayfa.wait_for_timeout(300)
        panoya(KISISEL)
        yapistir("#ta")
        kontrol("koruma kapalı: metin aynen yapıştı", sayfa.input_value("#ta"), KISISEL)
        ctx.close()
    sunucu.shutdown()
    print(f"\n{sum(sonuclar)}/{len(sonuclar)} kontrol geçti")
    sys.exit(0 if all(sonuclar) else 1)


if __name__ == "__main__":
    main()
