# Anleitung: Datenschutz-Scanner

Vorher einmal [einrichten](../README.md#einrichten). Dieses Tool braucht **Node.js** statt Python.

1. Nur beim ersten Mal, beide Befehle nacheinander. Der zweite lädt einen eigenen Browser herunter und kann etwas dauern:

   ```bash
   npm install
   ```

   ```bash
   npx playwright install chromium
   ```

2. Starte das Tool mit der Adresse:

   ```bash
   node scanner.mjs example.com
   ```

3. Warte ein paar Sekunden. Es öffnet sich kein Fenster, das Ergebnis erscheint im Terminal.

## Ergebnis lesen

- **Drittanbieter:** fremde Firmen, bei denen dein Browser beim Öffnen der Seite angefragt hat. Sie sehen dabei deine IP-Adresse.
  Die Zahl davor ist die Anzahl der Anfragen.
- **Cookies:** Name, zugehörige Seite und Laufzeit. `bis Browser zu` ist meist harmlos, Hunderte Tage deuten auf Wiedererkennung hin.
- Alles passierte, **ohne** dass jemand im Cookie-Banner zugestimmt hat.

## Wenn etwas nicht klappt

| Meldung | Lösung |
|---|---|
| `Executable doesn't exist` | Schritt 1 fehlt: `npx playwright install chromium` |
| Windows: `npm.ps1 kann nicht geladen werden` | Schreib `npm.cmd` statt `npm` und `npx.cmd` statt `npx`. |
| Linux: Browser startet nicht | `npx playwright install --with-deps chromium` (fragt nach dem Admin-Passwort) |
| `Timeout` | Seite ist langsam oder blockiert automatische Browser. |
