# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

from unittest.mock import PropertyMock, patch

import httpx
import pytest
from soar_sdk.app_client import AppClient
from soar_sdk.exceptions import ActionFailure

from src.app import Asset, UrlReputationParams, app, check_reputation


@pytest.fixture
def asset():
    return Asset(customer_name="test-account", customer_license="fixture-only")


@pytest.mark.parametrize(
    ("original_url", "sent_url", "response"),
    [
        ("example.com", "http://example.com", " Unknown\n"),
        ("https://example.com/a", "https://example.com/a", "PHISHING"),
    ],
)
def test_url_reputation_playbook_result(asset, original_url, sent_url, response):
    with patch("src.app.httpx.post", return_value=httpx.Response(200, text=response)) as post:
        assert app.get_actions()["url_reputation"](UrlReputationParams(url=original_url), soar=AppClient(), asset=asset)

    post.assert_called_once_with(
        "https://ws.isitphishing.org/check",
        data={"url": sent_url, "version": "2", "force": "true", "name": "test-account", "license": "fixture-only"},
        timeout=30,
    )
    result = app.actions_manager.get_results()[-1]
    assert result.get_param() == {"url": original_url}
    assert result.get_message() == f"Reputation: {response.strip()}"
    assert result.get_summary() == {"reputation": response.strip()}
    assert result.get_data() == [{"reputation": response.strip()}, {}]


@pytest.mark.parametrize("verdict", ["TIMEOUT", "NOT_EXPLORED", "TOO_MANY_REQUESTS", "ERROR (Invalid url)"])
def test_failed_verdict_preserves_playbook_parameter(asset, verdict):
    with patch("src.app.httpx.post", return_value=httpx.Response(200, text=verdict)):
        assert not app.get_actions()["url_reputation"](UrlReputationParams(url="example.com"), soar=AppClient(), asset=asset)

    result = app.actions_manager.get_results()[-1]
    assert result.get_param() == {"url": "example.com"}
    assert result.get_message() == f"isitPhishing did not return a valid reputation verdict: {verdict}"
    assert result.get_data() == []


@pytest.mark.parametrize(
    ("response", "message"),
    [
        (httpx.Response(403, text="Forbidden"), "Status Code: 403"),
        (httpx.Response(200, html="<html>Proxy error</html>"), "Expected a plain-text verdict"),
        (httpx.Response(200, text="Invalid license fixture-only"), r"Invalid license \[redacted\]"),
    ],
)
def test_vendor_errors(asset, response, message):
    with (
        patch("src.app.httpx.post", return_value=response),
        pytest.raises(ActionFailure, match=message),
    ):
        check_reputation(asset, "https://example.com")


def test_connectivity_runs_vendor_check(asset):
    with (
        patch("src.app.httpx.post", return_value=httpx.Response(200, text="UNKNOWN")) as post,
        patch.object(type(app), "asset", new_callable=PropertyMock, return_value=asset),
    ):
        assert app.get_actions()["test_connectivity"]()
    assert post.call_args.kwargs["data"]["url"] == "https://www.phantomcyber.com"
