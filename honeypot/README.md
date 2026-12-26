# Honeypot

Tut so, als wäre er ein Telnet-Server und eine Login-Seite. Niemand kommt hinein, aber jeder Versuch wird protokolliert.
Nur Python 3, keine zusätzlichen Pakete.

```bash
python3 honeypot.py start
python3 honeypot.py bericht
```

```text
Benutzernamen
     3x  root
     1x  admin

Passwörter
     2x  123456
     2x  admin
```

## Sicherheit

- Standardmäßig ist er nur auf dem eigenen Rechner erreichbar. `--host 0.0.0.0` öffnet ihn fürs Netz.
  Mach das nur auf einer eigenen, abgeschotteten Maschine, nie auf deinem Alltagsrechner.
- Eingaben werden nie ausgeführt. Zeit, Datenmenge, Verbindungen und Log-Größe sind begrenzt.
- Das Log enthält IP-Adressen und eingegebene Passwörter. Unter Linux kann es nur dein Benutzer lesen,
  unter Windows gelten die Rechte des Ordners, in dem es liegt.
  Veröffentliche es nicht.

## Grenzen

Erfahrene Angreifer erkennen schnell, dass kein echtes System dahintersteckt. Einfache Bots meist nicht.

Unter Windows heißt der Befehl meist `python` oder `py` statt `python3`.

Schritt für Schritt, auch bei Problemen: [Anleitung](ANLEITUNG.md)

## Tests

```bash
python3 -m unittest
```
