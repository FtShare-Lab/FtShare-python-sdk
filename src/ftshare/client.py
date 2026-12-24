"""Public synchronous FtShare client assembled from ftshare-doc topic mixins."""

from __future__ import annotations

from collections.abc import Mapping

from .apis import (
    BondApiMixin,
    EconomicApiMixin,
    EtfApiMixin,
    LofApiMixin,
    ForexApiMixin,
    FundApiMixin,
    FuturesApiMixin,
    OptionsApiMixin,
    HkApiMixin,
    IndexApiMixin,
    LlmCorpusApiMixin,
    SpotApiMixin,
    StockApiMixin,
    UsApiMixin,
    UsdarkApiMixin,
)
from .base import DEFAULT_BASE_URL, BaseClient, get_base_url, set_base_url


class FtshareClient(
    StockApiMixin,
    HkApiMixin,
    UsApiMixin,
    UsdarkApiMixin,
    IndexApiMixin,
    EtfApiMixin,
    LofApiMixin,
    FundApiMixin,
    FuturesApiMixin,
    OptionsApiMixin,
    BondApiMixin,
    EconomicApiMixin,
    LlmCorpusApiMixin,
    SpotApiMixin,
    ForexApiMixin,
    BaseClient,
):
    """Synchronous client for all documented FtShare data endpoints.

    The class combines ftshare-doc topic mixins while keeping one public
    client surface. Users should continue to construct it via ``ftshare.market_api``.
    """


def market_api(
    base_url: str | None = None,
    timeout: float = 10,
    headers: Mapping[str, str] | None = None,
    api_key: str | None = None,
) -> FtshareClient:
    """Create a synchronous FtShare market data API client.

    Args:
        base_url: Optional client-specific base URL. Defaults to the module
            base URL.
        timeout: Request timeout in seconds.
        headers: Optional headers sent with every request.
        api_key: Optional FtShare API key. Defaults to the ``FTSHARE_API_KEY``
            environment variable.

    Returns:
        A configured ``FtshareClient`` instance.
    """
    return FtshareClient(base_url=base_url, timeout=timeout, headers=headers, api_key=api_key)


__all__ = [
    "DEFAULT_BASE_URL",
    "FtshareClient",
    "get_base_url",
    "market_api",
    "set_base_url",
]
