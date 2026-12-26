#!/usr/bin/env python3
"""Entfernt Metadaten (GPS, Kamera, Datum) aus JPEG und PNG, ohne das Bild neu zu komprimieren."""

import pathlib
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# Nur diese Zusatz-Chunks beeinflussen, wie das Bild aussieht. Alles Unbekannte fliegt raus.
PNG_KEEP = {b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"iCCP", b"cICP", b"sBIT", b"bKGD", b"pHYs", b"acTL", b"fcTL", b"fdAT"}


def read_tiff(tiff):
    """Liest aus EXIF-Daten nur zwei Dinge: (Drehung 1-8, enthält GPS?)."""
    order = {b"II": "<", b"MM": ">"}.get(tiff[:2])
    rotation, gps = 1, False
    try:
        if order:
            start = struct.unpack_from(order + "I", tiff, 4)[0]
            for i in range(struct.unpack_from(order + "H", tiff, start)[0]):
                tag, _, _, value = struct.unpack_from(order + "HHIH", tiff, start + 2 + 12 * i)
                if tag == 0x0112 and 1 <= value <= 8:
                    rotation = value
                gps = gps or tag == 0x8825
    except struct.error:
        pass  # kaputtes EXIF wird sowieso entfernt
    return rotation, gps


def rotation_tiff(rotation):
    return b"MM\0*" + struct.pack(">IHHHIHHI", 8, 1, 0x0112, 3, 1, rotation, 0, 0)


def clean_jpeg(data):
    out, removed, rotation = [data[:2]], [], 1
    pos = 2
    while True:
        if data[pos:pos + 1] != b"\xff" or pos + 2 > len(data):
            raise ValueError("JPEG ist beschädigt oder abgeschnitten")
        marker = data[pos + 1]
        if marker == 0xFF:  # Füllbyte
            pos += 1
            continue
        if marker == 0xD9:
            if data[pos + 2:]:
                removed.append("Daten hinter dem Bild")
            break
        if pos + 4 > len(data):
            raise ValueError("JPEG ist abgeschnitten")
        end = pos + 2 + struct.unpack_from(">H", data, pos + 2)[0]
        payload = data[pos + 4:end]
        if end < pos + 4 or end > len(data):
            raise ValueError("JPEG ist beschädigt oder abgeschnitten")

        if marker == 0xE0 and payload.startswith(b"JFIF\0") and len(payload) >= 14:
            out.append(b"\xff\xe0\0\x10" + payload[:12] + b"\0\0")  # ohne Vorschaubild
        elif marker == 0xE1 and payload.startswith(b"Exif\0\0"):
            rotation, gps = read_tiff(payload[6:])
            if payload[6:] != rotation_tiff(rotation):
                removed += ["EXIF"] + ["GPS-Position"] * gps
        elif marker == 0xE2 and payload.startswith(b"ICC_PROFILE\0") or marker == 0xEE and payload.startswith(b"Adobe"):
            out.append(data[pos:end])  # Farben
        elif 0xE0 <= marker <= 0xEF:
            removed.append("XMP" if b"ns.adobe.com/xap" in payload[:40] else f"APP{marker - 0xE0}")
        elif marker == 0xFE:
            removed.append("Kommentar")
        else:
            if marker == 0xDA:  # danach folgen Bilddaten bis zum nächsten echten Marker
                while True:
                    end = data.find(b"\xff", end)
                    if end < 0 or end + 1 >= len(data):
                        raise ValueError("JPEG ist abgeschnitten")
                    if data[end + 1] != 0 and not 0xD0 <= data[end + 1] <= 0xD7:
                        break
                    end += 2
            out.append(data[pos:end])
        pos = end
    if rotation > 1:  # sonst läge ein Hochkant-Foto plötzlich auf der Seite
        exif = b"Exif\0\0" + rotation_tiff(rotation)
        out.insert(2 if out[1].startswith(b"\xff\xe0") else 1, b"\xff\xe1" + struct.pack(">H", len(exif) + 2) + exif)
    return b"".join(out) + b"\xff\xd9", removed


def clean_png(data):
    out, removed, pos, kind = [PNG_SIGNATURE], [], 8, b""
    while kind != b"IEND":
        if pos + 12 > len(data):
            raise ValueError("PNG ist abgeschnitten")
        length, kind = struct.unpack_from(">I4s", data, pos)
        end = pos + 12 + length
        if end > len(data):
            raise ValueError("PNG ist beschädigt oder abgeschnitten")
        if kind[:1].isupper() or kind in PNG_KEEP:
            out.append(data[pos:end])
        elif kind == b"eXIf":
            rotation, gps = read_tiff(data[pos + 8:end - 4])
            tiff = rotation_tiff(rotation)
            if data[pos + 8:end - 4] != tiff:
                removed += ["EXIF"] + ["GPS-Position"] * gps
            if rotation > 1:
                out.append(struct.pack(">I", len(tiff)) + b"eXIf" + tiff + struct.pack(">I", zlib.crc32(b"eXIf" + tiff)))
        else:
            removed.append(kind.decode("ascii", "replace"))
        pos = end
    if data[pos:]:
        removed.append("Daten hinter dem Bild")
    return b"".join(out), removed


def clean(data):
    """Gibt (saubere Datei, Liste des Entfernten) zurück."""
    if data.startswith(b"\xff\xd8"):
        return clean_jpeg(data)
    if data.startswith(PNG_SIGNATURE):
        return clean_png(data)
    raise ValueError("nur JPEG und PNG werden unterstützt")


def main(names):
    if not names:
        print("Benutzung: python3 entferner.py foto.jpg [weitere Fotos]")
        return 2
    failed = False
    for name in names:
        source = pathlib.Path(name)
        target = source.with_name(f"{source.stem}_sauber{source.suffix}")
        try:
            data, removed = clean(source.read_bytes())
            with target.open("xb") as file:  # x: überschreibt nie etwas
                file.write(data)
        except FileExistsError:
            print(f"FEHLER {source}: {target.name} gibt es schon")
            failed = True
        except (OSError, ValueError) as error:
            print(f"FEHLER {source}: {error}")
            failed = True
        else:
            print(f"{source} -> {target.name}")
            print("  entfernt: " + (", ".join(dict.fromkeys(removed)) or "nichts, war schon sauber"))
    return int(failed)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows nutzt beim Umleiten sonst cp1252
    sys.exit(main(sys.argv[1:]))
