# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

import httpx
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, ActionResult, OutputField
from soar_sdk.app import App
from soar_sdk.asset import AssetField, BaseAsset
from soar_sdk.exceptions import ActionFailure
from soar_sdk.params import Param, Params
from soar_sdk.shims.phantom.utils import is_url


CHECK_URL = "https://ws.isitphishing.org/check"
VALID_REPUTATIONS = ("PHISHING", "SPAM", "UNKNOWN", "REVOKED")
KNOWN_VERDICT_ERRORS = frozenset({"TIMEOUT", "NOT_EXPLORED", "TOO_MANY_REQUESTS", "ERROR (INVALID URL)"})
REQUEST_TIMEOUT = 30


class Asset(BaseAsset):
    customer_name: str = AssetField(description="Customer Name")
    customer_license: str = AssetField(description="Customer License/API Key", sensitive=True)


app = App(
    name="isitPhishing",
    app_type="reputation",
    logo="logo_isitphishing.svg",
    logo_dark="logo_isitphishing_dark.svg",
    product_vendor="isitPhishing",
    product_name="isitPhishing",
    publisher="Splunk",
    appid="70dbb862-f178-4eb0-8341-84a43ee47a2d",
    fips_compliant=True,
    asset_cls=Asset,
)


class UrlReputationParams(Params):
    url: str = Param(description="URL to query", primary=True, cef_types=["url", "domain"])


class UrlReputationOutput(ActionOutput):
    reputation: str = OutputField(example_values=VALID_REPUTATIONS)


class UrlReputationSummary(ActionOutput):
    reputation: str = OutputField(example_values=VALID_REPUTATIONS, column_name="Reputation")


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


@app.test_connectivity()
def test_connectivity(asset: Asset) -> None:
    """Validate the asset configuration for connectivity using supplied configuration."""
    check_reputation(asset, "https://www.phantomcyber.com")


@app.action(
    name="url reputation",
    identifier="url_reputation",
    description="Query for URL reputation",
    action_type="investigate",
    render_as="table",
    output_class=UrlReputationOutput,
    summary_type=UrlReputationSummary,
)
def url_reputation(params: UrlReputationParams, soar: SOARClient[UrlReputationSummary], asset: Asset):
    url = params.url if is_url(params.url) else f"http://{params.url}"
    try:
        reputation = check_reputation(asset, url)
    except ActionFailure as exc:
        # Preserve the input on failed results so playbooks can identify the URL.
        return ActionResult(status=False, message=exc.message, param=params.model_dump())

    soar.set_summary(UrlReputationSummary(reputation=reputation))
    soar.set_message(f"Reputation: {reputation}")
    # The legacy action returned a trailing empty object.
    return [UrlReputationOutput(reputation=reputation), ActionOutput()]


if __name__ == "__main__":
    app.cli()
