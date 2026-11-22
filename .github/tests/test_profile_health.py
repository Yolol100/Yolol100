"""Deterministic no-network checks of profile link hygiene and status integrity."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from profile_health import UnsafeURL, checked_url, extract_links, run, slugify, validate_anchors


CONFIG = {"owner": "Yolol100", "expected_bio": "expected", "allowed_hosts": ["github.com", "andrewbaeten.nl"]}


class ProfileHealthTests(unittest.TestCase):
    def test_allowlist_and_fragment(self):
        self.assertEqual(checked_url("https://github.com/Yolol100#anchor", {"github.com"}), "https://github.com/Yolol100")
        for url in ("http://github.com", "https://127.0.0.1/admin", "https://github.com.evil.test", "https://user@github.com", "https://github.com:8443"):
            with self.subTest(url=url), self.assertRaises(UnsafeURL):
                checked_url(url, {"github.com"})

    def test_duplicate_links_dedupe_and_images(self):
        text = "[One](https://github.com/a) ![Photo](https://andrewbaeten.nl/a.png) [Two](https://github.com/a)"
        self.assertEqual(extract_links(text), ["https://github.com/a", "https://andrewbaeten.nl/a.png"])

    def test_internal_anchors(self):
        text = "# A Title\n\n## Selected engineering work\n\n[Projects](#selected-engineering-work)"
        self.assertEqual(validate_anchors(text)["status"], "PASS")
        self.assertEqual(validate_anchors(text.replace("#selected-engineering-work", "#missing"))["missing"], ["missing"])

    def test_duplicate_heading_slugs(self):
        text = "# Hello\n\n## Hello\n\n[2](#hello-1)"
        self.assertEqual(validate_anchors(text)["status"], "PASS")

    def test_unapproved_domains_fail_with_evidence(self):
        result = run("# Title\n[Unsafe](https://example.net/path)", CONFIG, check_public_bio=False)
        self.assertEqual(result["overall"], "FAIL")
        self.assertIn("BLOCKED_DOMAIN", result["checks"]["external_links"]["issues"][0]["reason"])

    def test_no_network_is_not_pass(self):
        result = run("# Title\n[Link](https://github.com/Yolol100)", CONFIG, check_external=False, check_public_bio=False)
        self.assertEqual(result["overall"], "NOT_RUN")
        self.assertEqual(result["checks"]["external_links"]["status"], "NOT_RUN")

    @patch("profile_health.check_bio")
    @patch("profile_health.fetch_status")
    def test_failed_link_prevents_pass(self, fake_http, fake_bio):
        fake_http.return_value = {"status": "FAIL", "reason": "HTTP_404"}
        fake_bio.return_value = {"status": "PASS"}
        result = run("# Title\n[Link](https://github.com/Yolol100)", CONFIG)
        self.assertEqual(result["overall"], "FAIL")

    @patch("profile_health.check_bio")
    @patch("profile_health.fetch_status")
    def test_bio_drift_prevents_pass(self, fake_http, fake_bio):
        fake_http.return_value = {"status": "PASS", "http": 200}
        fake_bio.return_value = {"status": "FAIL", "matches": False, "public_bio": "old"}
        result = run("# Title\n[Link](https://github.com/Yolol100)", CONFIG)
        self.assertEqual(result["overall"], "FAIL")

    @patch("profile_health.check_bio")
    @patch("profile_health.fetch_status")
    def test_success_with_checked_evidence(self, fake_http, fake_bio):
        fake_http.return_value = {"status": "PASS", "http": 200}
        fake_bio.return_value = {"status": "PASS", "matches": True}
        result = run("# Title\n[Link](https://github.com/Yolol100)", CONFIG)
        self.assertEqual(result["overall"], "PASS")
        self.assertEqual(result["checks"]["external_links"]["checked"], 1)

    def test_slugify(self):
        self.assertEqual(slugify("WordPress & WooCommerce — Developer!"), "wordpress-woocommerce-developer")


if __name__ == "__main__":
    unittest.main()
