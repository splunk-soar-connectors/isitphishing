# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

import httpx
from soar_sdk.exceptions import ActionFailure

from .asset import Asset


CHECK_URL = "https://ws.isitphishing.org/check"
VALID_REPUTATIONS = ("PHISHING", "SPAM", "UNKNOWN", "REVOKED")
KNOWN_VERDICT_ERRORS = frozenset({"TIMEOUT", "NOT_EXPLORED", "TOO_MANY_REQUESTS", "ERROR (INVALID URL)"})
REQUEST_TIMEOUT = 30


def check_reputation(asset: Asset, url: str) -> str:
    # The SDK snapshots asset configuration before SOAR trims string fields.
    customer_name = asset.customer_name.strip()
    if not customer_name:
        raise ActionFailure("Customer Name is required")

    try:
        response = httpx.post(
            CHECK_URL,
            data={
                "url": url,
                "version": "2",
                "force": "true",
                "name": customer_name,
                "license": asset.customer_license,
            },
            timeout=REQUEST_TIMEOUT,
        )
    except httpx.RequestError as exc:
        raise ActionFailure(f"Error Connecting to server. Details: {type(exc).__name__}") from None

    if not response.is_success:
        raise ActionFailure(f"Error from server. Status Code: {response.status_code}")

    content_type = response.headers.get("Content-Type", "").partition(";")[0].strip().lower()
    if not content_type.startswith("text/") or content_type == "text/html":
        raise ActionFailure(f"Expected a plain-text verdict from isitPhishing. Status Code: {response.status_code}")

    reputation = response.text.strip()
    verdict = reputation.upper()
    if verdict not in VALID_REPUTATIONS:
        message = "isitPhishing did not return a valid reputation verdict"
        if verdict in KNOWN_VERDICT_ERRORS:
            message = f"{message}: {reputation}"
        raise ActionFailure(message)

    return reputation
