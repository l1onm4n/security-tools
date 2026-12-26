#!/usr/bin/env python3
"""Prüft ein Passwort, ohne es anzuzeigen, zu speichern oder zu verschicken."""

import getpass
import hashlib
import http.client
import re
import sys
import urllib.request

API = "https://api.pwnedpasswords.com/range/"


def fetch_range(prefix):
    request = urllib.request.Request(
        API + prefix,
        # Add-Padding: alle Antworten sehen etwa gleich groß aus
        headers={"User-Agent": "passwort-checker", "Add-Padding": "true"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        return response.read().decode("utf-8")


def pwned_count(password, fetch=fetch_range):
    """Wie oft taucht das Passwort in bekannten Datenlecks auf?"""
    # SHA-1 ist hier von der API vorgegeben. Zum Speichern von Passwörtern ist es ungeeignet.
    digest = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix, suffix = digest[:5], digest[5:]
    lines = fetch(prefix).splitlines()  # nur 5 Zeichen verlassen den Rechner
    if not lines or not all(re.fullmatch(r"[0-9A-F]{35}:\d+", line) for line in lines):
        raise ValueError("unerwartete Antwort vom Server")
    return next((int(line[36:]) for line in lines if line[:35] == suffix), 0)


def weaknesses(password):
    """Regeln nach NIST SP 800-63B: Länge zählt, Sonderzeichen-Zwang nicht."""
    problems = []
    if len(password) < 15:
        problems.append("Zu kurz: nimm mindestens 15 Zeichen, z. B. mehrere zufällige Wörter.")
    if password and len(set(password)) < 5:
        problems.append("Zu eintönig: es wiederholen sich fast nur dieselben Zeichen.")
    return problems


def main():
    try:
        password = getpass.getpass("Passwort (bleibt unsichtbar): ")
    except (EOFError, KeyboardInterrupt):
        print("\nAbgebrochen.")
        return 2
    if not password:
        print("Kein Passwort eingegeben.")
        return 2

    problems = weaknesses(password)
    for problem in problems:
        print(problem)

    try:
        count = pwned_count(password)
    except (OSError, http.client.HTTPException, ValueError) as error:
        print(f"Leak-Prüfung nicht möglich ({error}). Ob das Passwort geleakt ist, ist unbekannt.")
        return 2

    if count:
        print(f"GELEAKT: {count}-mal in Datenlecks gefunden. Nicht mehr verwenden!")
    else:
        print("In bekannten Datenlecks nicht gefunden.")
    return 1 if count or problems else 0


if __name__ == "__main__":
    sys.exit(main())
