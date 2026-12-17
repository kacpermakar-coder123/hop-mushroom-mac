"""Efekty dzwiekowe (QSoundEffect). Glosnosc i wlaczenie z ustawien."""
from PySide6.QtCore import QUrl
try:
    from PySide6.QtMultimedia import QSoundEffect
except Exception:          # brak QtMultimedia -> gra dziala bez dzwieku
    QSoundEffect = None
from .core import asset

NAMES = ["jump", "bounce", "coin", "death", "win", "click", "checkpoint", "secret", "land"]

class Sfx:
    def __init__(self, enabled=True, volume=70):
        self.enabled, self.volume = enabled, volume
        self.fx = {}
        for n in NAMES if QSoundEffect else []:
            try:
                e = QSoundEffect()
                e.setSource(QUrl.fromLocalFile(str(asset("sounds", f"{n}.wav"))))
                e.setVolume(volume / 100.0)
                self.fx[n] = e
            except Exception:
                pass
    def configure(self, enabled, volume):
        self.enabled, self.volume = enabled, volume
        for e in self.fx.values():
            e.setVolume(volume / 100.0)
    def play(self, name):
        if self.enabled and self.volume > 0 and name in self.fx:
            self.fx[name].play()
