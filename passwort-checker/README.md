# Passwort-Checker

Kleines Kommandozeilen-Tool: Ist mein Passwort lang genug, und ist es schon in einem Datenleck aufgetaucht?
Nur Python 3, keine zusätzlichen Pakete.

## Benutzen

```bash
python3 checker.py
```

```text
Passwort (bleibt unsichtbar):
Zu kurz: nimm mindestens 15 Zeichen, z. B. mehrere zufällige Wörter.
GELEAKT: …-mal in Datenlecks gefunden. Nicht mehr verwenden!
```

Exit-Code: `0` alles gut, `1` Passwort schwach oder geleakt, `2` nicht prüfbar (z. B. kein Internet).

## Wie das Passwort geschützt bleibt

Das Tool bildet den SHA-1-Hash des Passworts und schickt nur die **ersten 5 Zeichen** davon an
[Have I Been Pwned](https://haveibeenpwned.com/API/v3#PwnedPasswords). Zurück kommen alle Hashes,
die so anfangen, und verglichen wird auf deinem Rechner. Das Verfahren heißt *k-Anonymität*.

Das Passwort wird unsichtbar eingegeben und nie als Argument übergeben, damit es nicht in der Shell-History landet.

## Grenzen

- "Nicht gefunden" heißt nicht "sicher": `sommer-2026-berlin` kann leicht zu erraten sein, auch wenn es in keinem Leck steht.
- Die Regeln prüfen nur Länge und Eintönigkeit, keine Wörterbuch- oder Tastaturmuster.
- Am besten: ein Passwort-Manager, für jeden Dienst ein eigenes Passwort, dazu Zwei-Faktor-Anmeldung.

Schritt für Schritt, auch bei Problemen: [Anleitung](ANLEITUNG.md)

## Tests

```bash
python3 -m unittest
```

Die Tests brauchen kein Internet.
