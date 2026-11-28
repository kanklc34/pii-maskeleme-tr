"""
İndirilen corpus'u denetler: projenin 3 araştırma sorusuna cevap verebilecek mi?

Kullanım:  python scripts/corpus_denetle.py            (data/raw/btx24_*.jsonl dosyalarını okur)
Çıktı:     ekrana özet + data/raw/CORPUS_DENETIM.md
Bu çıktıyı bana yapıştırın; sonraki adımları ona göre belirleyeceğiz.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from pii_maske.corpus import denetle, rapor_yaz, yukle  # noqa: E402

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def lisans_oku():
    kart = RAW / "btx24_KART.md"
    if not kart.exists():
        return "(veri kartı yok, önce veri_indir.py çalıştırın)"
    m = re.search(r"^license:\s*(.+)$", kart.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else "(kartta lisans satırı bulunamadı, elle okuyun)"


def main():
    dosyalar = sorted(RAW.glob("btx24_*.jsonl"))
    if not dosyalar:
        sys.exit("data/raw/ içinde btx24_*.jsonl yok. Önce: python scripts/veri_indir.py")
    ornekler = []
    for d in dosyalar:
        ornekler += yukle(d)
    metin = rapor_yaz(denetle(ornekler), lisans_oku())
    (RAW / "CORPUS_DENETIM.md").write_text(metin, encoding="utf-8")
    print(metin)
    kart = RAW / "btx24_KART.md"
    if kart.exists():
        print("\n===== VERİ KARTI (ilk 70 satır) =====")
        print("\n".join(kart.read_text(encoding="utf-8").splitlines()[:70]))


if __name__ == "__main__":
    main()
