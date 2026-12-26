# Anleitung: Security-Header-Checker

Vorher einmal [einrichten](../README.md#einrichten).

1. Starte das Tool mit der Adresse der Website:

   ```bash
   python3 checker.py example.com
   ```

2. `✓` heißt bestanden, `✗` heißt: hier geht es besser.

## Was die Zeilen bedeuten

| Zeile | Bedeutung | Wenn es deine Website ist |
|---|---|---|
| HTTPS | Verbindung ist verschlüsselt | Zertifikat einrichten, z. B. kostenlos mit Let's Encrypt |
| Zertifikat | läuft nicht bald ab | rechtzeitig erneuern, am besten automatisch |
| Weiterleitung | `http://` führt zu `https://` | im Webserver einstellen |
| HSTS | Browser nutzen nur noch HTTPS | `Strict-Transport-Security: max-age=31536000` |
| Content-Security-Policy | blockiert fremde Skripte | klein anfangen: `default-src 'self'; frame-ancestors 'none'` |
| nosniff | Browser raten keine Dateitypen | `X-Content-Type-Options: nosniff` |
| Clickjacking-Schutz | Seite kann nicht heimlich eingebettet werden | `frame-ancestors 'none'` in der CSP |
| Referrer-Policy | verrät nicht die volle Adresse | `strict-origin-when-cross-origin` |
| Cookie … | Schutz-Flags `Secure`, `HttpOnly`, `SameSite` | beim Setzen des Cookies ergänzen |

**Vorsicht:** Eine zu strenge CSP kann deine Website kaputt machen, und HSTS lässt sich nicht schnell zurücknehmen.
Teste beides zuerst.

## Wenn etwas nicht klappt

`Nicht prüfbar` heißt: Adresse falsch, Seite nicht erreichbar oder Zertifikat ungültig. Der Grund steht dahinter.

Ergebnis in eine Datei speichern:

```bash
python3 checker.py example.com > ergebnis.txt
```
