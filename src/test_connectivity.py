# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

from .asset import Asset
from .client import check_reputation


def run_test_connectivity(asset: Asset) -> None:
    """Validate the asset configuration for connectivity using supplied configuration."""
    check_reputation(asset, "https://www.phantomcyber.com")
