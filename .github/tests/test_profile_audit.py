"""Regression scenarios for the GitHub profile presentation contract."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from profile_audit import audit_profile


PINS = [
    "ACF-Text-Manager",
    "soocool-for-woocommerce",
    "Content-Sync-Manager",
    "theme",
    "Designchecker",
    "Ultracache-pro",
]


def sample():
    rows = "\\n".join(
        f"| [{name}](https://github.com/Yolol100/{name}) | Example project |"
        for name in PINS
    )
    readme = (
        "# Andrew Baeten\\n\\n"
        "[GitHub portfolio](#selected-engineering-work) · "
        "[LinkedIn](https://www.linkedin.com/in/example/) · "
        "[Email](mailto:info@example.com)\\n\\n"
        "## Engineering expertise\\n\\nWordPress and automation.\\n\\n"
        "## Selected engineering work\\n\\n"
        "| Project | Description |\\n| --- | --- |\\n"
        + rows
        + "\\n\\n## AI & automation engineering\\n\\nEngineering examples.\\n\\n"
        "## Website & design cases\\n\\n"
        "[Block theme](https://github.com/Yolol100/theme/tree/main/theme/webactueel-starter) · "
        "[Design QA](https://github.com/Yolol100/Designchecker/tree/main/src) · "
        "[ACF editor](https://github.com/Yolol100/ACF-Text-Manager#workflow-at-a-glance)\\n\\n"
        "## How I approach delivery\\n\\nWith tests.\\n\\n"
        "## More work & contact\\n\\nWordPress developer.\\n"
    )
    config = {
        "owner": "Yolol100",
        "repositories": [{"name": x} for x in PINS + ["seochecker"]],
        "profile": {"desired_pins": list(PINS)},
    }
    return readme, config


class ProfileAuditTests(unittest.TestCase):
    def test_valid_profile(self):
        readme, config = sample()
        self.assertEqual(audit_profile(readme, config), [])

    def assert_rejected(self, readme, config):
        issues = audit_profile(readme, config)
        self.assertTrue(issues, "Expected profile audit to reject modified input")

    def test_missing_headline(self):
        a, c = sample()
        self.assert_rejected(a.replace("# Andrew Baeten", "# Different Person"), c)

    def test_missing_portfolio(self):
        a, c = sample()
        self.assert_rejected(a.replace("[GitHub portfolio](#selected-engineering-work)", "[GitHub portfolio](https://example.com)"), c)

    def test_missing_linkedin(self):
        a, c = sample()
        self.assert_rejected(a.replace("https://www.linkedin.com/in/example/", "https://example.com"), c)

    def test_missing_contact(self):
        a, c = sample()
        self.assert_rejected(a.replace("mailto:info@example.com", "https://example.com"), c)

    def test_missing_case(self):
        a, c = sample()
        self.assert_rejected(a.replace("[ACF editor](https://github.com/Yolol100/ACF-Text-Manager#workflow-at-a-glance)", ""), c)

    def test_duplicate_case_does_not_count_as_three(self):
        a, c = sample()
        self.assert_rejected(a.replace("https://github.com/Yolol100/Designchecker/tree/main/src", "https://github.com/Yolol100/theme/tree/main/theme/webactueel-starter"), c)

    def test_offsite_cases_do_not_count(self):
        a, c = sample()
        a = a.replace("https://github.com/Yolol100/Designchecker/tree/main/src", "https://example.com/case")
        self.assert_rejected(a, c)

    def test_unknown_case_repository_is_rejected(self):
        a, c = sample()
        a = a.replace("https://github.com/Yolol100/Designchecker/tree/main/src", "https://github.com/Yolol100/unknown-showcase/src")
        self.assert_rejected(a, c)

    def test_missing_section(self):
        a, c = sample()
        self.assert_rejected(a.replace("## How I approach delivery", "## My other work"), c)

    def test_duplicate_section(self):
        a, c = sample()
        self.assert_rejected(a + "\n## How I approach delivery\n\nDuplicated.\n", c)

    def test_reordered_pins(self):
        a, c = sample()
        first = f"| [{PINS[0]}](https://github.com/Yolol100/{PINS[0]})"
        second = f"| [{PINS[1]}](https://github.com/Yolol100/{PINS[1]})"
        a = a.replace(first, "TEMP_ENTRY").replace(second, first).replace("TEMP_ENTRY", second)
        self.assert_rejected(a, c)

    def test_missing_pin(self):
        a, c = sample()
        line = f"| [{PINS[-1]}](https://github.com/Yolol100/{PINS[-1]}) | Example project |\n"
        self.assert_rejected(a.replace(line, ""), c)

    def test_duplicate_repository_link(self):
        a, c = sample()
        self.assert_rejected(a + "\n[Again](https://github.com/Yolol100/Designchecker)\n", c)

    def test_distinct_verification_deep_link_is_allowed(self):
        a, c = sample()
        deep_link = "[Verification](https://github.com/Yolol100/ACF-Text-Manager#verification)"
        a = a.replace("Example project", deep_link, 1)
        self.assertEqual(audit_profile(a, c), [])

    def test_repeated_deep_link_is_rejected(self):
        a, c = sample()
        deep_link = "[Verification](https://github.com/Yolol100/ACF-Text-Manager#verification)"
        a = a.replace("Example project", deep_link, 1)
        self.assert_rejected(a + "\n" + deep_link + "\n", c)

    def test_duplicate_root_link_with_trailing_slash_is_rejected(self):
        a, c = sample()
        self.assert_rejected(
            a + "\n[Repeat](https://github.com/Yolol100/ACF-Text-Manager/)\n", c
        )

    def test_unknown_repository(self):
        a, c = sample()
        self.assert_rejected(a + "\n[Unknown](https://github.com/Yolol100/not-a-real-project)\n", c)

    def test_wrong_config_owner(self):
        a, c = sample()
        c["owner"] = "OtherOwner"
        self.assert_rejected(a, c)

    def test_config_missing_pin_repository(self):
        a, c = sample()
        c["repositories"] = [x for x in c["repositories"] if x["name"] != PINS[0]]
        self.assert_rejected(a, c)

    def test_duplicate_config_pins(self):
        a, c = sample()
        c["profile"]["desired_pins"][-1] = PINS[0]
        self.assert_rejected(a, c)

    def test_secret_marker(self):
        a, c = sample()
        self.assert_rejected(a + "\n-----BEGIN OPENSSH PRIVATE KEY-----\n", c)

    def test_wrong_headline_exact_match(self):
        a, c = sample()
        self.assert_rejected(a.replace("# Andrew Baeten", "# Andrew Baeten — WordPress"), c)

    def test_each_expected_section_required(self):
        a, c = sample()
        for heading in ("Engineering expertise", "Selected engineering work", "AI & automation engineering", "Website & design cases", "How I approach delivery", "More work & contact"):
            with self.subTest(heading=heading):
                self.assert_rejected(a.replace("## " + heading, "## Renamed section"), c)

    def test_two_approved_extra_repositories(self):
        a, c = sample()
        a += "\\n[Hosting](https://github.com/Yolol100/HostingerDeployBridge) · [Marketing](https://github.com/Yolol100/MarketingEngine)\\n"
        c["repositories"] += [{"name": "HostingerDeployBridge"}, {"name": "MarketingEngine"}]
        self.assertEqual(audit_profile(a, c), [])
        c["repositories"].pop()
        self.assert_rejected(a, c)

    def test_layout_headline_contract(self):
        layout = (Path(__file__).resolve().parents[1] / "scripts" / "profile_layout.cjs").read_text(encoding="utf-8")
        self.assertIn("observation.headline === `Andrew Baeten`", layout)
        self.assertNotIn("observation.headline === `Andrew Baeten — Senior WordPress & WooCommerce Developer`", layout)


if __name__ == "__main__":
    unittest.main()
