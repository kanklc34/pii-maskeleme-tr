"""
Canlı demo (yalnızca standart kütüphane): tarayıcıda metin yapıştır, maskeli hali ve bulunanlar yanında görünsün.

    python -m pii_maske.demo            # http://127.0.0.1:8765 adresini açar
    python -m pii_maske.demo --port 9000 --no-browser

Sunucu yalnızca kendi bilgisayarınızdan (127.0.0.1) erişilebilir; yazdığınız metin dışarı gönderilmez.
"""
import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

from . import __version__, bul, maskele
from .maskele import TC_MODLARI

MAKS_UZUNLUK = 20000


def hesapla(metin):
    """Üç TC modu için sonuçları üretir. Metin parçalara bölünür; tarayıcı bunları güvenle (textContent ile) çizer."""
    modlar = {}
    for mod in TC_MODLARI:
        bulunan = bul(metin, mod)
        parcalar, onceki = [], 0
        for e in bulunan:
            if e.baslangic > onceki:
                parcalar.append({"t": metin[onceki:e.baslangic], "etiket": None})
            parcalar.append({"t": e.metin, "etiket": e.etiket})
            onceki = e.bitis
        if onceki < len(metin):
            parcalar.append({"t": metin[onceki:], "etiket": None})
        modlar[mod] = {
            "maskeli": maskele(metin, mod),
            "parcalar": parcalar,
            "eslesmeler": [{"etiket": e.etiket, "baslangic": e.baslangic, "bitis": e.bitis, "metin": e.metin}
                           for e in bulunan],
        }
    return {"modlar": modlar}


