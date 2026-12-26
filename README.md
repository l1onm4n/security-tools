# Security-Tools

Sechs kleine Werkzeuge rund um Sicherheit und Datenschutz, für Linux und Windows.

| Tool | Wofür | Anleitung |
|---|---|---|
| [passwort-checker](passwort-checker) | Ist mein Passwort lang genug, und wurde es geleakt? | [Schritt für Schritt](passwort-checker/ANLEITUNG.md) |
| [foto-metadaten-entferner](foto-metadaten-entferner) | GPS, Kamera und Datum aus Fotos löschen | [Schritt für Schritt](foto-metadaten-entferner/ANLEITUNG.md) |
| [security-header-checker](security-header-checker) | Wie gut schützt eine Website ihre Besucher? | [Schritt für Schritt](security-header-checker/ANLEITUNG.md) |
| [datenschutz-scanner](datenschutz-scanner) | Welche Drittanbieter und Cookies lädt eine Website? | [Schritt für Schritt](datenschutz-scanner/ANLEITUNG.md) |
| [arp-waechter](arp-waechter) | Gibt sich jemand im WLAN als Router aus? | [Schritt für Schritt](arp-waechter/ANLEITUNG.md) |
| [honeypot](honeypot) | Falscher Login, der Angriffsversuche protokolliert | [Schritt für Schritt](honeypot/ANLEITUNG.md) |

## Einrichten

Einmal für alle Tools:

1. **Python installieren.** Unter Linux ist es meist schon da. Für Windows gibt es es auf [python.org](https://www.python.org/downloads/).
   Der Datenschutz-Scanner braucht stattdessen [Node.js](https://nodejs.org/) ab Version 20.
2. **Tools herunterladen:** oben auf *Code* und *Download ZIP* klicken und entpacken, oder mit Git:

   ```bash
   git clone https://github.com/l1onm4n/security-tools.git
   ```

3. **Terminal im Ordner öffnen.** Unter Windows: Rechtsklick in den Ordner, *Im Terminal öffnen*.
4. **In den Ordner des Tools wechseln**, zum Beispiel:

   ```bash
   cd passwort-checker
   ```

Danach geht es in der Anleitung des Tools weiter.

**Windows:** Schreib überall `python` oder `py` statt `python3`.

## Fair bleiben

Nutze die Tools für dich selbst, deine eigenen Geräte und Netze. Den Honeypot nur dort, wo du das darfst.
