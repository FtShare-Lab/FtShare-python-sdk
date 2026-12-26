"""US market endpoints generated from ftshare-doc."""

from __future__ import annotations

from .types import Endpoint, build_endpoints


ENDPOINTS: dict[str, Endpoint] = build_endpoints({
    'eastmoney_us_stock_list': {
        'path': 'api/v1/market/data/eastmoney-us-stock-list',
        'title': '东方财富美股列表',
        'doc_file': '东方财富美股列表.md',
        'original_api': 'eastmoney_us_stock_list',
        'params': ('refresh', 'page', 'page_size'),
    },
    'eastmoney_us_stock_daily_ohlc': {
        'path': 'api/v1/market/data/eastmoney-us-stock-daily-ohlc',
        'title': '东方财富美股日OHLC',
        'doc_file': '东方财富美股日OHLC.md',
        'original_api': 'eastmoney_us_stock_daily_kline',
        'params': ('stock_code', 'start_date', 'end_date', 'page', 'page_size'),
    },
    'us_lastprice_all': {
        'path': 'api/v1/market/data/us-lastprice/all',
        'title': '美股最新价全市场行情',
        'doc_file': '美股最新价全市场行情.md',
        'original_api': 'us_lastprice_all',
        'params': (),
    },
    'us_lastprice_batch': {
        'path': 'api/v1/market/data/us-lastprice/batch',
        'title': '美股最新价批量行情',
        'doc_file': '美股最新价批量行情.md',
        'original_api': 'us_lastprice_batch',
        'params': ('symbols',),
    },
    'fzt_congress_trades': {
        'path': 'fzt/data/congress/trades',
        'title': '美国国会议员交易披露明细',
        'doc_file': '美国国会议员交易披露明细.md',
        'original_api': 'fzt_congress_trades',
        'params': (
            'member_name', 'stock_code', 'chamber', 'owner_type', 'transaction_type',
            'trade_date', 'start_date', 'end_date',
            'filing_date', 'filing_start_date', 'filing_end_date',
            'page', 'page_size',
        ),
        'max_page_size': 500,
    },
    'fzt_us_financials_income_statement': {
        'path': 'fzt/data/us-financials/income-statement',
        'title': '美股SEC利润表',
        'doc_file': '美股SEC利润表.md',
        'original_api': 'fzt_us_financials_income_statement',
        'params': (
            'stock_code', 'fiscal_year', 'report_type', 'period_end', 'basis',
            'period_end_from', 'period_end_to', 'filed_through', 'report_currency',
            'revision', 'fields', 'page', 'page_size',
        ),
        'max_page_size': 500,
    },
    'fzt_us_financials_cash_flow': {
        'path': 'fzt/data/us-financials/cash-flow',
        'title': '美股SEC现金流量表',
        'doc_file': '美股SEC现金流量表.md',
        'original_api': 'fzt_us_financials_cash_flow',
        'params': (
            'stock_code', 'fiscal_year', 'report_type', 'period_end', 'basis',
            'period_end_from', 'period_end_to', 'filed_through', 'report_currency',
            'revision', 'fields', 'page', 'page_size',
        ),
        'max_page_size': 500,
    },
    'fzt_us_financials_balance_sheet': {
        'path': 'fzt/data/us-financials/balance-sheet',
        'title': '美股SEC资产负债表',
        'doc_file': '美股SEC资产负债表.md',
        'original_api': 'fzt_us_financials_balance_sheet',
        'params': (
            'stock_code', 'fiscal_year', 'report_type', 'period_end', 'basis',
            'period_end_from', 'period_end_to', 'filed_through', 'report_currency',
            'revision', 'fields', 'page', 'page_size',
        ),
        'max_page_size': 500,
    },
})
