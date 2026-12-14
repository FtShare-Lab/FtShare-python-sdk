"""US dark-pool market endpoints generated from ftshare-doc."""

from __future__ import annotations

from .types import Endpoint, build_endpoints


ENDPOINTS: dict[str, Endpoint] = build_endpoints({
    'usdark_symbols': {
        'path': 'api/v1/market/data/usdark/symbols',
        'title': '暗盘标的列表',
        'doc_file': '暗盘标的列表.md',
        'original_api': 'usdark_symbols',
        'params': ('page', 'page_size', 'market', 'q'),
        'max_page_size': 200,
    },
    'usdark_stock_intraday': {
        'path': 'api/v4/market/data/usdark/stock-intraday',
        'title': '暗盘分时',
        'doc_file': '暗盘分时.md',
        'original_api': 'usdark_stock_intraday',
        'params': ('symbol', 'range', 'days', 'ts_ms'),
    },
    'usdark_stock_candlesticks': {
        'path': 'api/v1/market/data/usdark/stock-candlesticks',
        'title': '暗盘历史日K线',
        'doc_file': '暗盘历史日K线.md',
        'original_api': 'usdark_stock_candlesticks',
        'params': ('symbol', 'interval_unit', 'until_ts_millis', 'since_ts_millis', 'adjust_kind', 'limit'),
    },
    'usdark_stock_minutes': {
        'path': 'api/v2/market/data/usdark/stock_minutes',
        'title': '暗盘历史分钟K线',
        'doc_file': '暗盘历史分钟K线.md',
        'original_api': 'usdark_stock_minutes',
        'params': ('symbol', 'since_ts_millis', 'until_ts_millis', 'interval_value', 'adjust_kind', 'limit'),
    },
})
