# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

from soar_sdk.app import App

from .url_reputation import UrlReputationOutput, UrlReputationSummary, url_reputation


def register_actions(app: App) -> None:
    app.register_action(
        action=url_reputation,
        name="url reputation",
        identifier="url_reputation",
        description="Query for URL reputation",
        action_type="investigate",
        render_as="table",
        output_class=UrlReputationOutput,
        summary_type=UrlReputationSummary,
    )
