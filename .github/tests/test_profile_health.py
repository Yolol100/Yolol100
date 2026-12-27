"""Deterministic no-network checks of profile link hygiene and status integrity."""

import sys
import unittest
from urllib.error import HTTPError
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from profile_health import UnsafeURL, check_bio, checked_url, extract_links, fetch_status, run, slugify, validate_anchors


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

    @patch("profile_health.time.sleep")
    @patch("profile_health.build_opener")
    def test_http_429_stops_immediately_without_get_fallback(self, opener, sleep):
        url = "https://www.linkedin.com/in/example/"
        opener.return_value.open.side_effect = HTTPError(url, 429, "rate-limited", {}, None)
        result = fetch_status(url, {"www.linkedin.com"})
        self.assertEqual(result, {"status": "BLOCKED", "reason": "HTTP_429_RATE_LIMIT"})
        self.assertEqual(opener.return_value.open.call_count, 1)
        sleep.assert_not_called()

    @patch("profile_health.time.sleep")
    @patch("profile_health.build_opener")
    def test_linkedin_999_is_blocked_without_retry(self, opener, sleep):
        url = "https://www.linkedin.com/in/example/"
        opener.return_value.open.side_effect = HTTPError(url, 999, "provider refusal", {}, None)
        result = fetch_status(url, {"www.linkedin.com"})
        self.assertEqual(result, {"status": "BLOCKED", "reason": "HTTP_999_PROVIDER_REFUSAL"})
        self.assertEqual(opener.return_value.open.call_count, 1)
        sleep.assert_not_called()

    @patch("profile_health.time.sleep")
    @patch("profile_health.build_opener")
    def test_999_elsewhere_remains_fail(self, opener, sleep):
        url = "https://github.com/example"
        opener.return_value.open.side_effect = HTTPError(url, 999, "unexpected response", {}, None)
        self.assertEqual(fetch_status(url, {"github.com"}), {"status": "FAIL", "reason": "HTTP_999"})
        self.assertEqual(opener.return_value.open.call_count, 1)
        sleep.assert_not_called()

    @patch("profile_health.time.sleep")
    @patch("profile_health.build_opener")
    def test_linkedin_redirect_to_other_host_999_remains_fail(self, opener, sleep):
        url = "https://www.linkedin.com/in/example/"
        opener.return_value.open.side_effect = HTTPError("https://github.com/example", 999, "unexpected response", {}, None)
        self.assertEqual(fetch_status(url, {"www.linkedin.com", "github.com"}), {"status": "FAIL", "reason": "HTTP_999"})
        self.assertEqual(opener.return_value.open.call_count, 1)
        sleep.assert_not_called()

    @patch("profile_health.check_bio")
    @patch("profile_health.fetch_status")
    def test_provider_999_still_prevents_pass(self, fake_http, fake_bio):
        fake_http.return_value = {"status": "BLOCKED", "reason": "HTTP_999_PROVIDER_REFUSAL"}
        fake_bio.return_value = {"status": "PASS"}
        result = run("# Title\n[Link](https://www.linkedin.com/in/example/)", CONFIG)
        self.assertEqual(result["overall"], "BLOCKED")
        self.assertEqual(result["checks"]["external_links"]["issues"][0]["reason"], "HTTP_999_PROVIDER_REFUSAL")

    @patch("profile_health.check_bio")
    @patch("profile_health.fetch_status")
    def test_blocked_link_prevents_pass_without_false_broken_link(self, fake_http, fake_bio):
        fake_http.return_value = {"status": "BLOCKED", "reason": "HTTP_429_RATE_LIMIT"}
        fake_bio.return_value = {"status": "PASS"}
        result = run("# Title\n[Link](https://github.com/Yolol100)", CONFIG)
        self.assertEqual(result["overall"], "BLOCKED")
        self.assertEqual(result["checks"]["external_links"]["status"], "BLOCKED")
        self.assertEqual(result["checks"]["external_links"]["issues"][0]["reason"], "HTTP_429_RATE_LIMIT")

    @patch("profile_health.build_opener")
    def test_bio_http_error_preserves_status_code(self, opener):
        url = "https://api.github.com/users/Yolol100"
        opener.return_value.open.side_effect = HTTPError(url, 403, "Forbidden", {}, None)
        result = check_bio("Yolol100", "expected")
        self.assertEqual(result, {"status": "FAIL", "reason": "HTTPError_403"})

    def test_slugify(self):
        self.assertEqual(slugify("WordPress & WooCommerce — Developer!"), "wordpress-woocommerce-developer")


if __name__ == "__main__":
    unittest.main()
