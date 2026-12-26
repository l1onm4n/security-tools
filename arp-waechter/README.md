# ARP-Wächter

Beim ARP-Spoofing gibt sich ein Angreifer im WLAN als Router aus, um Daten mitzulesen.
Dieses Tool beobachtet die ARP-Tabelle und warnt davor.
Für Linux und Windows, nur Python 3, ohne Root- oder Admin-Rechte und ohne selbst Pakete zu senden.

```bash
python3 waechter.py
```

```text
  10.0.0.66        02:00:00:00:00:66  d0
  10.0.0.1         02:00:00:00:00:01  d0  <- Router
Wache läuft, Strg+C beendet.
08:34:34 ALARM: Router 10.0.0.1 (d0) hat jetzt eine andere MAC: 02:00:00:00:00:01 -> 02:00:00:00:00:66
08:34:34 ALARM: Router 10.0.0.1 (d0) hat dieselbe MAC wie 10.0.0.66: 02:00:00:00:00:66
```

## Grenzen

- Es warnt nur, es blockiert nichts.
- Lief der Angriff schon beim Start, fällt er nur auf, wenn auch die IP des Angreifers in der Tabelle steht.
- Fehlalarme sind möglich, etwa nach einem Routertausch oder in Netzen mit mehreren Access Points.
- Nur IPv4.
- Unter Windows kommt die Tabelle über PowerShell, deshalb reagiert das Tool dort etwas langsamer.

Unter Windows heißt der Befehl meist `python` oder `py` statt `python3`.

Schritt für Schritt, auch bei Problemen: [Anleitung](ANLEITUNG.md)

## Tests

```bash
python3 -m unittest
```
