import unittest
from probe import parse_http_status, probe_https


class ProbeTests(unittest.TestCase):
    def test_http_parser(self):
        self.assertEqual(parse_http_status(b"HTTP/1.1 200 OK"), 200)
        self.assertEqual(parse_http_status(b"HTTP/2 503 Service Unavailable"), 503)
        self.assertIsNone(parse_http_status(b"garbage"))
        self.assertIsNone(parse_http_status(b"HTTP/1.1 700 Unknown"))

    def test_public_host_restriction(self):
        with self.assertRaisesRegex(ValueError, "allowlist"):
            probe_https("127.0.0.1")

    def test_timeout_validation(self):
        with self.assertRaisesRegex(ValueError, "Timeout"):
            probe_https("www.python.org", timeout=30)


if __name__ == "__main__":
    unittest.main()
