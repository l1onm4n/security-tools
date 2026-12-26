# Security-Header-Checker

Prüft, wie gut eine Website ihre Besucher schützt: HTTPS, Zertifikat, Security-Header und Cookie-Flags.
Nur Python ab 3.9, keine zusätzlichen Pakete.

```bash
python3 checker.py example.com
```

```text
  ✓ HTTPS                      TLSv1.3
  ✓ Zertifikat                 noch 58 Tage gültig
  ✗ HSTS                       Browser sollen mindestens ein halbes Jahr nur HTTPS nutzen
  ✗ Content-Security-Policy    soll fremde und eingeschleuste Skripte blockieren (XSS)
  …
3 von 8 Prüfungen bestanden
```

Exit-Code: `0` alles bestanden, `1` etwas fehlt, `2` nicht prüfbar.

## Grenzen

- Das Tool macht nur normale Seitenaufrufe. Es sucht keine Sicherheitslücken.
- Ein ✗ ist ein Hinweis, keine Lücke. Manche Cookies müssen zum Beispiel für JavaScript lesbar sein.
- Geprüft wird nur die eine Seite, nach allen Weiterleitungen. Die CSP wird nur grob bewertet.

Unter Windows heißt der Befehl meist `python` oder `py` statt `python3`.

Schritt für Schritt, auch bei Problemen: [Anleitung](ANLEITUNG.md)

## Tests

```bash
python3 -m unittest
```
