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
    'options_institution_volume_ranking': {
        'path': 'options/institution-volume-ranking',
        'title': '期权机构成交量排名',
        'doc_file': '期权机构成交量排名.md',
        'original_api': 'options_institution_volume_ranking',
        'params': ('security_id', 'exchange', 'trade_date', 'start_date', 'end_date', 'page', 'page_size'),
        'max_page_size': 10000,
    },
    'options_institution_position_ranking': {
        'path': 'options/institution-position-ranking',
        'title': '期权机构持仓量排名',
        'doc_file': '期权机构持仓量排名.md',
        'original_api': 'options_institution_position_ranking',
        'params': ('security_id', 'exchange', 'trade_date', 'start_date', 'end_date', 'page', 'page_size'),
        'max_page_size': 10000,
    },
    'options_market_daily': {
        'path': 'options/market-daily',
        'title': '期权标的日成交持仓汇总',
        'doc_file': '期权标的日成交持仓汇总.md',
        'original_api': 'options_market_daily',
        'params': ('security_id', 'trade_date', 'start_date', 'end_date', 'exchange', 'page', 'page_size'),
        'max_page_size': 10000,
    },
    'options_market_monthly': {
        'path': 'options/market-monthly',
        'title': '期权标的月成交持仓汇总',
        'doc_file': '期权标的月成交持仓汇总.md',
        'original_api': 'options_market_monthly',
        'params': ('month', 'start_month', 'end_month', 'security_id', 'exchange', 'page', 'page_size'),
        'max_page_size': 10000,
    },
    'options_exercise_expiry': {
        'path': 'options/exercise-expiry',
        'title': '期权到期行权数据',
        'doc_file': '期权到期行权数据.md',
        'original_api': 'options_exercise_expiry',
        'params': ('expiry_date', 'start_date', 'end_date', 'source_date', 'security_id', 'exchange', 'call_put', 'min_exercise_volume', 'page', 'page_size', 'fields'),
        'max_page_size': 10000,
    },
    'options_exercise_daily': {
        'path': 'options/exercise-daily',
        'title': '期权行权日度数据',
        'doc_file': '期权行权日度数据.md',
        'original_api': 'options_exercise_daily',
        'params': ('trade_date', 'start_date', 'end_date', 'security_id', 'series', 'product', 'exchange', 'call_put', 'min_exercise_volume', 'page', 'page_size', 'fields'),
        'max_page_size': 10000,
    },
    'options_exercise_monthly': {
        'path': 'options/exercise-monthly',
        'title': '期权行权月度汇总',
        'doc_file': '期权行权月度汇总.md',
        'original_api': 'options_exercise_monthly',
        'params': ('month', 'start_month', 'end_month', 'series', 'exchange', 'product', 'min_exercise_volume', 'page', 'page_size', 'fields'),
        'max_page_size': 10000,
    },
    'options_minutes_kline': {
        'path': 'options/minutes-kline',
        'title': '期权历史分钟K线',
        'doc_file': '期权历史分钟K线.md',
        'original_api': 'options_minutes_kline',
        'params': ('security_id', 'trade_date', 'start_date', 'end_date', 'exchange', 'interval', 'only_traded', 'page', 'page_size', 'fields'),
        'max_page_size': 10000,
    },
    'options_realtime_minutes_kline': {
        'path': 'options/realtime-minutes-kline',
        'title': '期权实时分钟K线',
        'doc_file': '期权实时分钟K线.md',
        'original_api': 'options_realtime_minutes_kline',
        'params': ('symbols',),
    },
    'options_realtime_daily_kline': {
        'path': 'options/realtime-daily-kline',
        'title': '期权实时日K线',
        'doc_file': '期权实时日K线.md',
        'original_api': 'options_realtime_daily_kline',
        'params': ('symbols',),
    },
})
