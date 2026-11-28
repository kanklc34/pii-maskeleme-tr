"""pii_maske: Türkçe metinlerde kalıplı kişisel veri tespiti ve maskeleme."""
from .maskele import Eslesme, bul, maskele

__all__ = ["Eslesme", "bul", "maskele"]
__version__ = "0.5.0"
