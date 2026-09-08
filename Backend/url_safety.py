import re
from urllib.parse import urlparse


SUSPICIOUS_KEYWORDS = [
    "login",
    "verify",
    "verification",
    "account",
    "secure",
    "update",
    "password",
    "signin",
    "confirm",
]


def analyze_url(raw_url):
    raw_url = str(raw_url or "").strip()

    if not raw_url:
        return {
            "success": False,
            "status": "INVALID URL",
            "risk_score": 100,
            "risk_label": "INVALID URL",
            "findings": ["URL is empty."]
        }

    # Add scheme if the user did not provide one
    test_url = raw_url

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", test_url):
        test_url = "https://" + test_url

    try:
        parsed = urlparse(test_url)
    except Exception:
        return {
            "success": False,
            "status": "INVALID URL",
            "risk_score": 100,
            "risk_label": "INVALID URL",
            "findings": ["URL could not be parsed."]
        }

    hostname = parsed.hostname or ""

    if not hostname:
        return {
            "success": False,
            "status": "INVALID URL",
            "risk_score": 100,
            "risk_label": "INVALID URL",
            "findings": ["A valid domain name was not found."]
        }

    risk_score = 0
    findings = []

    # HTTPS check
    is_https = parsed.scheme.lower() == "https"

    if is_https:
        https_status = "PASS"
    else:
        https_status = "WARNING"
        risk_score += 20
        findings.append("The URL does not use HTTPS.")

    # Domain format check
    domain_valid = bool(
        re.match(
            r"^(?=.{1,253}$)([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}$",
            hostname
        )
    )

    if domain_valid:
        domain_status = "PASS"
    else:
        domain_status = "WARNING"
        risk_score += 25
        findings.append("The domain format looks unusual.")

    # Very long hostname
    if len(hostname) > 60:
        risk_score += 10
        findings.append("The hostname is unusually long.")

    # Too many subdomains
    subdomain_count = len(hostname.split(".")) - 2

    if subdomain_count >= 3:
        risk_score += 10
        findings.append("The URL contains many subdomain levels.")

    # IP address instead of normal domain
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", hostname):
        risk_score += 20
        findings.append("The URL uses an IP address instead of a domain name.")

    # @ symbol
    if "@" in test_url:
        risk_score += 20
        findings.append("The URL contains an @ symbol, which can be misleading.")

    # Punycode
    if "xn--" in hostname.lower():
        risk_score += 15
        findings.append("The domain uses punycode.")

    # Many hyphens
    if hostname.count("-") >= 4:
        risk_score += 10
        findings.append("The domain contains many hyphens.")

    # Suspicious keywords
    lowered_url = test_url.lower()

    matched_keywords = [
        keyword
        for keyword in SUSPICIOUS_KEYWORDS
        if keyword in lowered_url
    ]

    if matched_keywords:
        risk_score += min(20, len(matched_keywords) * 5)
        findings.append(
            "Suspicious keywords detected: "
            + ", ".join(matched_keywords)
        )

    # Very long URL
    if len(test_url) > 120:
        risk_score += 10
        findings.append("The URL is unusually long.")

    # Many query parameters
    query_symbols = test_url.count("?") + test_url.count("&")

    if query_symbols >= 8:
        risk_score += 10
        findings.append("The URL contains many query parameters.")

    # Keep score between 0 and 100
    risk_score = min(100, max(0, risk_score))

    # Risk classification
    if risk_score >= 60:
        risk_label = "HIGH RISK"
        status = "WARNING"
    elif risk_score >= 30:
        risk_label = "SUSPICIOUS"
        status = "WARNING"
    else:
        risk_label = "LOW RISK"
        status = "SAFE"

    if not findings:
        findings.append("No obvious warning signs were detected.")

    return {
        "success": True,
        "status": status,
        "risk_score": risk_score,
        "risk_label": risk_label,
        "https": {
            "status": https_status,
            "secure": is_https
        },
        "domain": {
            "status": domain_status,
            "valid": domain_valid,
            "hostname": hostname
        },
        "findings": findings
    }