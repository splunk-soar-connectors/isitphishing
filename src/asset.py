# Copyright (c) 2017-2026 Splunk Inc.
# SPDX-License-Identifier: Apache-2.0

from soar_sdk.asset import AssetField, BaseAsset


class Asset(BaseAsset):
    customer_name: str = AssetField(description="Customer Name")
    customer_license: str = AssetField(description="Customer License/API Key", sensitive=True)