SAYFA = """<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Türkçe PII Maskeleme</title>
<style>
:root{--bg:#f7f7f5;--panel:#ffffff;--yazi:#1f2328;--soluk:#667085;--cizgi:#d9dde3;--vurgu:#2f5fd0;
--TELEFON:#cfe0ff;--TC_KIMLIK:#ffe2a8;--E_POSTA:#c9efd2;--mask:#e8eaed}
@media (prefers-color-scheme:dark){:root{--bg:#16181c;--panel:#1f2328;--yazi:#e6e8eb;--soluk:#9aa3ae;--cizgi:#343a42;--vurgu:#8fb0ff;
--TELEFON:#2a3f6b;--TC_KIMLIK:#6b4d12;--E_POSTA:#1f5a33;--mask:#2c3138}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--yazi);font:15px/1.5 system-ui,"Segoe UI",Roboto,sans-serif}
main{max-width:1000px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:22px;margin:0 0 4px}
.alt{color:var(--soluk);margin:0 0 20px}
section{background:var(--panel);border:1px solid var(--cizgi);border-radius:10px;padding:16px;margin-bottom:16px}
h2{font-size:14px;text-transform:uppercase;letter-spacing:.04em;color:var(--soluk);margin:0 0 10px}
textarea{width:100%;min-height:110px;resize:vertical;padding:10px;border:1px solid var(--cizgi);border-radius:8px;background:var(--bg);color:var(--yazi);font:inherit}
.satir{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;align-items:center}
button{border:1px solid var(--cizgi);background:var(--bg);color:var(--yazi);padding:6px 10px;border-radius:8px;cursor:pointer;font:inherit}
button:hover{border-color:var(--vurgu)}
label.mod{display:flex;gap:6px;align-items:flex-start;padding:8px 10px;border:1px solid var(--cizgi);border-radius:8px;cursor:pointer;flex:1;min-width:220px}
label.mod small{color:var(--soluk);display:block}
.cikti{white-space:pre-wrap;word-break:break-word;padding:10px;border-radius:8px;background:var(--bg);min-height:48px}
mark{padding:1px 3px;border-radius:4px;color:inherit}
mark.TELEFON{background:var(--TELEFON)} mark.TC_KIMLIK{background:var(--TC_KIMLIK)} mark.E_POSTA{background:var(--E_POSTA)}
.etiket{display:inline-block;padding:0 6px;border-radius:4px;background:var(--mask);font-family:ui-monospace,Consolas,monospace;font-size:13px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--cizgi);vertical-align:top}
th{color:var(--soluk);font-weight:600}
td.m{font-family:ui-monospace,Consolas,monospace}
.bos{color:var(--soluk)}
footer{color:var(--soluk);font-size:13px}
</style>
</head>
<body>
<main>
<h1>Türkçe PII Maskeleme</h1>
<p class="alt">Telefon, TC kimlik no ve e-posta; düzenli ifadelerle (regex). Sürüm __SURUM__. Yazdığınız metin bu bilgisayardan çıkmaz.</p>

<section>
<h2>Metin</h2>
<textarea id="girdi" placeholder="Maskelenecek metni buraya yazın veya yapıştırın" autofocus></textarea>
<div class="satir" id="ornekler"></div>
</section>

<section>
<h2>TC doğrulama modu</h2>
<div class="satir">
<label class="mod"><input type="radio" name="mod" value="saglama">
<span><b>Sağlama</b><small>Yalnızca sağlama toplamını geçen sayılar TC sayılır</small></span></label>
<label class="mod"><input type="radio" name="mod" value="baglam" checked>
<span><b>Bağlam</b><small>Sağlama toplamı VEYA yakında "TC / kimlik" ipucu</small></span></label>
<label class="mod"><input type="radio" name="mod" value="bicim">
<span><b>Biçim</b><small>11 haneli her sayı TC sayılır</small></span></label>
</div>
</section>

<section>
<h2>Maskeli metin</h2>
<div class="cikti" id="maskeli"></div>
</section>

<section>
<h2>Bulunanlar (orijinal metinde)</h2>
<div class="cikti" id="vurgu"></div>
<div style="height:10px"></div>
<table id="tablo"><thead><tr><th>Etiket</th><th>Konum</th><th>Bulunan</th></tr></thead><tbody></tbody></table>
<p class="bos" id="bosmesaj" hidden>Kişisel veri bulunmadı.</p>
</section>

<section>
<h2>Üç modu karşılaştır</h2>
<table id="karsilastir"><thead><tr><th>Mod</th><th>Bulunan</th><th>Maskeli metin</th></tr></thead><tbody></tbody></table>
</section>

<footer>Kapsam: yalnızca kalıplı veriler (cep telefonu, TC kimlik no, e-posta). Ad-soyad ve adres regex ile güvenilir bulunamaz.</footer>
</main>

<script>
const ORNEKLER = [
  ["Hepsi bir arada", "Ali 10000000146 numaralı, 0532 123 45 67 ve ali.veli@example.com adresinden ulaşılabilir."],
  ["Sipariş no (TC değil)", "Sipariş no 12345678901 oluşturuldu."],
  ["TC ipucu var", "TC kimlik no: 12345678901 girildi."],
  ["Bağlam penceresinin sınırı", "Sipariş no 12345678901 oluşturuldu. TC kimlik no: 12345678901 girildi."],
  ["VKN ve parantezli telefon", "Vergi no 5044224852 tanımlandı. Müşteriyi 0 (532) 123 45 67'ye bildirin."],
  ["E-posta içinde rakam", "05321234567@mail.com ve 0532 123 45 67'ye yazdı, ali@example.com'a da bildirdi."]
];
const MOD_AD = {saglama: "Sağlama", baglam: "Bağlam", bicim: "Biçim"};
let sonSonuc = null, zamanlayici = null;
const el = id => document.getElementById(id);
const modSec = () => document.querySelector('input[name="mod"]:checked').value;

function etiketKutusu(ad){ const s = document.createElement("span"); s.className = "etiket"; s.textContent = ad; return s; }

function goster(){
  if(!sonSonuc) return;
  const s = sonSonuc.modlar[modSec()];
  el("maskeli").textContent = s.maskeli;
  const kutu = el("vurgu"); kutu.textContent = "";
  for(const p of s.parcalar){
    if(p.etiket){ const m = document.createElement("mark"); m.className = p.etiket; m.title = p.etiket; m.textContent = p.t; kutu.appendChild(m); }
    else kutu.appendChild(document.createTextNode(p.t));
  }
  const tb = el("tablo").querySelector("tbody"); tb.textContent = "";
  for(const e of s.eslesmeler){
    const tr = document.createElement("tr");
    const a = document.createElement("td"); a.appendChild(etiketKutusu(e.etiket));
    const b = document.createElement("td"); b.className = "m"; b.textContent = e.baslangic + ":" + e.bitis;
    const c = document.createElement("td"); c.className = "m"; c.textContent = e.metin;
    tr.append(a, b, c); tb.appendChild(tr);
  }
  el("tablo").hidden = s.eslesmeler.length === 0;
  el("bosmesaj").hidden = s.eslesmeler.length !== 0 || el("girdi").value === "";
  const kb = el("karsilastir").querySelector("tbody"); kb.textContent = "";
  for(const mod of ["saglama","baglam","bicim"]){
    const m = sonSonuc.modlar[mod];
    const tr = document.createElement("tr");
    const a = document.createElement("td"); a.textContent = MOD_AD[mod];
    const b = document.createElement("td"); b.textContent = m.eslesmeler.length;
    const c = document.createElement("td"); c.textContent = m.maskeli;
    tr.append(a, b, c); kb.appendChild(tr);
  }
}

async function calistir(){
  const metin = el("girdi").value;
  try{
    const r = await fetch("/api/maskele", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({metin})});
    sonSonuc = await r.json();
    goster();
  }catch(h){ el("maskeli").textContent = "Sunucuya ulaşılamadı: " + h; }
}

el("girdi").addEventListener("input", () => { clearTimeout(zamanlayici); zamanlayici = setTimeout(calistir, 150); });
document.querySelectorAll('input[name="mod"]').forEach(r => r.addEventListener("change", goster));
for(const [ad, metin] of ORNEKLER){
  const b = document.createElement("button"); b.textContent = ad;
  b.addEventListener("click", () => { el("girdi").value = metin; calistir(); });
  el("ornekler").appendChild(b);
}
calistir();
</script>
</body>
</html>
""".replace("__SURUM__", __version__)


