"""Komut satırı: python -m pii_maske "metin"  [--tc-mod saglama|baglam|bicim]"""
import sys

from . import bul, maskele


def main():
    argv = sys.argv[1:]
    mod = "baglam"
    if "--tc-mod" in argv:
        i = argv.index("--tc-mod")
        mod = argv[i + 1]
        del argv[i:i + 2]
    if "--saglama-yok" in argv:      # eski bayrak: biçim-only
        argv.remove("--saglama-yok")
        mod = "bicim"
    metin = " ".join(argv) if argv else sys.stdin.read()
    print(maskele(metin, mod))
    for e in bul(metin, mod):
        print(f"  {e.etiket:10} [{e.baslangic}:{e.bitis}] {e.metin}")


if __name__ == "__main__":
    main()
