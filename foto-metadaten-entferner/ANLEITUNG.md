# Anleitung: Foto-Metadaten-Entferner

Vorher einmal [einrichten](../README.md#einrichten). Internet brauchst du nicht.

1. Kopiere das Foto in den Ordner des Tools, oder merk dir den Pfad.
2. Starte das Tool mit dem Namen des Fotos. Bei Leerzeichen im Namen gehören Anführungszeichen dazu:

   ```bash
   python3 entferner.py "mein urlaub.jpg"
   ```

3. Daneben liegt jetzt `mein urlaub_sauber.jpg`. **Verschicke diese Datei**, nicht das Original.

Mehrere Fotos auf einmal:

```bash
python3 entferner.py strand.jpg hafen.jpg karte.png
```

## Selbst nachprüfen

- **Windows:** Rechtsklick auf das Foto, *Eigenschaften*, *Details*.
- **Linux:** `exiftool foto_sauber.jpg`, falls installiert.

## Wenn etwas nicht klappt

| Meldung | Lösung |
|---|---|
| `gibt es schon` | Die saubere Kopie existiert bereits. Lösche sie oder benenne sie um. |
| `nur JPEG und PNG` | Wandle das Foto vorher um. iPhones speichern oft HEIC. |
| `beschädigt oder abgeschnitten` | Die Datei ist kaputt. Kopiere sie noch einmal vom Handy. |
| `No such file` | Name oder Pfad stimmt nicht. |
