"""
Ölçüm betiği.

  python scripts/olc.py --veri ozel                       # kendi test setimiz
  python scripts/olc.py --veri corpus --bolum validation  # BTX24 (data/raw/btx24_<bölüm>.jsonl)

Her çalıştırmada TC modları (saglama / baglam / bicim) ayrı ayrı ölçülür (S3 karşılaştırması).
Çıktı ekrana yazılır ve sonuclar/ klasörüne markdown olarak kaydedilir.

Yöntem kuralı: kalıpları ayarlarken yalnızca train/validation'a bakın; test bölümü en sonda, tek sefer.
"""
import argparse
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK / "src"))
from pii_maske.corpus import yukle  # noqa: E402
from pii_maske.degerlendirme import KAPSAM, degerlendir, metrikler, rapor_yaz  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", choices=["ozel", "corpus"], default="ozel")
    ap.add_argument("--bolum", choices=["train", "validation", "test"], default="validation")
    a = ap.parse_args()

    if a.veri == "ozel":
        yol, ad = KOK / "data" / "ozel_test_seti.jsonl", "ozel"
    else:
        yol, ad = KOK / "data" / "raw" / f"btx24_{a.bolum}.jsonl", f"btx24_{a.bolum}"
    if not yol.exists():
        sys.exit(f"{yol} yok. " + ("python scripts/ozel_set_uret.py" if a.veri == "ozel" else "python scripts/veri_indir.py"))
    if a.veri == "corpus" and a.bolum == "test":
        print("UYARI: test bölümü yalnızca final ölçümü içindir; kalıpları buna bakarak ayarlamayın.\n")

    ornekler = yukle(yol)
    modlar = ("saglama", "baglam", "bicim")
    sonuclar = {m: degerlendir(ornekler, m) for m in modlar}
    metin = [f"# Ölçüm: {ad}", ""] + [rapor_yaz(sonuclar[m], ad) + "\n" for m in modlar]
    metin += ["## S3 karşılaştırması: TC modları (tam eşleşme)", "",
              "| Mod | FP | FN | Kesinlik | Anma | F1 |", "|---|---|---|---|---|---|"]
    f = lambda x: "-" if x is None else f"{x:.3f}"  # noqa: E731
    for m in modlar:
        k = metrikler(sonuclar[m]["etiket"]["TC_KIMLIK"], "tam")
        metin.append(f"| {m} | {k['fp']} | {k['fn']} | {f(k['kesinlik'])} | {f(k['anma'])} | {f(k['f1'])} |")
    cikti = "\n".join(metin) + "\n"
    (KOK / "sonuclar").mkdir(exist_ok=True)
    (KOK / "sonuclar" / f"olcum_{ad}.md").write_text(cikti, encoding="utf-8")
    print(cikti)


if __name__ == "__main__":
    main()