class Isleyici(BaseHTTPRequestHandler):
    def _gonder(self, kod, icerik, tur):
        veri = icerik.encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", f"{tur}; charset=utf-8")
        self.send_header("Content-Length", str(len(veri)))
        self.end_headers()
        self.wfile.write(veri)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._gonder(200, SAYFA, "text/html")
        else:
            self._gonder(404, "Bulunamadı", "text/plain")

    def do_POST(self):
        if self.path != "/api/maskele":
            return self._gonder(404, "Bulunamadı", "text/plain")
        try:
            uzunluk = int(self.headers.get("Content-Length", 0))
            metin = json.loads(self.rfile.read(uzunluk).decode("utf-8"))["metin"]
            if not isinstance(metin, str) or len(metin) > MAKS_UZUNLUK:
                raise ValueError
        except (ValueError, KeyError, json.JSONDecodeError):
            return self._gonder(400, json.dumps({"hata": f"metin gerekli (en çok {MAKS_UZUNLUK} karakter)"}), "application/json")
        self._gonder(200, json.dumps(hesapla(metin), ensure_ascii=False), "application/json")

    def log_message(self, *args):   # konsolu sessiz tut
        pass


def sunucu_olustur(port=8765):
    return HTTPServer(("127.0.0.1", port), Isleyici)


def main():
    ap = argparse.ArgumentParser(description="Canlı demo")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    srv = sunucu_olustur(a.port)
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    print(f"Demo çalışıyor: {url}   (durdurmak için Ctrl+C)")
    if not a.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatıldı.")


if __name__ == "__main__":
    main()
