# Foto-Metadaten-Entferner

Fotos verraten oft, wo, wann und womit sie aufgenommen wurden. Dieses Tool entfernt das aus JPEG und PNG.
Nur Python 3, keine zusätzlichen Pakete, alles läuft auf deinem Rechner.

```bash
python3 entferner.py urlaub.jpg
```

```text
urlaub.jpg -> urlaub_sauber.jpg
  entfernt: EXIF, GPS-Position, APP13, XMP, Kommentar
```

- Das Original bleibt unverändert, vorhandene Dateien werden nie überschrieben.
- Das Bild wird nicht neu komprimiert, die Pixel bleiben identisch.
- Erhalten bleiben nur Farbprofil und Drehung, damit das Foto richtig aussieht.
- Auch Daten, die hinter dem Bild versteckt sind, werden entfernt (z. B. Videos in Motion Photos).

## Grenzen

Was im Bild zu sehen ist (Straßenschild, Gesicht, Spiegelung), bleibt. Der Dateiname auch.
HEIC und WebP werden nicht unterstützt.

Unter Windows heißt der Befehl meist `python` oder `py` statt `python3`.

Schritt für Schritt, auch bei Problemen: [Anleitung](ANLEITUNG.md)

## Tests

```bash
python3 -m unittest
```
