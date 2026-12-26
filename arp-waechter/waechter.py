#!/usr/bin/env python3
"""Warnt, wenn sich im lokalen Netz jemand per ARP-Spoofing als Router ausgibt (Linux und Windows)."""

import json
import socket
import struct
import subprocess
import sys
import time

INTERVAL = 2
POWERSHELL = """
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ErrorActionPreference = 'SilentlyContinue'
ConvertTo-Json -Depth 3 -InputObject @{
  neighbors = @(Get-NetNeighbor -AddressFamily IPv4 | Select-Object InterfaceAlias, IPAddress, LinkLayerAddress)
  routes = @(Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Select-Object InterfaceAlias, NextHop)
}
"""


def parse_arp(text):
    """/proc/net/arp -> {(Gerät, IP): MAC}, nur vollständige Einträge."""
    table = {}
    for line in text.splitlines()[1:]:
        ip, _, flags, mac, _, device = line.split()
        if int(flags, 16) & 2:
            table[device, ip] = mac.lower()
    return table


def parse_gateways(text):
    """/proc/net/route -> {(Gerät, Router-IP)}."""
    gateways = set()
    for line in text.splitlines()[1:]:
        device, destination, gateway, flags = line.split()[:4]
        if destination == "00000000" and int(flags, 16) & 2:
            gateways.add((device, socket.inet_ntoa(struct.pack("=L", int(gateway, 16)))))
    return gateways


def parse_windows(text):
    """Ausgabe von POWERSHELL -> (Tabelle, Router) wie bei parse_arp und parse_gateways."""
    data = json.loads(text)
    table = {}
    for entry in data["neighbors"]:
        mac = (entry["LinkLayerAddress"] or "").replace("-", ":").lower()
        # leer/null: nicht erreichbar, ff und 01:00:5e: Broadcast und Multicast, keine echten Geräte
        if mac and mac != "00:00:00:00:00:00" and not mac.startswith(("ff:ff:ff", "01:00:5e")):
            table[entry["InterfaceAlias"], entry["IPAddress"]] = mac
    gateways = {(r["InterfaceAlias"], r["NextHop"]) for r in data["routes"] if r["NextHop"] != "0.0.0.0"}
    return table, gateways


def find_alerts(known, current, gateways):
    alerts = []
    for key, mac in current.items():
        device, ip = key
        if known.get(key, mac) != mac:
            who = "ALARM: Router" if key in gateways else "Hinweis: Gerät"
            alerts.append(f"{who} {ip} ({device}) hat jetzt eine andere MAC: {known[key]} -> {mac}")
        if key in gateways:
            twins = [other for (dev, other), m in current.items() if m == mac and dev == device and other != ip]
            if twins:
                alerts.append(f"ALARM: Router {ip} ({device}) hat dieselbe MAC wie {', '.join(sorted(twins))}: {mac}")
    return alerts


def read_linux():
    with open("/proc/net/arp", encoding="ascii") as arp, open("/proc/net/route", encoding="ascii") as route:
        return parse_arp(arp.read()), parse_gateways(route.read())


def read_windows():
    command = ["powershell", "-NoProfile", "-NonInteractive", "-Command", POWERSHELL]
    result = subprocess.run(command, capture_output=True, check=True, timeout=60, encoding="utf-8")
    return parse_windows(result.stdout)


def main():
    read = read_windows if sys.platform == "win32" else read_linux
    known, previous = {}, []
    try:
        while True:
            current, gateways = read()
            if not known:
                for (device, ip), mac in current.items():
                    print(f"  {ip:<16} {mac}  {device}{'  <- Router' if (device, ip) in gateways else ''}")
                print("Wache läuft, Strg+C beendet.", flush=True)
            alerts = find_alerts(known, current, gateways)
            for alert in alerts:
                if alert not in previous:
                    print(time.strftime("%H:%M:%S"), alert, flush=True)
            previous = alerts
            known.update(current)
            time.sleep(INTERVAL)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"ARP-Tabelle nicht lesbar ({error}). Unterstützt werden Linux und Windows.")
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows nutzt beim Umleiten sonst cp1252
    sys.exit(main())
