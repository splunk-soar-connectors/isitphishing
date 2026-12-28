# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField
from soar_sdk.params import Param, Params
from soar_sdk.shims.phantom.utils import is_url

from ..asset import Asset
from ..client import VALID_REPUTATIONS, check_reputation


class UrlReputationParams(Params):
    url: str = Param(description="URL to query", primary=True, cef_types=["url", "domain"])


class UrlReputationOutput(ActionOutput):
    reputation: str = OutputField(example_values=VALID_REPUTATIONS)


class UrlReputationSummary(ActionOutput):
    reputation: str = OutputField(example_values=VALID_REPUTATIONS, column_name="Reputation")


def url_reputation(params: UrlReputationParams, soar: SOARClient[UrlReputationSummary], asset: Asset):
    url = params.url if is_url(params.url) else f"http://{params.url}"
    reputation = check_reputation(asset, url)

    soar.set_summary(UrlReputationSummary(reputation=reputation))
    soar.set_message(f"Reputation: {reputation}")
    # The legacy action returned a trailing empty object.
    return [UrlReputationOutput(reputation=reputation), ActionOutput()]
