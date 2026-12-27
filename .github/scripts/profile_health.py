"""Read-only, evidence-bound link and public GitHub bio monitoring.

The existing profile_audit.py owns README structure and canonical pin parity.
This module owns public HTTP reachability, local Markdown anchors and public bio.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
import re
import ssl
import sys
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

try:
    import certifi
except ImportError:
    certifi = None

# Always verify server certificates. Certifi is optional for offline unit tests,
# but pinned in the live GitHub Actions workflow to avoid stale system trust stores.
TLS_CONTEXT = ssl.create_default_context(cafile=certifi.where() if certifi else None)

LINK_RE = re.compile(r"!?\[[^\]]*\]\((https?://[^)\s]+|#[^)\s]+)\)")
HEAD_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)
MAX_REDIRECTS = 5
TIMEOUT_SECONDS = 12


class UnsafeURL(ValueError):
    """An external URL violates the explicit link-check domain boundary."""


def checked_url(url: str, allowed_hosts: set[str]) -> str:
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.hostname.lower() not in allowed_hosts:
        raise UnsafeURL("non-HTTPS or unapproved hostname")
    if parts.username or parts.password or parts.port not in (None, 443):
        raise UnsafeURL("credentials or non-standard port")
    if any(ch in url for ch in ("\r", "\n", "\x00")):
        raise UnsafeURL("control character in URL")
    return urlunsplit((parts.scheme, parts.netloc, parts.path or "/", parts.query, ""))


class RestrictedRedirects(HTTPRedirectHandler):
    def __init__(self, allowed_hosts: set[str]):
        super().__init__()
        self.allowed_hosts = allowed_hosts
        self.hops = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        checked_url(newurl, self.allowed_hosts)
        self.hops += 1
        if self.hops > MAX_REDIRECTS:
            raise UnsafeURL("too many redirects")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_status(url: str, allowed_hosts: set[str], timeout: float = TIMEOUT_SECONDS) -> dict:
    """Reachability check only; HTTP 2xx never implies content/anchor correctness."""
    clean_url = checked_url(url, allowed_hosts)
    errors = []
    for method in ("HEAD", "GET"):
        for attempt in range(2):
            try:
                redirect = RestrictedRedirects(allowed_hosts)
                opener = build_opener(redirect, HTTPSHandler(context=TLS_CONTEXT))
                req = Request(clean_url, method=method, headers={"User-Agent": "Yolol100-ProfileHealth/1.0", "Accept": "*/*"})
                with opener.open(req, timeout=timeout) as response:
                    final_url = checked_url(response.geturl(), allowed_hosts)
                    status = int(response.status)
                    if 200 <= status < 300:
                        return {"status": "PASS", "http": status, "method": method, "final_url": final_url}
                    errors.append(f"HTTP_{status}")
                    if status == 429:
                        return {"status": "BLOCKED", "reason": "HTTP_429_RATE_LIMIT"}
                    if status in (500, 502, 503, 504) and attempt == 0:
                        time.sleep(1)
                        continue
                    break
            except HTTPError as exc:
                errors.append(f"HTTP_{exc.code}")
                # A provider rate-limit cannot prove a broken link. Do not retry
                # or switch methods in a way that increases requests to that host.
                if exc.code == 429:
                    return {"status": "BLOCKED", "reason": "HTTP_429_RATE_LIMIT"}
                # LinkedIn can refuse automated probes with HTTP 999. This is
                # unavailable evidence, not proof that the link is broken.
                if (exc.code == 999
                        and urlsplit(clean_url).hostname in ("linkedin.com", "www.linkedin.com")
                        and urlsplit(exc.geturl()).hostname in ("linkedin.com", "www.linkedin.com")):
                    return {"status": "BLOCKED", "reason": "HTTP_999_PROVIDER_REFUSAL"}
                if exc.code in (500, 502, 503, 504) and attempt == 0:
                    time.sleep(1)
                    continue
                if method == "HEAD" and exc.code in (403, 405):
                    break  # allow GET fallback
                if method == "HEAD" and exc.code not in (403, 405):
                    return {"status": "FAIL", "reason": errors[-1]}
                break
            except UnsafeURL as exc:
                return {"status": "FAIL", "reason": "BLOCKED_DOMAIN: " + str(exc)}
            except (URLError, TimeoutError, OSError) as exc:
                errors.append(type(exc).__name__)
                if attempt == 0:
                    time.sleep(1)
                    continue
                break
        if method == "HEAD" and errors and errors[-1] not in ("HTTP_403", "HTTP_405", "URLError", "TimeoutError", "OSError"):
            return {"status": "FAIL", "reason": errors[-1]}
    return {"status": "FAIL", "reason": errors[-1] if errors else "NO_RESPONSE"}


def extract_links(text: str) -> list[str]:
    return list(dict.fromkeys(LINK_RE.findall(text)))


def slugify(label: str) -> str:
    label = unicodedata.normalize("NFKD", label).lower()
    label = re.sub(r"<[^>]*>", "", label)
    label = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", label)
    label = re.sub(r"[^\w\- ]", "", label)
    return re.sub(r"\s+", "-", label.strip())


def validate_anchors(text: str) -> dict:
    used: dict[str, int] = {}
    slugs = set()
    for h in HEAD_RE.findall(text):
        base = slugify(h)
        index = used.get(base, 0)
        used[base] = index + 1
        slugs.add(base + (f"-{index}" if index else ""))
    anchors = [url[1:] for url in extract_links(text) if url.startswith("#")]
    missing = sorted(set(anchors) - slugs)
    return {"status": "FAIL" if missing else "PASS", "checked": len(anchors), "missing": missing}


def check_bio(owner: str, expected: str, timeout: float = TIMEOUT_SECONDS) -> dict:
    # No write and no private profile access; GitHub REST public profile endpoint.
    if not re.fullmatch(r"[A-Za-z\d-]{1,39}", owner):
        return {"status": "FAIL", "reason": "INVALID_OWNER"}
    req = Request(f"https://api.github.com/users/{owner}", headers={
        "User-Agent": "Yolol100-ProfileHealth/1.0", "Accept": "application/vnd.github+json"
    })
    token = os.environ.get("GITHUB_TOKEN", "")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with build_opener(HTTPSHandler(context=TLS_CONTEXT)).open(req, timeout=timeout) as response:
            payload = json.load(response)
        actual = payload.get("bio")
        return {"status": "PASS" if actual == expected else "FAIL", "matches": actual == expected, "public_bio": actual}
    except HTTPError as exc:
        return {"status": "FAIL", "reason": f"HTTPError_{exc.code}"}
    except (URLError, OSError, ValueError) as exc:
        return {"status": "FAIL", "reason": type(exc).__name__}


def run(text: str, config: dict, check_external: bool = True, check_public_bio: bool = True) -> dict:
    links = extract_links(text)
    hosts = set(config["allowed_hosts"])
    external = [u for u in links if not u.startswith("#")]
    local = validate_anchors(text)
    results = []
    if check_external:
        # Every destination is independently checked; bounded concurrency avoids
        # serial hangs on unreachable portfolio/CDN URLs without hiding failures.
        def inspect(url: str) -> dict:
            try:
                return fetch_status(url, hosts)
            except UnsafeURL as exc:
                return {"status": "FAIL", "reason": "BLOCKED_DOMAIN: " + str(exc)}
            except Exception as exc:
                return {"status": "FAIL", "reason": "UNEXPECTED_" + type(exc).__name__}

        with ThreadPoolExecutor(max_workers=6) as executor:
            checked = list(executor.map(inspect, external))
        results = [
            {"url": url, **status}
            for url, status in zip(external, checked)
            if status["status"] != "PASS"
        ]
        link_state = "FAIL" if any(item["status"] == "FAIL" for item in results) else "BLOCKED" if results else "PASS"
    else:
        link_state = "NOT_RUN"
    bio = check_bio(config["owner"], config["expected_bio"]) if check_public_bio else {"status": "NOT_RUN"}
    states = [local["status"], link_state, bio["status"]]
    overall = next((status for status in ("FAIL", "BLOCKED", "NOT_RUN") if status in states), "PASS")
    return {
        "schema_version": 1,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "readme_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "overall": overall,
        "checks": {
            "local_anchors": local,
            "external_links": {"status": link_state, "checked": len(external) if check_external else 0, "issues": results},
            "public_bio": bio,
        },
        "not_verified": ["external link content meaning", "GitHub deep-link fragment destinations", "physical smartphone", "human recruiter experience", "Drive/Skill triplet hashes"],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--readme", type=Path, default=Path("README.md"))
    parser.add_argument("--config", type=Path, default=Path(".github/profile-health.json"))
    parser.add_argument("--output", type=Path, default=Path("profile-health-report.json"))
    parser.add_argument("--no-network", action="store_true", help="Local anchors only; external and bio NOT_RUN")
    args = parser.parse_args(argv)
    text = args.readme.read_text(encoding="utf-8")
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    if cfg.get("owner") != "Yolol100" or not cfg.get("expected_bio") or not cfg.get("allowed_hosts"):
        print("FAIL: invalid profile-health configuration", file=sys.stderr)
        return 1
    result = run(text, cfg, not args.no_network, not args.no_network)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    summary = result["checks"]
    print(f"{result['overall']}: anchors={summary['local_anchors']['status']}, links={summary['external_links']['status']} ({summary['external_links']['checked']} checked), bio={summary['public_bio']['status']}")
    for problem in summary["external_links"]["issues"]:
        print(problem["status"] + " link:", problem["url"], problem.get("reason"))
    # Offline --no-network validates local anchors only; an incomplete live
    # run must fail closed even when it has no explicit FAIL status.
    return 0 if result["overall"] == "PASS" or (args.no_network and result["overall"] == "NOT_RUN") else 1


if __name__ == "__main__":
    raise SystemExit(main())
