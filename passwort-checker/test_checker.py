import contextlib
import hashlib
import io
import unittest
from unittest import mock

import checker

# SHA-1("password") = 5BAA6 1E4C9B93F3F0682250B6CF8331B7EE68FD8
SUFFIX = "1E4C9B93F3F0682250B6CF8331B7EE68FD8"
OTHER = "0" * 35


class PwnedCount(unittest.TestCase):
    def test_sends_only_first_five_hash_characters(self):
        sent = []
        checker.pwned_count("password", lambda prefix: sent.append(prefix) or f"{OTHER}:1")
        self.assertEqual(sent, ["5BAA6"])

    def test_returns_how_often_the_password_leaked(self):
        body = f"{OTHER}:3\r\n{SUFFIX}:42\r\n"
        self.assertEqual(checker.pwned_count("password", lambda _: body), 42)

    def test_returns_zero_when_not_in_list(self):
        self.assertEqual(checker.pwned_count("password", lambda _: f"{OTHER}:3"), 0)

    def test_rejects_a_reply_that_is_not_a_hash_list(self):
        for body in ("", "<html>Login</html>"):
            with self.subTest(body=body), self.assertRaises(ValueError):
                checker.pwned_count("password", lambda _: body)


class Weaknesses(unittest.TestCase):
    def test_short_password(self):
        self.assertEqual(len(checker.weaknesses("Xk9!pQ2z")), 1)

    def test_repetitive_password(self):
        self.assertEqual(len(checker.weaknesses("abababababababababab")), 1)

    def test_long_passphrase_is_fine(self):
        self.assertEqual(checker.weaknesses("lampe wolke fahrrad sieben"), [])


class Main(unittest.TestCase):
    def run_main(self, password, **pwned):
        out = io.StringIO()
        with mock.patch("getpass.getpass", return_value=password), \
                mock.patch.object(checker, "pwned_count", **pwned), \
                contextlib.redirect_stdout(out):
            code = checker.main()
        return code, out.getvalue()

    def test_good_password_exits_zero(self):
        self.assertEqual(self.run_main("lampe wolke fahrrad sieben", return_value=0)[0], 0)

    def test_leaked_password_exits_one(self):
        self.assertEqual(self.run_main("lampe wolke fahrrad sieben", return_value=7)[0], 1)

    def test_network_error_never_counts_as_safe(self):
        code, out = self.run_main("lampe wolke fahrrad sieben", side_effect=OSError("offline"))
        self.assertEqual(code, 2)
        self.assertNotIn("nicht gefunden", out)

    def test_password_is_never_printed(self):
        out = self.run_main("geheimes-testwort-123", return_value=7)[1]
        self.assertNotIn("geheimes-testwort-123", out)


if __name__ == "__main__":
    unittest.main()
