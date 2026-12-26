# Anleitung: ARP-Wächter

Vorher einmal [einrichten](../README.md#einrichten). Admin-Rechte brauchst du nicht.

1. Verbinde dich mit dem WLAN und öffne kurz irgendeine Website, damit dein Rechner den Router kennt.
2. Starte das Tool:

   ```bash
   python3 waechter.py
   ```

3. Du siehst alle bekannten Geräte. Bei einem sollte `<- Router` stehen.
4. Lass das Fenster offen. Solange nichts erscheint, ist nichts aufgefallen. Beenden mit **Strg+C**.

## Bei einem ALARM

1. Trenn das WLAN und nutze mobile Daten.
2. Melde dich in diesem Netz nirgends mehr an.
3. **Zu Hause:** Wurde gerade der Router getauscht oder neu gestartet, oder gibt es einen Repeater? Dann ist es wahrscheinlich harmlos.
4. **Im Café, Hotel oder in der Schule:** Sag dem Betreiber Bescheid und nutze das Netz nicht weiter.

`Hinweis: Gerät` ist weniger ernst. Meist hat nur ein anderes Gerät dieselbe IP bekommen.

## Wenn etwas nicht klappt

| Problem | Lösung |
|---|---|
| Kein Gerät hat `<- Router` | Website öffnen und das Tool neu starten. Bei aktivem VPN kann der Router fehlen. |
| `ARP-Tabelle nicht lesbar` | Das Tool läuft nur unter Linux und Windows, nicht auf dem Mac. |
