"""
BTX24 corpus'unu bilgisayarınıza indirir.

Kurulum:   pip install datasets huggingface_hub
Çalıştır:  python scripts/veri_indir.py

Ne yapar:
  1) BTX24/turkish-privacy-pii-ner veri kümesini indirir,
     data/raw/btx24_<bölüm>.jsonl olarak kaydeder.
  2) Veri kartını data/raw/btx24_KART.md olarak kaydeder ve lisans bilgisini yazdırır.
     Lisans, kaynak ve verinin sentetik olup olmadığı belgelenmelidir.
"""
import json
import sys
from pathlib import Path

REPO = "BTX24/turkish-privacy-pii-ner"
HEDEF = Path(__file__).resolve().parent.parent / "data" / "raw"

try:
    from datasets import load_dataset
    from huggingface_hub import DatasetCard
except ImportError:
    sys.exit("Önce şunu çalıştırın:  pip install datasets huggingface_hub")


def main():
    HEDEF.mkdir(parents=True, exist_ok=True)

    kart = DatasetCard.load(REPO)
    (HEDEF / "btx24_KART.md").write_text(kart.content, encoding="utf-8")
    lisans = kart.data.to_dict().get("license", "BELİRTİLMEMİŞ (veri kartını elle okuyun)")
    print(f"Lisans: {lisans}")

    veri = load_dataset(REPO)
    for bolum, tablo in veri.items():
        yol = HEDEF / f"btx24_{bolum}.jsonl"
        with open(yol, "w", encoding="utf-8") as f:
            for satir in tablo:
                f.write(json.dumps(satir, ensure_ascii=False) + "\n")
        print(f"{bolum}: {len(tablo)} örnek -> {yol}")
        print("  sütunlar:", tablo.column_names)
        print("  ilk örnek:", tablo[0])


if __name__ == "__main__":
    main()
