# Anleitung: Honeypot

Vorher einmal [einrichten](../README.md#einrichten).

## Auf dem eigenen Rechner ausprobieren

1. Starte den Honeypot und lass das Fenster offen:

   ```bash
   python3 honeypot.py start
   ```

2. Öffne im Browser `http://127.0.0.1:8080` und gib **ausgedachte** Zugangsdaten ein, nie echte: Sie werden gespeichert.
3. Öffne ein zweites Terminal im selben Ordner und sieh dir das Ergebnis an:

   ```bash
   python3 honeypot.py bericht
   ```

4. Beende den Honeypot im ersten Fenster mit **Strg+C**.

Alle Versuche stehen in `honeypot.jsonl`. Zum Zurücksetzen löschst du diese Datei.

## Im Netz betreiben

Nur auf einer eigenen, getrennten Maschine, zum Beispiel einer VM ohne wichtige Daten:

```bash
python3 honeypot.py start --host 0.0.0.0
```

- Starte ihn nicht als Admin oder Root.
- Betreibe ihn nur in Netzen, die dir gehören, nicht in der Schule oder bei der Arbeit.
- Das Log enthält IP-Adressen anderer Leute. Lösche es, wenn du es nicht mehr brauchst.

## Wenn etwas nicht klappt

| Problem | Lösung |
|---|---|
| `Start nicht möglich` | Der Port ist belegt. Nimm andere: `--telnet 2324 --http 8081` |
| Windows-Firewall fragt nach | Zum Ausprobieren auf dem eigenen Rechner kannst du ablehnen. |
| `Noch keine Verbindungen` | Der Bericht muss im selben Ordner gestartet werden wie der Honeypot. |
