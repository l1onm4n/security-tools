# Anleitung: Passwort-Checker

Vorher einmal [einrichten](../README.md#einrichten). Du brauchst Internet für die Leak-Prüfung.

1. Starte das Tool:

   ```bash
   python3 checker.py
   ```

2. Tippe das Passwort ein und drück Enter. Es erscheint **nichts** auf dem Bildschirm, auch keine Sternchen. Das ist Absicht.
3. Lies das Ergebnis:

| Meldung | Was du tun solltest |
|---|---|
| `Zu kurz` | Nimm mindestens 15 Zeichen, zum Beispiel vier oder fünf zufällige Wörter. |
| `Zu eintönig` | Es wiederholen sich fast nur dieselben Zeichen. Nimm etwas anderes. |
| `GELEAKT` | Ändere das Passwort überall, wo du es benutzt. |
| `nicht gefunden` | Es steht in keinem bekannten Leck. Leicht zu erraten kann es trotzdem sein. |
| `Leak-Prüfung nicht möglich` | Internet prüfen und noch einmal versuchen. |

## Häufige Fragen

**Wird mein Passwort verschickt?** Nein, nur die ersten 5 Zeichen seines Hashes. Mehr dazu in der [README](README.md).

**Mehrere Passwörter prüfen?** Starte das Tool für jedes neu.
