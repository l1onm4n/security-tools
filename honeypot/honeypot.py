#!/usr/bin/env python3
"""Kleiner Honeypot: tut so, als wäre er Telnet und eine Login-Seite, und protokolliert jeden Versuch."""

import argparse
import asyncio
import json
import os
import pathlib
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from urllib.parse import parse_qs

TIMEOUT = 30
MAX_CONNECTIONS = 100
MAX_LINE = 1024
MAX_BODY = 4096
MAX_LOG = 50 * 1024 * 1024
PAGE = b"""<!doctype html><title>Login</title><form method=post>
<input name=username placeholder=Username><input name=password type=password placeholder=Password>
<button>Login</button></form>"""


def write_log(path, entry):
    # shortcut: volles Log verwirft neue Einträge, Rotation einbauen, wenn der Honeypot dauerhaft läuft
    if path.exists() and path.stat().st_size >= MAX_LOG:
        return
    descriptor = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(descriptor, (json.dumps(entry) + "\n").encode())
    finally:
        os.close(descriptor)


async def read_line(reader):
    line = re.sub(rb"\xff[\xfb-\xfe].", b"", await reader.readline(), flags=re.S)  # Telnet-Steuerbefehle
    return line.decode("utf-8", "replace").strip("\r\n\0")


async def telnet(reader, writer, entry):
    writer.write(b"\r\nUbuntu 22.04 LTS\r\nlogin: ")
    entry["benutzer"] = await read_line(reader)
    writer.write(b"Password: ")
    entry["passwort"] = await read_line(reader)
    writer.write(b"\r\nLogin incorrect\r\n")


async def http(reader, writer, entry):
    entry["pfad"] = " ".join((await read_line(reader)).split(" ")[:2])
    length = 0
    for _ in range(50):
        name, _, value = (await read_line(reader)).partition(":")
        if not name:
            break
        if name.lower() == "user-agent":
            entry["programm"] = value.strip()
        if name.lower() == "content-length" and re.fullmatch(r"[0-9]{1,15}", value.strip()):
            length = min(int(value), MAX_BODY)
    form = parse_qs((await reader.readexactly(length)).decode("utf-8", "replace"))
    for field, key in (("username", "benutzer"), ("password", "passwort")):
        if field in form:
            entry[key] = form[field][0]
    writer.write(b"HTTP/1.1 401 Unauthorized\r\nContent-Type: text/html\r\nConnection: close\r\n"
                 b"Content-Length: %d\r\n\r\n" % len(PAGE) + PAGE)


SERVICES = {"telnet": telnet, "http": http}


async def listen(service, host, port, log):
    active = 0

    async def handle(reader, writer):
        nonlocal active
        peer = writer.get_extra_info("peername")
        if active >= MAX_CONNECTIONS or not peer:
            writer.close()
            return
        active += 1
        entry = {"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"), "dienst": service, "ip": peer[0]}

        async def session():
            await SERVICES[service](reader, writer, entry)
            await writer.drain()

        try:
            await asyncio.wait_for(session(), TIMEOUT)
        except (asyncio.TimeoutError, asyncio.IncompleteReadError, OSError, ValueError):
            pass  # Abbruch, Zeitüberschreitung oder zu lange Zeile: der Versuch zählt trotzdem
        finally:
            active -= 1
            writer.close()
            write_log(log, entry)

    return await asyncio.start_server(handle, host, port, limit=MAX_LINE)


async def serve(host, ports, log):
    servers = [await listen(service, host, port, log) for service, port in ports.items()]
    for service, port in ports.items():
        print(f"{service} lauscht auf {host}:{port}", flush=True)
    await asyncio.gather(*(server.serve_forever() for server in servers))


def report(entries):
    if not entries:
        return "Noch keine Verbindungen."
    lines = [f"{len(entries)} Verbindungen, {entries[0]['zeit']} bis {entries[-1]['zeit']}"]
    for title, key in (("Adressen", "ip"), ("Dienste", "dienst"), ("Benutzernamen", "benutzer"),
                       ("Passwörter", "passwort"), ("Pfade", "pfad"), ("Programme", "programm")):
        counts = Counter(entry[key] for entry in entries if entry.get(key))
        if counts:
            lines.append(f"\n{title}")
            # json.dumps maskiert Steuerzeichen, sonst könnten Angreifer das Terminal manipulieren
            lines += [f"{count:>6}x  {json.dumps(value)[1:-1]}" for value, count in counts.most_common(10)]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("befehl", choices=["start", "bericht"])
    parser.add_argument("--host", default="127.0.0.1", help="0.0.0.0 macht den Honeypot im Netz erreichbar")
    parser.add_argument("--telnet", type=int, default=2323, metavar="PORT")
    parser.add_argument("--http", type=int, default=8080, metavar="PORT")
    parser.add_argument("--log", type=pathlib.Path, default="honeypot.jsonl")
    options = parser.parse_args()
    if options.befehl == "bericht":
        lines = options.log.read_text().splitlines() if options.log.exists() else []
        print(report([json.loads(line) for line in lines]))
        return 0
    try:
        asyncio.run(serve(options.host, {"telnet": options.telnet, "http": options.http}, options.log))
    except KeyboardInterrupt:
        return 0
    except OSError as error:
        print(f"Start nicht möglich: {error}")
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows nutzt beim Umleiten sonst cp1252
    sys.exit(main())
