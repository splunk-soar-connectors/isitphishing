# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

from soar_sdk.app import App

from .actions import register_actions
from .asset import Asset
from .test_connectivity import run_test_connectivity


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


app.test_connectivity()(run_test_connectivity)
register_actions(app)


if __name__ == "__main__":
    app.cli()
