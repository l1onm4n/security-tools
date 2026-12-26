#!/usr/bin/env python3
"""Prüft Security-Header, Cookies und Zertifikat einer Website."""

import http.client
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

HALF_YEAR = 180 * 86400


def normalize(url):
    if "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("bitte eine http- oder https-Adresse angeben")
    return url


def fetch(url):
    """Ruft die Seite ab und gibt (Adresse nach Weiterleitungen, Header) zurück."""
    request = urllib.request.Request(url, headers={"User-Agent": "security-header-checker"})
    try:
        response = urllib.request.urlopen(request, timeout=10)
    except urllib.error.HTTPError as error:
        response = error  # auch Fehlerseiten haben Header
    with response:
        return response.url, response.headers


def parse_csp(policy):
    directives = {}
    for part in policy.split(";"):
        words = part.split()
        if words:
            directives.setdefault(words[0].lower(), [word.lower() for word in words[1:]])
    return directives


def blocks_inline_scripts(csp):
    sources = csp.get("script-src", csp.get("default-src"))
    if sources is None:
        return False
    # Mit Nonce, Hash oder strict-dynamic ignorieren Browser 'unsafe-inline'
    strict = any(source.startswith(("'nonce-", "'sha", "'strict-dynamic'")) for source in sources)
    return strict or "'unsafe-inline'" not in sources


def check_headers(headers):
    """Gibt eine Liste aus (bestanden, Name, Erklärung) zurück."""
    csps = [parse_csp(policy) for value in headers.get_all("Content-Security-Policy", []) for policy in value.split(",")]
    hsts = re.search(r'max-age\s*=\s*"?(\d+)', headers.get("Strict-Transport-Security", ""), re.I)
    framing = headers.get("X-Frame-Options", "").strip().lower() in ("deny", "sameorigin")
    referrer = headers.get("Referrer-Policy", "").lower()

    results = [
        (bool(hsts) and int(hsts[1]) >= HALF_YEAR, "HSTS",
         "Browser sollen mindestens ein halbes Jahr nur HTTPS nutzen"),
        (any(map(blocks_inline_scripts, csps)), "Content-Security-Policy",
         "soll fremde und eingeschleuste Skripte blockieren (XSS)"),
        (headers.get("X-Content-Type-Options", "").strip().lower() == "nosniff", "nosniff",
         "Browser sollen Dateitypen nicht raten"),
        (framing or any("frame-ancestors" in csp for csp in csps), "Clickjacking-Schutz",
         "fremde Seiten sollen diese nicht unsichtbar einbetten"),
        # Fehlt der Header, nutzen Browser schon eine sparsame Voreinstellung
        (not re.search(r"unsafe-url|no-referrer-when-downgrade", referrer), "Referrer-Policy",
         "soll nicht die volle Adresse an andere Seiten verraten"),
    ]
    for cookie in headers.get_all("Set-Cookie", []):
        first, *attributes = cookie.split(";")
        flags = {attribute.split("=")[0].strip().lower() for attribute in attributes}
        missing = [flag for flag in ("Secure", "HttpOnly", "SameSite") if flag.lower() not in flags]
        name = json.dumps(first.split("=")[0].strip())[1:-1]  # maskiert Steuerzeichen
        results.append((not missing, f"Cookie {name}", "fehlt: " + ", ".join(missing) if missing else "alle Schutz-Flags gesetzt"))
    return results


def days_left(cert, now):
    return int((ssl.cert_time_to_seconds(cert["notAfter"]) - now) // 86400)


def check_connection(url):
    parts = urlsplit(url)
    if parts.scheme != "https":
        return [(False, "HTTPS", "die Seite wird unverschlüsselt ausgeliefert")]
    address = (parts.hostname, parts.port or 443)
    with socket.create_connection(address, timeout=10) as raw:
        with ssl.create_default_context().wrap_socket(raw, server_hostname=parts.hostname) as tls:
            days, version = days_left(tls.getpeercert(), time.time()), tls.version()
    results = [(True, "HTTPS", version), (days >= 14, "Zertifikat", f"noch {days} Tage gültig")]
    if parts.port in (None, 443):
        try:
            secure = fetch(f"http://{parts.netloc.rsplit('@')[-1].removesuffix(':443')}/")[0].startswith("https://")
            hint = "http:// soll auf https:// weiterleiten"
        except (OSError, http.client.HTTPException):
            secure, hint = True, "unverschlüsselt nicht erreichbar"
        results.append((secure, "Weiterleitung", hint))
    return results


def main(arguments):
    if len(arguments) != 1:
        print("Benutzung: python3 checker.py example.com")
        return 2
    try:
        url, headers = fetch(normalize(arguments[0]))
        results = check_connection(url) + check_headers(headers)
    except (OSError, http.client.HTTPException, ValueError) as error:
        print(f"Nicht prüfbar: {error}")
        return 2
    print(f"Geprüft: {json.dumps(url)[1:-1]}\n")
    for passed, name, hint in results:
        print(f"  {'✓' if passed else '✗'} {name:<26} {hint}")
    good = sum(passed for passed, _, _ in results)
    print(f"\n{good} von {len(results)} Prüfungen bestanden")
    return int(good < len(results))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows nutzt beim Umleiten sonst cp1252
    sys.exit(main(sys.argv[1:]))
