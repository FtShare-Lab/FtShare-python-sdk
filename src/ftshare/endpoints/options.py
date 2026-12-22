"""Options market endpoints generated from ftshare-doc."""

from __future__ import annotations

from .types import Endpoint, build_endpoints


ENDPOINTS: dict[str, Endpoint] = build_endpoints({
    'options_daily': {
        'path': 'options/daily-kline',
        'title': '期权日线行情',
        'doc_file': '期权日线行情.md',
        'original_api': 'options_daily',
        'params': ('security_id', 'trade_date', 'start_date', 'end_date', 'exchange', 'page', 'page_size'),
        'max_page_size': 10000,
    },
    'options_greeks': {
        'path': 'options/greeks',
        'title': '期权风险指标',
        'doc_file': '期权风险指标.md',
        'original_api': 'options_greeks',
        'params': ('trade_date', 'symbol', 'symbols', 'underlying', 'exchange', 'call_put', 'since_date', 'until_date', 'page', 'page_size'),
        'max_page_size': 10000,
    },
    'options_member_volume_position_rankings': {
        'path': 'options/member-volume-position-rankings',
        'title': '期权会员成交持仓排名',
        'doc_file': '期权会员成交持仓排名.md',
        'original_api': 'options_member_volume_position_rankings',
        'params': ('series', 'exchange', 'trade_date'),
    },
})
