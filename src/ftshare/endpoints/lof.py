"""LOF endpoints generated from ftshare-doc."""

from __future__ import annotations

from .types import Endpoint, build_endpoints


ENDPOINTS: dict[str, Endpoint] = build_endpoints({
    'lof_candlesticks': {
        'path': 'api/v1/market/data/lof-candlesticks',
        'title': 'LOFK线',
        'doc_file': 'LOFK线.md',
        'original_api': 'lof_candlesticks',
        'params': ('symbol', 'interval_unit', 'adjust_kind', 'since_ts_millis', 'until_ts_millis', 'limit'),
    },
    'lof_candlesticks_batch': {
        'path': 'api/v2/market/data/lof-candlesticks/batch',
        'title': '批量LOFK线',
        'doc_file': '批量LOFK线.md',
        'original_api': 'lof_candlesticks_batch',
        'params': ('symbols', 'interval_unit', 'adjust_kind', 'since_ts_millis', 'until_ts_millis', 'limit'),
    },
    'lof_minutes': {
        'path': 'api/v2/market/data/lof_minutes',
        'title': 'LOF历史分钟行情',
        'doc_file': 'LOF历史分钟行情.md',
        'original_api': 'lof_minutes',
        'params': ('symbol', 'interval_value', 'adjust_kind', 'since_ts_millis', 'until_ts_millis', 'limit'),
    },
    'lof_minutes_batch': {
        'path': 'api/v2/market/data/lof_minutes/batch',
        'title': '批量LOF历史分钟行情',
        'doc_file': '批量LOF历史分钟行情.md',
        'original_api': 'lof_minutes_batch',
        'params': ('symbols', 'interval_value', 'adjust_kind', 'since_ts_millis', 'until_ts_millis', 'limit'),
    },
    'lof_realtime_minute_kline': {
        'path': 'api/v4/market/data/lof-realtime-minute-kline',
        'title': 'LOF实时分钟K线',
        'doc_file': 'LOF实时分钟K线.md',
        'original_api': 'lof_realtime_minute_kline',
        'params': ('symbols',),
    },
    'lof_realtime_day_kline': {
        'path': 'api/v4/market/data/lof-realtime-day-kline',
        'title': 'LOF实时日K线',
        'doc_file': 'LOF实时日K线.md',
        'original_api': 'lof_realtime_day_kline',
        'params': ('symbols',),
    },
})
