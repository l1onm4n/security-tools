import contextlib
import io
import pathlib
import struct
import tempfile
import unittest
import zlib

import entferner


def seg(marker, payload):
    return bytes([0xFF, marker]) + struct.pack(">H", len(payload) + 2) + payload


def exif(orientation=1, order=">"):
    head = b"MM\0*" if order == ">" else b"II*\0"
    entries = struct.pack(order + "HHIHH", 0x0112, 3, 1, orientation, 0)
    entries += struct.pack(order + "HHII", 0x8825, 4, 1, 0)
    return head + struct.pack(order + "IH", 8, 2) + entries + bytes(4) + b"GEHEIM"


JFIF = seg(0xE0, b"JFIF\0\1\1\0\0\1\0\1\0\0")
ICC = seg(0xE2, b"ICC_PROFILE\0\1\1farben")
SCAN = seg(0xDA, b"\1\1\0\0\x3f\0") + b"bild\xff\0daten\xff\xd0mehr"


def jpeg(*segments, tail=b""):
    return b"\xff\xd8" + b"".join(segments) + SCAN + b"\xff\xd9" + tail


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def png(*chunks, tail=b""):
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", bytes(13)) + b"".join(chunks)
            + chunk(b"IDAT", b"bild") + chunk(b"IEND", b"") + tail)


class Jpeg(unittest.TestCase):
    def test_removes_metadata_and_keeps_picture_and_colours(self):
        dirty = jpeg(JFIF, seg(0xE1, b"Exif\0\0" + exif()), seg(0xE1, b"http://ns.adobe.com/xap/GEHEIM"),
                     ICC, seg(0xED, b"GEHEIM"), seg(0xFE, b"GEHEIM"))
        clean, removed = entferner.clean(dirty)
        self.assertEqual(clean, jpeg(JFIF, ICC))
        self.assertIn("GPS-Position", removed)

    def test_drops_data_hidden_after_the_picture(self):
        self.assertEqual(entferner.clean(jpeg(JFIF, tail=b"GEHEIM"))[0], jpeg(JFIF))

    def test_keeps_only_the_rotation(self):
        for order in "><":
            with self.subTest(order=order):
                clean, _ = entferner.clean(jpeg(JFIF, seg(0xE1, b"Exif\0\0" + exif(6, order))))
                self.assertNotIn(b"GEHEIM", clean)
                tiff = clean[clean.index(b"Exif\0\0") + 6:]
                self.assertEqual(entferner.read_tiff(tiff), (6, False))

    def test_clean_picture_stays_identical(self):
        self.assertEqual(entferner.clean(jpeg(JFIF, ICC)), (jpeg(JFIF, ICC), []))

    def test_broken_files_are_rejected(self):
        whole = jpeg(JFIF)
        for data in (whole[:-2], whole[:8], b"\xff\xd8", b"\xff\xd8kaputt", b"GIF89a", b""):
            with self.subTest(data=data), self.assertRaises(ValueError):
                entferner.clean(data)


class Png(unittest.TestCase):
    def test_removes_text_exif_and_trailing_data(self):
        dirty = png(chunk(b"gAMA", bytes(4)), chunk(b"tEXt", b"GEHEIM"), chunk(b"eXIf", exif()), tail=b"GEHEIM")
        self.assertEqual(entferner.clean(dirty)[0], png(chunk(b"gAMA", bytes(4))))

    def test_truncated_png_is_rejected(self):
        with self.assertRaises(ValueError):
            entferner.clean(png()[:-6])


class Main(unittest.TestCase):
    def test_writes_a_copy_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            photo = pathlib.Path(folder, "foto.jpg")
            photo.write_bytes(jpeg(JFIF, seg(0xFE, b"GEHEIM")))
            before = photo.read_bytes()
            self.assertEqual(entferner.main([str(photo)]), 0)
            copy = pathlib.Path(folder, "foto_sauber.jpg")
            self.assertEqual(copy.read_bytes(), jpeg(JFIF))
            self.assertEqual(photo.read_bytes(), before)
            copy.write_bytes(b"schon da")
            self.assertEqual(entferner.main([str(photo)]), 1)
            self.assertEqual(copy.read_bytes(), b"schon da")


if __name__ == "__main__":
    unittest.main()
