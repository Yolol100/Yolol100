"""Deterministic checks for the public GitHub profile README.

The central Yolol100/.github github-admin.json owns desired pin order.
No career metrics or project capabilities are inferred by this checker.
"""

import json
import re
import sys
from pathlib import Path

EXPECTED_OWNER = "Yolol100"
EXPECTED_SECTIONS = (
    "Engineering expertise",
    "Selected engineering work",
    "AI & automation engineering",
    "Website & design cases",
    "How I approach delivery",
    "More work & contact",
)
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
FEATURED_RE = re.compile(
    r"^\|\s*\[[^\]]+\]\(https://github\.com/Yolol100/([A-Za-z0-9_.-]+)\)\s*\|",
    re.MULTILINE,
)
KEY_RE = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"-----BEGIN (?:OPENSSH|RSA|EC) PRIVATE KEY-----"
)


def section_text(readme, title):
    match = re.search(
        rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)",
        readme,
        flags=re.MULTILINE | re.DOTALL,
    )
    return match.group(1) if match else None


def audit_profile(readme, config):
    errors = []
    if not readme.startswith("# ") or readme.splitlines()[0] != "# Andrew Baeten":
        errors.append("The profile headline must be exactly: Andrew Baeten")

    headings = re.findall(r"^## (.+?)\s*$", readme, re.MULTILINE)
    if len(headings) != len(set(headings)):
        errors.append("Duplicate section heading")
    for title in EXPECTED_SECTIONS:
        if title not in headings:
            errors.append(f"Missing section: {title}")

    links = LINK_RE.findall(readme)
    targets = [url for _, url in links]
    if not any(
        "portfolio" in label.lower()
        and (url == "#selected-engineering-work"
             or url.rstrip("/") == "https://github.com/Yolol100")
        for label, url in links
    ):
        errors.append("Missing prominent, self-contained GitHub portfolio link")
    if not any(url.startswith("https://www.linkedin.com/") for url in targets):
        errors.append("Missing LinkedIn link")
    if not any(url.startswith("mailto:") for url in targets):
        errors.append("Missing email contact")

    cases = section_text(readme, "Website & design cases")
    case_targets = [url for _, url in LINK_RE.findall(cases or "")]
    case_repos = [
        url[len("https://github.com/Yolol100/"):].split("/")[0].split("#")[0].split("?")[0]
        for url in case_targets
        if url.startswith("https://github.com/Yolol100/")
    ]
    if len(set(case_repos)) < 3:
        errors.append("At least three distinct GitHub-backed design cases are required")

    if not isinstance(config, dict) or config.get("owner") != EXPECTED_OWNER:
        errors.append("Invalid central GitHub config owner")
        config = {}
    repositories = config.get("repositories", [])
    names = [
        repo.get("name") for repo in repositories
        if isinstance(repo, dict) and isinstance(repo.get("name"), str)
    ] if isinstance(repositories, list) else []
    if len(names) != len(set(names)) or not names:
        errors.append("Invalid central repository inventory")
    for case_repo in case_repos:
        if case_repo not in names:
            errors.append(f"Unknown design case repository: {case_repo}")

    profile = config.get("profile", {})
    pins = profile.get("desired_pins", []) if isinstance(profile, dict) else []
    if not isinstance(pins, list) or len(pins) != 6 or len(set(pins)) != 6:
        errors.append("The central config must define six unique pinned projects")
        pins = []
    if any(pin not in names for pin in pins):
        errors.append("A desired pin is missing from the central inventory")

    selected = section_text(readme, "Selected engineering work")
    selected_repos = FEATURED_RE.findall(selected or "")
    if selected_repos != pins:
        errors.append(f"Selected projects differ from central pin order: {selected_repos!r}")
    if len(selected_repos) != 6:
        errors.append("Selected engineering work must contain six repository rows")

    # A project may have one overview link and a distinct deep link to
    # test evidence. Repeating the exact same URL still adds no value.
    seen_urls = set()
    for _, url in links:
        if url.startswith("https://github.com/Yolol100/"):
            repo = url[len("https://github.com/Yolol100/"):].split("/")[0]
            repo = repo.split("?")[0].split("#")[0]
            if repo not in names:
                errors.append(f"Unknown portfolio repository link: {repo}")
            canonical_url = url.rstrip("/")
            if canonical_url in seen_urls:
                errors.append(f"Repeated GitHub link: {canonical_url}")
            seen_urls.add(canonical_url)

    if KEY_RE.search(readme):
        errors.append("Possible secret content in the public profile")
    return errors


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: profile_audit.py README.md github-admin.json")
    readme = Path(sys.argv[1]).read_text(encoding="utf-8")
    config = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    errors = audit_profile(readme, config)
    if errors:
        for error in errors:
            print("FAIL:", error, file=sys.stderr)
        return 1
    print("PASS: self-contained portfolio, project cases, contacts, unique links and central pin order")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
