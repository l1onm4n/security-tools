# Datenschutz-Scanner

Zeigt, welche Drittanbieter und Cookies eine Website lädt, **bevor** man im Cookie-Banner etwas anklickt.
Die Seite wird dafür in einem echten, leeren Chromium geöffnet.

```bash
npm install
npx playwright install chromium
node scanner.mjs example.com
```

```text
Drittanbieter: 2
     3x  googletagmanager.com           Google Tag Manager (Tracking)
     1x  googleapis.com                 Google (z. B. Schriften)

Cookies: 1
  _ga                            example.com                400 Tage
```

(Beispielausgabe, keine echte Messung)

## Grenzen

- Ein Drittanbieter ist nicht automatisch ein Tracker, und das Ergebnis ist keine rechtliche Bewertung.
- Tracker unter einer eigenen Subdomain (CNAME-Cloaking) werden nicht erkannt.
- Gemessen wird die Startansicht etwa 5 Sekunden lang. Manche Seiten verhalten sich bei automatisierten Browsern anders.

Schritt für Schritt, auch bei Problemen: [Anleitung](ANLEITUNG.md)

## Tests

```bash
npm test
```
