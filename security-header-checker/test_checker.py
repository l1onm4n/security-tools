import unittest
from email.message import Message

import checker

GOOD = [
    ("Strict-Transport-Security", "max-age=31536000; includeSubDomains"),
    ("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'"),
    ("X-Content-Type-Options", "nosniff"),
    ("Set-Cookie", "id=1; Secure; HttpOnly; SameSite=Lax"),
]


def failed(changes=(), drop=()):
    headers = Message()
    for name, value in GOOD:
        if name not in drop and name not in dict(changes):
            headers[name] = value
    for name, value in changes:
        headers[name] = value
    return [name for ok, name, _ in checker.check_headers(headers) if not ok]


class Headers(unittest.TestCase):
    def test_good_headers_pass(self):
        self.assertEqual(failed(), [])

    def test_missing_headers_are_reported(self):
        self.assertEqual(failed(drop=[name for name, _ in GOOD]),
                         ["HSTS", "Content-Security-Policy", "nosniff", "Clickjacking-Schutz"])

    def test_short_or_disabled_hsts_fails(self):
        for value in ("max-age=0", "max-age=300", "quatsch"):
            with self.subTest(value=value):
                self.assertEqual(failed([("Strict-Transport-Security", value)]), ["HSTS"])

    def test_quoted_hsts_value_is_valid(self):
        self.assertEqual(failed([("Strict-Transport-Security", 'Max-Age="31536000"')]), [])

    def test_csp_that_allows_any_inline_script_fails(self):
        csp = "script-src 'self' 'unsafe-inline'; frame-ancestors 'none'"
        self.assertEqual(failed([("Content-Security-Policy", csp)]), ["Content-Security-Policy"])

    def test_nonce_makes_unsafe_inline_harmless(self):
        csp = "script-src 'nonce-abc' 'unsafe-inline'; frame-ancestors 'none'"
        self.assertEqual(failed([("Content-Security-Policy", csp)]), [])

    def test_x_frame_options_also_counts(self):
        self.assertEqual(failed([("Content-Security-Policy", "default-src 'self'"), ("X-Frame-Options", "DENY")]), [])

    def test_cookie_without_flags_is_named_without_its_value(self):
        headers = Message()
        headers["Set-Cookie"] = "sitzung=geheim; Path=/"
        hint = next(hint for _, name, hint in checker.check_headers(headers) if name == "Cookie sitzung")
        self.assertIn("Secure, HttpOnly, SameSite", hint)
        self.assertNotIn("geheim", hint)

    def test_leaky_referrer_policy_fails(self):
        self.assertEqual(failed([("Referrer-Policy", "unsafe-url")]), ["Referrer-Policy"])


class Certificate(unittest.TestCase):
    def test_days_left(self):
        cert = {"notAfter": "Jan 31 00:00:00 2030 GMT"}
        self.assertEqual(checker.days_left(cert, now=1893456000), 30)  # 1. Januar 2030


class Url(unittest.TestCase):
    def test_https_is_the_default(self):
        self.assertEqual(checker.normalize("example.com"), "https://example.com")

    def test_other_schemes_are_rejected(self):
        for url in ("file:///etc/passwd", "ftp://example.com", "https://"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                checker.normalize(url)


if __name__ == "__main__":
    unittest.main()
