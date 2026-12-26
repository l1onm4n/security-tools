import asyncio
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

import honeypot


class Services(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.log = pathlib.Path(folder.name, "log.jsonl")

    async def talk(self, service, data):
        server = await honeypot.listen(service, "127.0.0.1", 0, self.log)
        async with server:
            reader, writer = await asyncio.open_connection(*server.sockets[0].getsockname())
            writer.write(data)
            answer = await asyncio.wait_for(reader.read(), 5)
            writer.close()
        return answer

    def entries(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()] if self.log.exists() else []

    async def test_telnet_records_the_login_and_always_refuses(self):
        answer = await self.talk("telnet", b"\xff\xfb\x01root\r\n1234\r\n")
        self.assertIn(b"Login incorrect", answer)
        entry = self.entries()[0]
        self.assertEqual((entry["benutzer"], entry["passwort"], entry["ip"]), ("root", "1234", "127.0.0.1"))

    async def test_http_records_path_and_login(self):
        body = b"username=admin&password=a%20b"
        answer = await self.talk("http", b"POST /admin HTTP/1.1\r\nUser-Agent: bot\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
        self.assertTrue(answer.startswith(b"HTTP/1.1 401"))
        entry = self.entries()[0]
        self.assertEqual((entry["pfad"], entry["passwort"], entry["programm"]), ("POST /admin", "a b", "bot"))

    async def test_garbage_and_oversized_input_do_not_crash(self):
        for service in ("telnet", "http"):
            for data in (b"\x00\xfe\n\n\n", b"A" * 100_000 + b"\n", b"POST / HTTP/1.1\r\nContent-Length: -5\r\n\r\n",
                         b"POST / HTTP/1.1\r\nContent-Length: 99999999999\r\n\r\n"):
                with self.subTest(service=service, data=data[:20]), mock.patch.object(honeypot, "TIMEOUT", 0.3):
                    try:
                        await self.talk(service, data)
                    except ConnectionError:
                        pass
        self.assertTrue(self.entries())

    async def test_silent_client_is_disconnected(self):
        with mock.patch.object(honeypot, "TIMEOUT", 0.2):
            await self.talk("telnet", b"")

    async def test_full_log_stops_growing(self):
        self.log.write_text("x" * 50)
        with mock.patch.object(honeypot, "MAX_LOG", 40):
            await self.talk("telnet", b"root\r\n1234\r\n")
        self.assertEqual(self.log.stat().st_size, 50)

    @unittest.skipIf(sys.platform == "win32", "Windows kennt keine Unix-Dateirechte")
    async def test_log_is_private(self):
        await self.talk("telnet", b"root\r\n1234\r\n")
        self.assertEqual(self.log.stat().st_mode & 0o777, 0o600)


class Report(unittest.TestCase):
    def test_counts_and_neutralizes_terminal_codes(self):
        entry = {"zeit": "2026-01-01T00:00:00+00:00", "dienst": "telnet", "ip": "10.0.0.6",
                 "benutzer": "root", "passwort": "\x1b[2J\u202e"}
        text = honeypot.report([entry, entry])
        self.assertIn("2x  10.0.0.6", text)
        self.assertNotIn("\x1b", text)
        self.assertNotIn("\u202e", text)

    def test_empty_log(self):
        self.assertIn("Noch keine", honeypot.report([]))


if __name__ == "__main__":
    unittest.main()
