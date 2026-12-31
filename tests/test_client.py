from __future__ import annotations

from urllib.parse import urlencode

import pytest
import pandas as pd

import ftshare as ft
from ftshare import FtshareAPIError, FtshareDecodeError, FtshareHTTPError
from ftshare.client import FtshareClient
from ftshare.endpoints import ENDPOINTS


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text="{}", json_error=False, content=b"", headers=None, chunks=None):
        self.status_code = status_code
        self._payload = payload
        self.text = text
        self._json_error = json_error
        self.content = content
        self.headers = headers or {}
        self._chunks = chunks

    def json(self):
        if self._json_error:
            raise ValueError("not json")
        return self._payload

    def iter_content(self, chunk_size=1):
        if self._chunks is not None:
            yield from self._chunks
            return
        for start in range(0, len(self.content), chunk_size):
            yield self.content[start : start + chunk_size]

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
        return False


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, params=None, timeout=None, headers=None, stream=False):
        self.calls.append(
            {
                "url": url,
                "params": params,
                "timeout": timeout,
                "headers": headers,
                "stream": stream,
            }
        )
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    def post(self, url, json=None, timeout=None, headers=None):
        self.calls.append(
            {
                "url": url,
                "json": json,
                "timeout": timeout,
                "headers": headers,
            }
        )
        return self.responses.pop(0)


def paginated_records(records, page=1, pages=1):
    return {
        "code": 0,
        "message": "success",
        "data": {
            "pageNum": page,
            "pageSize": 2,
            "total": len(records),
            "pages": pages,
            "records": records,
        },
    }


class OffsetPagingSession:
    """Fake session mimicking the server's offset = (page - 1) * page_size window."""

    def __init__(self, rows, pages):
        self.rows = list(rows)
        self.pages = pages
        self.calls = []

    def get(self, url, params=None, timeout=None, headers=None, stream=False):
        self.calls.append({"url": url, "params": params, "headers": headers})
        page = params["page"]
        page_size = params["page_size"]
        start = (page - 1) * page_size
        window = self.rows[start : start + page_size]
        payload = {
            "code": 0,
            "message": "success",
            "data": {
                "pageNum": page,
                "pageSize": page_size,
                "total": len(self.rows),
                "pages": self.pages,
                "records": window,
            },
        }
        return FakeResponse(payload=payload)



def test_new_endpoints_forward_documented_parameters():
    session = FakeSession([FakeResponse(payload=paginated_records([{"code": "NVDA"}]))] * 2 + [FakeResponse(payload={"code": 200, "message": "success", "data": {"n": 5}})] * 3)
    client = FtshareClient(session=session)

    client.eastmoney_us_stock_list(refresh=True, page=1, page_size=5, as_dataframe=False)
    client.stock_ggcg_em(symbol="股东增持", page=1, page_size=5, as_dataframe=False)
    client.stk_code_change(trade_code="000001.SZ", start_date="20200101", end_date="20201231", as_dataframe=False)
    client.stk_status_change(trade_code="000001.SZ", change_date="20200101", change_type="上市", as_dataframe=False)
    client.nth_trade_date(n=5, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/eastmoney-us-stock-list"
    assert session.calls[0]["params"] == {"refresh": "true", "page": 1, "page_size": 5}
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/holder/stock-ggcg-em"
    assert session.calls[1]["params"] == {"symbol": "股东增持", "page": 1, "page_size": 5}
    assert session.calls[2]["params"] == {"trade_code": "000001.SZ", "start_date": "20200101", "end_date": "20201231"}
    assert session.calls[3]["params"] == {"trade_code": "000001.SZ", "change_date": "20200101", "change_type": "上市"}
    assert session.calls[4]["params"] == {"n": 5}


def test_stock_st_history_forwards_documented_parameters():
    session = FakeSession(
        [
            FakeResponse(payload={"code": 200, "message": "success", "data": [{"symbol": "600735.SH", "st_type": "ST"}]}),
            FakeResponse(payload={"code": 200, "message": "success", "data": []}),
        ]
    )
    client = FtshareClient(session=session)

    rows = client.stock_st_history(symbol="600735.SH,000004.SZ", as_dataframe=False)
    client.stock_st_history(symbol="000004.SZ", st_type="退市整理期", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/stock-st-history"
    assert session.calls[0]["params"] == {"symbol": "600735.SH,000004.SZ"}
    assert rows == [{"symbol": "600735.SH", "st_type": "ST"}]
    assert session.calls[1]["params"] == {"symbol": "000004.SZ", "st_type": "退市整理期"}


def test_stock_ggcg_em_rejects_page_size_above_200():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.stock_ggcg_em(page_size=201)


def test_api_key_is_sent_as_header_and_not_query_param(monkeypatch):
    monkeypatch.delenv("FTSHARE_API_KEY", raising=False)
    session = FakeSession([FakeResponse(payload={})])
    client = FtshareClient(
        session=session,
        api_key="explicit-key",
        headers={"User-Agent": "test"},
    )

    client.get("api/v1/market/data/demo", symbol="000001.SZ")

    assert session.calls[0]["headers"] == {
        "User-Agent": "test",
        "FTSHARE_API_KEY": "explicit-key",
    }
    assert session.calls[0]["params"] == {"symbol": "000001.SZ"}


def test_api_key_falls_back_to_environment(monkeypatch):
    monkeypatch.setenv("FTSHARE_API_KEY", "environment-key")
    session = FakeSession([FakeResponse(payload={})])

    FtshareClient(session=session).get("api/v1/market/data/demo")

    assert session.calls[0]["headers"] == {"FTSHARE_API_KEY": "environment-key"}


def test_explicit_api_key_overrides_header_value(monkeypatch):
    monkeypatch.setenv("FTSHARE_API_KEY", "environment-key")
    session = FakeSession([FakeResponse(payload={})])
    client = FtshareClient(session=session, api_key="explicit-key", headers={"FTSHARE_API_KEY": "old-key"})

    client.get("api/v1/market/data/demo")

    assert session.calls[0]["headers"]["FTSHARE_API_KEY"] == "explicit-key"


def test_package_base_url_assignment_is_used_by_market_api():
    original = ft.BASE_URL
    ft.BASE_URL = "https://assigned.example.com/data/"
    try:
        assert ft.market_api().base_url == "https://assigned.example.com/data/"
    finally:
        ft.set_base_url(original)


def test_url_join_and_none_params_are_filtered():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(base_url="https://ftai.chat/ftshare-gateway/", session=session)

    client.stk_limit(symbol="000001.SZ", trade_date=None, page=1)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/stk-limit"
    assert session.calls[0]["params"] == {"symbol": "000001.SZ", "page": 1}


def test_data_prefix_is_not_duplicated():
    session = FakeSession([FakeResponse(payload={})])
    client = FtshareClient(base_url="https://ftai.chat/ftshare-gateway/", session=session)

    client.get("/data/api/v1/market/data/demo")

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/demo"


def test_gateway_prefix_is_not_duplicated():
    session = FakeSession([FakeResponse(payload={})])
    client = FtshareClient(base_url="https://ftai.chat/ftshare-gateway/", session=session)

    client.get("/gateway/api/v1/market/data/demo")

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/demo"


def test_get_defaults_to_extracted_records():
    session = FakeSession([FakeResponse(payload=paginated_records([{"id": 1}]))])
    client = FtshareClient(session=session)

    df = client.get("api/v1/market/data/demo")

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"id": 1}]


def test_get_as_dataframe_false_returns_records():
    session = FakeSession([FakeResponse(payload=paginated_records([{"id": 1}]))])
    client = FtshareClient(session=session)

    rows = client.get("api/v1/market/data/demo", as_dataframe=False)

    assert rows == [{"id": 1}]


def test_get_raw_true_returns_full_payload():
    payload = paginated_records([{"id": 1}])
    session = FakeSession([FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    assert client.get("api/v1/market/data/demo", raw=True) == payload


def test_index_description_list_extracts_index_descriptions_rows():
    payload = {
        "code": 200,
        "message": "success",
        "data": {
            "index_descriptions": [
                {"index_code": "000001", "index_orig": "中证指数"},
                {"index_code": "000002", "index_orig": "中证指数"},
            ],
            "page": 1,
            "page_size": 2,
            "total": 2,
        },
    }
    session = FakeSession([FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    df = client.index_description_list(page=1, page_size=2)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/index/index_description"
    assert session.calls[0]["params"] == {"page": 1, "page_size": 2}
    assert df.to_dict("records") == [
        {"index_code": "000001", "index_orig": "中证指数"},
        {"index_code": "000002", "index_orig": "中证指数"},
    ]


def test_index_description_list_all_pages_stops_on_short_page():
    def page(rows, number):
        return {
            "code": 200,
            "message": "success",
            "data": {
                "index_descriptions": rows,
                "page": number,
                "page_size": 2,
                "total": 3,
            },
        }

    session = FakeSession([
        FakeResponse(payload=page([{"index_code": "000001"}, {"index_code": "000002"}], 1)),
        FakeResponse(payload=page([{"index_code": "000003"}], 2)),
    ])
    client = FtshareClient(session=session)

    df = client.index_description_list(all_pages=True, page_size=2)

    assert len(session.calls) == 2
    assert df["index_code"].tolist() == ["000001", "000002", "000003"]


def test_requested_endpoint_api_versions():
    expected_paths = {
        "usdark_symbols": "api/v1/market/data/usdark/symbols",
        "usdark_stock_intraday": "api/v4/market/data/usdark/stock-intraday",
        "usdark_stock_candlesticks": "api/v1/market/data/usdark/stock-candlesticks",
        "usdark_stock_minutes": "api/v2/market/data/usdark/stock_minutes",
        "hk_candlesticks": "api/v2/market/data/hk/hk-candlesticks",
        "stock_announcements": "api/v2/market/data/announcements/stock-announcements",
        "stock_prospectuses": "api/v2/market/data/announcements/stock-prospectuses",
        "stock_reports": "api/v2/market/data/report/stock-reports",
        "stock_minutes": "api/v2/market/data/stock_minutes",
        "stock_minute_seal": "api/v2/market/data/stock-minute-seal",
        "futures_minutes": "api/v2/market/data/futures_minutes",
        "etf_minutes": "api/v2/market/data/etf_minutes",
        "index_minutes": "api/v2/market/data/index_minutes",
        "stock_ggmx_buy_ranking": "api/v2/market/data/holder/stock-ggmx-buy-ranking",
        "stock_ggmx_sell_ranking": "api/v2/market/data/holder/stock-ggmx-sell-ranking",
        "stock_institution_holdings": "api/v2/market/data/share/stock-institution-holdings",
        "stock_institution_holdings_detail": "api/v2/market/data/share/stock-institution-holdings-detail",
        "stock_institution_share_holdings": "api/v2/market/data/institution/institution-share-holdings",
        "ashare_interactions": "api/v2/market/data/ashare-interactions",
        "eastmoney_concept_boards": "api/v1/market/data/eastmoney-concept-boards",
        "eastmoney_board_constituents": "api/v1/market/data/eastmoney-board-constituents",
        "eastmoney_board_daily_kline": "api/v1/market/data/eastmoney-board-daily-ohlc",
        "global_index_daily_kline": "api/v1/market/data/global-index/daily-kline",
        "eastmoney_sector_flow": "api/v1/market/data/eastmoney-sector-flow",
        "ths_board_kline": "api/v1/market/data/ths-board-kline",
        "ths_board_list": "api/v1/market/data/ths-board-list",
        "eastmoney_all_board_daily_kline": "api/v1/market/data/eastmoney-all-board-daily-ohlc",
        "stock_ggmx": "api/v1/market/data/holder/stock-ggmx",
        "report_announcement_list": "api/v1/market/data/report-announcements/list",
        "report_announcement_summary": "api/v2/market/data/report-announcements/summary",
        "stock_intraday_auction_volume_symbol": "api/v1/market/data/intraday-auction-volume/symbol",
        "ths_all_board_kline": "api/v1/market/data/ths-all-board-kline",
        "stock_candlesticks_batch": "api/v2/market/data/stock-candlesticks/batch",
        "stock_minutes_batch": "api/v2/market/data/stock_minutes/batch",
        "cb_lists": "api/v1/market/data/cb/cb-lists",
        "eastmoney_futures_strange": "api/v1/market/data/eastmoney-futures-strange",
        "member_build_process": "api/v2/market/data/member-build-process",
        "member_position_ranking": "api/v2/market/data/member-position-ranking",
        "hsi_daily_weight": "api/v1/market/data/hk/hsi-daily-weight",
        "stk_ah_comparison": "api/v1/market/data/hk/stk-ah-comparison",
        "sw_index_history_minutes": "api/v1/market/data/sw-index/history-minutes",
        "sw_index_daily_quotes": "api/v1/market/data/sw-index/daily-quotes",
        "futures_daily_kline": "api/v1/market/data/futures/daily-kline",
        "futures_minutes_single": "api/v2/market/data/futures_minutes/single",
        "index_minutes_batch": "api/v2/market/data/index_minutes/batch",
        "etf_minutes_batch": "api/v2/market/data/etf_minutes/batch",
        "etf_announcements": "api/v2/market/data/announcements/etf-announcements",
        "etf_candlesticks_batch": "api/v2/market/data/etf-candlesticks/batch",
        "etf_component_details": "api/v2/market/data/etf-component-details",
        "etf_net_value": "api/v2/market/data/etf-net-value",
        "etf_pcf_infos": "api/v2/market/data/etf-pcf/etf-pcf-infos",
        "etf_share": "api/v2/market/data/etf-share",
        "index_candlesticks_batch": "api/v2/market/data/index-candlesticks/batch",
        "stock_dividends_effective": "api/v2/market/data/stock-dividends-effective",
        "eastmoney_dapan_flow": "api/v1/market/data/eastmoney-dapan-flow",
        "search": "api/v1/market/security/search/",
        "eastmoney_rank": "api/v1/market/data/eastmoney-rank",
        "ths_hot_list": "api/v1/market/data/ths-hot-list",
        "xueqiu_rank": "api/v1/market/data/xueqiu-rank",
        "tdx_board_members": "api/v1/market/data/tdx-board-members",
        "stock_signal_latest_snapshot": "api/v3/market/data/stock-signal-latest-snapshot",
        "ths_stock_daily_flow": "api/v1/market/data/ths-stock-daily-flow",
        "ths_concept_daily_flow": "api/v1/market/data/ths-concept-daily-flow",
        "ths_industry_daily_flow": "api/v1/market/data/ths-industry-daily-flow",
        "eastmoney_etf_flow": "api/v1/market/data/eastmoney-etf-flow",
        "stock_candlesticks_daily": "api/v1/market/data/stock-candlesticks-daily",
        "ths_board_constituents": "api/v1/market/data/ths-board-constituents",
        "a50_history_minute_kline": "api/v2/market/data/a50-history-minute-kline",
        "options_daily": "options/daily-kline",
        "options_greeks": "options/greeks",
        "options_member_volume_position_rankings": "options/member-volume-position-rankings",
        "us_lastprice_all": "api/v1/market/data/us-lastprice/all",
        "us_lastprice_batch": "api/v1/market/data/us-lastprice/batch",
    }

    assert {name: ENDPOINTS[name].path for name in expected_paths} == expected_paths


def test_usdark_symbols_forwards_filters_and_extracts_paginated_items():
    items = [{"symbol": "AAOI", "market": "EQUITY", "has_data": True}]
    payload = {
        "code": 200,
        "message": "success",
        "data": {
            "page": 1,
            "page_size": 5,
            "total_pages": 1,
            "total_items": 1,
            "items": items,
        },
    }
    session = FakeSession([FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    rows = client.usdark_symbols(
        page=1,
        page_size=5,
        market="EQUITY",
        q="AA",
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/usdark/symbols"
    assert session.calls[0]["params"] == {
        "market": "EQUITY",
        "q": "AA",
        "page": 1,
        "page_size": 5,
    }
    assert rows == items


def test_usdark_symbols_enforces_200_row_page_size_cap():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.usdark_symbols(page_size=201)


def test_usdark_stock_intraday_forwards_query_and_extracts_points():
    points = [{"symbol": "AAPL", "ts_ms": 1796543220000, "price": 346.04}]
    session = FakeSession([
        FakeResponse(payload={"code": 200, "message": "success", "data": points}),
    ])
    client = FtshareClient(session=session)

    rows = client.usdark_stock_intraday(
        symbol="AAPL",
        range="Today",
        days=1,
        ts_ms=1796543220000,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v4/market/data/usdark/stock-intraday"
    assert session.calls[0]["params"] == {
        "symbol": "AAPL",
        "range": "Today",
        "days": 1,
        "ts_ms": 1796543220000,
    }
    assert rows == points


def test_usdark_stock_candlesticks_forwards_query_and_extracts_daily_candles():
    candles = [{
        "symbol": "AAPL",
        "open": "346.96",
        "close": "346",
        "ts_millis_open": 1796486400000,
        "ts_millis": 1796572799999,
    }]
    session = FakeSession([
        FakeResponse(payload={"code": 200, "message": "success", "data": candles}),
    ])
    client = FtshareClient(session=session)

    rows = client.usdark_stock_candlesticks(
        symbol="AAPL",
        interval_unit="day",
        until_ts_millis=1796572800000,
        since_ts_millis=1796400000000,
        adjust_kind="none",
        limit=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/usdark/stock-candlesticks"
    assert session.calls[0]["params"] == {
        "symbol": "AAPL",
        "interval_unit": "day",
        "until_ts_millis": 1796572800000,
        "since_ts_millis": 1796400000000,
        "adjust_kind": "none",
        "limit": 5,
    }
    assert rows == candles


def test_usdark_stock_minutes_forwards_query_and_preserves_grouped_items():
    groups = [{
        "symbol": "AAPL",
        "name_cn": "苹果",
        "total": 1,
        "items": [{
            "open": "346",
            "high": "346",
            "low": "346",
            "close": "346",
            "ts_millis_open": 1796543520000,
            "ts_millis": 1796543579999,
            "turnover": "20.76",
            "volume": 0.06,
        }],
    }]
    session = FakeSession([
        FakeResponse(payload={"code": 200, "message": "success", "data": groups}),
    ])
    client = FtshareClient(session=session)

    rows = client.usdark_stock_minutes(
        symbol="AAPL",
        since_ts_millis=1796486400000,
        until_ts_millis=1796572800000,
        interval_value=1,
        adjust_kind="none",
        limit=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/usdark/stock_minutes"
    assert session.calls[0]["params"] == {
        "symbol": "AAPL",
        "since_ts_millis": 1796486400000,
        "until_ts_millis": 1796572800000,
        "interval_value": 1,
        "adjust_kind": "none",
        "limit": 5,
    }
    assert rows == groups
    assert rows[0]["items"] == groups[0]["items"]


def test_new_batch_endpoints_forward_symbols_as_comma_separated_string():
    cases = [
        (
            "stock_candlesticks_batch",
            ["600519.SH", "000001.SZ"],
            "600519.SH,000001.SZ",
            {
                "interval_unit": "day",
                "adjust_kind": "forward",
                "since_ts_millis": 1784048400000,
                "until_ts_millis": 1784050200000,
                "limit": 5,
            },
        ),
        (
            "etf_candlesticks_batch",
            ["510300.SH", "159915.SZ"],
            "510300.SH,159915.SZ",
            {
                "interval_unit": "day",
                "adjust_kind": "forward",
                "since_ts_millis": 1784048400000,
                "until_ts_millis": 1784050200000,
                "limit": 5,
            },
        ),
        (
            "index_candlesticks_batch",
            ["000300.SH", "000905.SH"],
            "000300.SH,000905.SH",
            {
                "interval_unit": "day",
                "adjust_kind": "forward",
                "since_ts_millis": 1784048400000,
                "until_ts_millis": 1784050200000,
                "limit": 5,
            },
        ),
        (
            "stock_minutes_batch",
            ["600519.SH", "000001.SZ"],
            "600519.SH,000001.SZ",
            {
                "interval_value": 1,
                "adjust_kind": "none",
                "since_ts_millis": 1784048400000,
                "until_ts_millis": 1784050200000,
                "limit": 5,
            },
        ),
        (
            "etf_minutes_batch",
            ["510300.SH", "159915.SZ"],
            "510300.SH,159915.SZ",
            {
                "interval_value": 1,
                "adjust_kind": "none",
                "since_ts_millis": 1784048400000,
                "until_ts_millis": 1784050200000,
                "limit": 5,
            },
        ),
        (
            "index_minutes_batch",
            ["000300.SH", "000905.SH"],
            "000300.SH,000905.SH",
            {
                "interval_value": 1,
                "since_ts_millis": 1784048400000,
                "until_ts_millis": 1784050200000,
                "limit": 5,
            },
        ),
        (
            "futures_minutes_realtime",
            ["A2609.DCE", "CU2609.SHF"],
            "A2609.DCE,CU2609.SHF",
            {},
        ),
    ]

    for method_name, symbols, expected_symbols, kwargs in cases:
        session = FakeSession([FakeResponse(payload=[])])
        client = FtshareClient(session=session)

        getattr(client, method_name)(symbols=symbols, as_dataframe=False, **kwargs)

        assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS[method_name].path
        assert session.calls[0]["params"] == {"symbols": expected_symbols, **kwargs}

    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.stock_candlesticks_batch(symbols='["600519.SH"]', interval_unit="day", since_ts_millis=1784048400000, until_ts_millis=1784050200000, as_dataframe=False)

    assert session.calls[0]["params"]["symbols"] == '["600519.SH"]'


def test_eastmoney_etf_flow_allows_page_size_up_to_1000():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.eastmoney_etf_flow(page=1, page_size=1000, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/eastmoney-etf-flow"
    assert session.calls[0]["params"] == {"page": 1, "page_size": 1000}

    with pytest.raises(ValueError, match="page_size must be between 1 and 1000"):
        client.eastmoney_etf_flow(page_size=1001)


def test_stock_minute_seal_forwards_documented_parameters():
    session = FakeSession([
        FakeResponse(payload={"code": 200, "message": "success", "data": []}),
        FakeResponse(payload={"code": 200, "message": "success", "data": []}),
    ])
    client = FtshareClient(session=session)

    client.stock_minute_seal(trade_date="20260923", symbol="600825.SH", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/stock-minute-seal"
    assert session.calls[0]["params"] == {"trade_date": "20260923", "symbol": "600825.SH"}

    client.stock_minute_seal(trade_date="20260923", as_dataframe=False)

    assert session.calls[1]["params"] == {"trade_date": "20260923"}


def test_stock_description_uses_paginated_route_and_filters():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "600000.SH"}]))])
    client = FtshareClient(session=session)

    rows = client.stock_description(
        symbol_id="600000.SH",
        page=1,
        page_size=1,
        as_dataframe=False,
    )

    assert rows == [{"symbol": "600000.SH"}]
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/stock-description"
    assert session.calls[0]["params"] == {
        "symbol_id": "600000.SH",
        "page": 1,
        "page_size": 1,
    }


def test_stock_description_rejects_page_size_above_200():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.stock_description(page_size=201)



    session = FakeSession([FakeResponse(payload=paginated_records([]))] * 2)
    client = FtshareClient(session=session)

    client.eastmoney_all_board_daily_kline(page_size=200)
    client.stk_ah_comparison(page_size=1000)

    assert session.calls[0]["params"] == {"page_size": 200}
    assert session.calls[1]["params"] == {"page_size": 1000}

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.eastmoney_all_board_daily_kline(page_size=201)
    with pytest.raises(ValueError, match="page_size must be between 1 and 1000"):
        client.stk_ah_comparison(page_size=1001)


@pytest.mark.parametrize(
    ("method_name", "kwargs"),
    [
        ("stock_unlock", {"stock_code": "000001"}),
        ("yzxdr_detail", {"year": 2026, "quarter": 2}),
        ("futures_minutes", {"symbol": "A2605.DCE", "interval": "1min", "limit": 5}),
        ("futures_kline", {"symbol": "A2605.DCE", "interval": "daily", "limit": 5}),
        ("company_list", {}),
        ("wallstreetcn_financial_calendar", {"start_date": "2026-05-01", "end_date": "2026-05-07"}),
        ("stk_limit", {}),
        ("stk_premarket", {}),
        ("baidu_financial_calendar", {"start_date": "2026-05-01", "end_date": "2026-05-07"}),
        ("stock_capital_flows", {}),
        ("stock_ggmx_sell_ranking", {}),
        ("stock_ggmx_buy_ranking", {}),
        ("pledge_summary", {}),
        ("index_weight_summary", {"index_code": "000300"}),
    ],
)
def test_endpoint_methods_map_to_expected_paths(method_name, kwargs):
    session = FakeSession([FakeResponse(payload={"code": 0, "message": "success", "data": {"records": []}})])
    client = FtshareClient(session=session)

    getattr(client, method_name)(**kwargs)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS[method_name].path


def test_all_documented_endpoints_are_available_as_client_methods():
    client = FtshareClient(session=FakeSession([]))
    assert len(ENDPOINTS) >= 190

    missing = [
        name
        for name, endpoint in ENDPOINTS.items()
        if endpoint.original_api and not hasattr(client, name)
    ]

    assert missing == []


def test_removed_requested_endpoints_are_not_exposed():
    for name in ("hk_stock_info_all", "risk_warning_stock_quotes"):
        assert name not in ENDPOINTS
        assert not hasattr(FtshareClient, name)


def test_new_paginated_endpoints_forward_parameters():
    session = FakeSession([FakeResponse(payload=paginated_records([]))] * 4)
    client = FtshareClient(session=session)

    client.stock_signal_latest_snapshot(signal_type="new_high_60d", page=2, page_size=5)
    client.ths_stock_daily_flow(start_date="20260805", end_date="20260805", code="600000", page=1, page_size=1000)
    client.ths_concept_daily_flow(start_date="20260805", end_date="20260805", board_name="机器人概念", page=1, page_size=1000)
    client.ths_industry_daily_flow(start_date="20260805", end_date="20260805", board_name="证券", page=1, page_size=1000)

    assert session.calls[0]["params"] == {"signal_type": "new_high_60d", "page": 2, "page_size": 5}
    assert session.calls[1]["params"] == {"start_date": "20260805", "end_date": "20260805", "code": "600000", "page": 1, "page_size": 1000}
    assert session.calls[2]["params"] == {"start_date": "20260805", "end_date": "20260805", "board_name": "机器人概念", "page": 1, "page_size": 1000}
    assert session.calls[3]["params"] == {"start_date": "20260805", "end_date": "20260805", "board_name": "证券", "page": 1, "page_size": 1000}


def test_news_reaction_snapshot_forwards_filters_and_extracts_records():
    records = [{"trade_date": "20260819", "symbol": "600519.SH", "lookback_hours": 48}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    frame = client.news_reaction_snapshot(
        symbol="600519.SH",
        start_date="20260818",
        end_date="20260828",
        lookback_hours=48,
        page=1,
        page_size=5,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["news_reaction_snapshot"].path
    assert "json" not in session.calls[0]
    assert session.calls[0]["params"] == {
        "symbol": "600519.SH",
        "start_date": "20260818",
        "end_date": "20260828",
        "lookback_hours": 48,
        "page": 1,
        "page_size": 5,
    }
    assert list(frame.columns) == ["trade_date", "symbol", "lookback_hours"]

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.news_reaction_snapshot(symbol="600519.SH", start_date="20260818", end_date="20260828", page_size=201)


def test_eastmoney_sector_flow_forwards_board_parameters():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.eastmoney_sector_flow(board_code="BK0488", board_type="industry", board_level=2, page=1, page_size=5)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["eastmoney_sector_flow"].path
    assert session.calls[0]["params"] == {"board_code": "BK0488", "board_type": "industry", "board_level": 2, "page": 1, "page_size": 5}


def test_margin_trading_details_forwards_range_query():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "600000.SH"}]))])
    client = FtshareClient(session=session)

    rows = client.margin_trading_details(start_date="20260601", end_date="20260623", stock="600000.SH", page=1, page_size=5, as_dataframe=False)

    assert rows == [{"symbol": "600000.SH"}]
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["margin_trading_details"].path
    assert session.calls[0]["params"] == {"start_date": "20260601", "end_date": "20260623", "stock": "600000.SH", "page": 1, "page_size": 5}

    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "000001.SZ"}]))])
    client = FtshareClient(session=session)

    rows = client.margin_trading_details(date="20260717", as_dataframe=False)

    assert rows == [{"symbol": "000001.SZ"}]
    assert session.calls[0]["params"] == {"date": "20260717"}


def test_new_etf_document_endpoints_forward_documented_parameters():
    cases = [
        (
            "etf_pcf_infos",
            {"symbol": "510300.SH", "trade_date": "20260909", "page": 1, "page_size": 5},
            {"symbol": "510300.SH", "trade_date": "20260909", "page": 1, "page_size": 5},
        ),
        (
            "etf_share",
            {"etf_code": "510300", "stati_perd": "日", "page": 1, "page_size": 5},
            {"etf_code": "510300", "stati_perd": "日", "page": 1, "page_size": 5},
        ),
        (
            "etf_net_value",
            {"etf_code": "510300", "nav_date": 20260909, "page": 1, "page_size": 5},
            {"etf_code": "510300", "nav_date": 20260909, "page": 1, "page_size": 5},
        ),
        (
            "etf_announcements",
            {"etf_code": "159915", "page": 1, "page_size": 5},
            {"etf_code": "159915", "page": 1, "page_size": 5},
        ),
        (
            "etf_component_details",
            {"symbol": "510300.SH", "trade_date": 20260908},
            {"symbol": "510300.SH", "trade_date": 20260908},
        ),
    ]

    for method_name, kwargs, expected_params in cases:
        session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"records": [], "pages": 1}})])
        client = FtshareClient(session=session)

        getattr(client, method_name)(as_dataframe=False, **kwargs)

        assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS[method_name].path
        assert session.calls[0]["params"] == expected_params


ANNOUNCEMENT_HASH = "3e179549deb8bbc62c60375080aaaea10913f3ad7eee88aa31bfb2a5a7befccb"


def test_etf_announcements_download_writes_pdf_and_returns_path(tmp_path):
    pdf = b"%PDF-1.4 fake announcement body"
    session = FakeSession([FakeResponse(payload={}, content=pdf)])
    client = FtshareClient(session=session)

    saved = client.etf_announcements_download(ANNOUNCEMENT_HASH, save_dir=tmp_path)

    expected = tmp_path / f"{ANNOUNCEMENT_HASH}.pdf"
    assert saved == str(expected)
    assert expected.read_bytes() == pdf
    assert session.calls[0]["url"] == (
        "https://ftai.chat/ftshare-gateway/api/v2/market/data/announcements/etf-announcements/" + ANNOUNCEMENT_HASH
    )
    assert session.calls[0]["params"] is None


def test_stock_announcements_download_creates_missing_directory(tmp_path):
    pdf = b"%PDF-1.7 fake announcement body"
    session = FakeSession([FakeResponse(payload={}, content=pdf)])
    client = FtshareClient(session=session)
    save_dir = tmp_path / "announcements" / "2026"

    saved = client.stock_announcements_download(ANNOUNCEMENT_HASH, save_dir=save_dir)

    assert saved == str(save_dir / f"{ANNOUNCEMENT_HASH}.pdf")
    assert (save_dir / f"{ANNOUNCEMENT_HASH}.pdf").read_bytes() == pdf
    assert session.calls[0]["url"] == (
        "https://ftai.chat/ftshare-gateway/api/v2/market/data/announcements/stock-announcements/" + ANNOUNCEMENT_HASH
    )


def test_announcements_download_returns_empty_path_for_empty_body(tmp_path):
    session = FakeSession([FakeResponse(payload={}, content=b"")])
    client = FtshareClient(session=session)

    assert client.etf_announcements_download(ANNOUNCEMENT_HASH, save_dir=tmp_path) == ""
    assert list(tmp_path.iterdir()) == []


def test_announcements_download_raises_on_http_error(tmp_path):
    session = FakeSession([FakeResponse(status_code=500, text='{"code":500,"message":"boom"}')])
    client = FtshareClient(session=session)

    with pytest.raises(FtshareHTTPError):
        client.stock_announcements_download(ANNOUNCEMENT_HASH, save_dir=tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_etf_share_and_net_value_reject_page_size_above_200():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.etf_share(etf_code="510300", page_size=201)
    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.etf_net_value(etf_code="510300", page_size=201)


def test_realtime_kline_methods_serialize_symbols_list_to_csv():
    realtime_payload = {"code": 200, "message": "success", "data": [{"symbol": "600519.SH", "items": [], "total": 0}]}
    methods = [
        "stock_realtime_day_kline",
        "stock_realtime_minute_kline",
        "etf_realtime_day_kline",
        "etf_realtime_minute_kline",
        "index_realtime_day_kline",
        "index_realtime_minute_kline",
    ]

    for method_name in methods:
        session = FakeSession([FakeResponse(payload=realtime_payload)])
        client = FtshareClient(session=session)

        getattr(client, method_name)(symbols=["600519.SH", "000001.SZ"], as_dataframe=False)

        assert session.calls[0]["params"] == {"symbols": "600519.SH,000001.SZ"}

    session = FakeSession([FakeResponse(payload=realtime_payload)])
    client = FtshareClient(session=session)

    client.stock_realtime_day_kline(symbols='["600519.SH"]', as_dataframe=False)

    assert session.calls[0]["params"] == {"symbols": '["600519.SH"]'}


def test_abnormal_trading_methods_accept_documented_500_row_page_size():
    client = FtshareClient(session=FakeSession([]))

    for method_name in ("abnormal_trading_details", "abnormal_trading_overview"):
        with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
            getattr(client, method_name)(page_size=501)


def test_ashare_news_sentiment_factors_forwards_date_and_date_range():
    records = [{"prediction_date": "20261113", "trade_code": "600000.SH", "sentiment_index": 1, "confidence": 1}]
    session = FakeSession([FakeResponse(payload=paginated_records(records)), FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    rows = client.ashare_news_sentiment_factors(
        trade_code="600000.SH",
        date="20261117",
        page=1,
        page_size=5,
        as_dataframe=False,
    )
    client.ashare_news_sentiment_factors(
        trade_code="600000.SH",
        start_date="20261112",
        end_date="20261113",
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["ashare_news_sentiment_factors"].path
    assert session.calls[0]["params"] == {"trade_code": "600000.SH", "date": "20261117", "page": 1, "page_size": 5}
    assert rows == records
    assert session.calls[1]["params"] == {"trade_code": "600000.SH", "start_date": "20261112", "end_date": "20261113"}


def test_ashare_news_sentiment_factors_keeps_legacy_positional_date_and_pagination():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.ashare_news_sentiment_factors("600000.SH", "20261112", "20261113", 1, 5, as_dataframe=False)

    assert session.calls[0]["params"] == {
        "trade_code": "600000.SH",
        "start_date": "20261112",
        "end_date": "20261113",
        "page": 1,
        "page_size": 5,
    }


def test_ashare_rating_factor_snapshot_paginates_with_documented_500_cap():
    records = [{"trade_code": "600000.SH", "snapshot_date": "20261117", "related_securities": []}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.ashare_rating_factor_snapshot(
        date="20261117",
        top_k=5,
        page=2,
        page_size=500,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["ashare_rating_factor_snapshot"].path
    assert session.calls[0]["params"] == {"date": "20261117", "top_k": 5, "page": 2, "page_size": 500}
    assert rows == records
    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.ashare_rating_factor_snapshot(page_size=501)


def test_futures_kline_batch_and_realtime_day_kline_forward_symbols_list():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.futures_kline_batch(
        symbols=["A2611.DCE", "M2611.DCE"],
        interval="daily",
        start=1790784000000,
        end=1791647999000,
        limit=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/futures/kline/batch"
    assert session.calls[0]["params"] == {
        "symbols": "A2611.DCE,M2611.DCE",
        "interval": "daily",
        "start": 1790784000000,
        "end": 1791647999000,
        "limit": 5,
    }

    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.futures_realtime_day_kline(symbols=["A2611.DCE", "CU2611.SHF"], as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v4/market/data/futures-realtime-day-kline"
    assert session.calls[0]["params"] == {"symbols": "A2611.DCE,CU2611.SHF"}


def test_futures_minutes_forwards_symbols_for_batch_queries():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.futures_minutes(
        symbols=["A2611.DCE", "CU2611.SHF"],
        interval="5min",
        start=1791475200000,
        end=1791647999000,
        limit=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/futures_minutes"
    assert session.calls[0]["params"] == {
        "symbols": "A2611.DCE,CU2611.SHF",
        "interval": "5min",
        "start": 1791475200000,
        "end": 1791647999000,
        "limit": 5,
    }


def test_etf_pcf_infos_unwraps_bare_object_data():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"symbol": "510300.SH", "trade_date": 20260909, "creation_redemption_unit": 900000}})])
    client = FtshareClient(session=session)

    result = client.etf_pcf_infos(symbol="510300.SH", trade_date="20260909", as_dataframe=False)

    assert result == {"symbol": "510300.SH", "trade_date": 20260909, "creation_redemption_unit": 900000}


def test_etf_pcf_infos_bare_object_dataframe_is_single_row():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"symbol": "510300.SH", "trade_date": 20260909, "creation_redemption_unit": 900000}})])
    client = FtshareClient(session=session)

    frame = client.etf_pcf_infos(symbol="510300.SH", trade_date="20260909")

    assert isinstance(frame, pd.DataFrame)
    assert len(frame) == 1
    assert frame.loc[0, "symbol"] == "510300.SH"
    assert frame.loc[0, "creation_redemption_unit"] == 900000


def test_etf_pcf_infos_keeps_records_shape_and_envelope_passthrough():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "510300.SH"}]))])
    client = FtshareClient(session=session)

    rows = client.etf_pcf_infos(symbol="510300.SH", start_date="20260901", end_date="20260909", as_dataframe=False)

    assert rows == [{"symbol": "510300.SH"}]

    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"symbol": "510300.SH", "trade_date": 20260909}})])
    client = FtshareClient(session=session)

    result = client.get(ENDPOINTS["etf_pcf_infos"].path, raw=False, as_dataframe=False)

    assert result == {"code": 200, "message": "success", "data": {"symbol": "510300.SH", "trade_date": 20260909}}


def test_new_flow_endpoints_reject_page_size_above_1000():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 1000"):
        client.ths_stock_daily_flow(page_size=1001)


def test_generated_method_docstring_includes_parameter_metadata():
    doc = FtshareClient.baidu_financial_calendar.__doc__ or ""

    assert "Endpoint: ``api/v1/market/data/finance/financial-calendar/baidu``" in doc
    assert "start_date: 起始日期 (type: string; required: Y)." in doc
    assert "category: 筛选大类" in doc
    assert "page_size: Rows per page." in doc


def test_http_error():
    session = FakeSession([FakeResponse(status_code=500, text="server error")])
    client = FtshareClient(session=session)

    with pytest.raises(FtshareHTTPError):
        client.stk_limit()


def test_decode_error():
    session = FakeSession([FakeResponse(text="<html>", json_error=True)])
    client = FtshareClient(session=session)

    with pytest.raises(FtshareDecodeError):
        client.stk_limit()


def test_api_error():
    session = FakeSession([FakeResponse(payload={"code": 1001, "message": "bad request"})])
    client = FtshareClient(session=session)

    with pytest.raises(FtshareAPIError):
        client.stk_limit()


def test_search_uses_public_path_without_trailing_slash_and_q_param():
    session = FakeSession([FakeResponse(payload=[{"symbol": "600519.SH"}])])
    client = FtshareClient(session=session)

    rows = client.search(query="maotai", limit=1, as_dataframe=False)

    assert rows == [{"symbol": "600519.SH"}]
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/security/search/"
    assert session.calls[0]["params"] == {"q": "maotai", "limit": 1}


def test_stock_market_list_families_format_board_path_parameters():
    cases = [
        (
            "stock_daec_stocks",
            {"board": "all", "page": 1, "page_size": 5, "filter": "close > 10", "order_by": "change_rate desc"},
            "api/v1/market/data/daec/stocks/all",
            {"filter": "close > 10", "order_by": "change_rate desc", "page": 1, "page_size": 5},
        ),
        (
            "stock_realtime_list",
            {"board": "chi-next", "page": 1, "page_size": 5},
            "api/v1/market/data/stock-list/chi-next",
            {"page": 1, "page_size": 5},
        ),
    ]

    for method_name, kwargs, path, expected_params in cases:
        session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
        client = FtshareClient(session=session)

        getattr(client, method_name)(**kwargs)

        assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + path
        assert session.calls[0]["params"] == expected_params


@pytest.mark.parametrize("board", ["star", "chi-next", "new"])
def test_stock_realtime_list_accepts_each_fixed_board(board):
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.stock_realtime_list(board=board, as_dataframe=False)

    assert session.calls[0]["url"] == f"https://ftai.chat/ftshare-gateway/api/v1/market/data/stock-list/{board}"


@pytest.mark.parametrize("board", [None, "", "all", "xshg", "STAR"])
def test_stock_realtime_list_rejects_unknown_boards_before_request(board):
    session = FakeSession([])
    client = FtshareClient(session=session)

    with pytest.raises(ValueError, match="board must be one of"):
        client.stock_realtime_list(board=board, as_dataframe=False)

    assert session.calls == []



def test_endpoint_default_returns_dataframe_from_records():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "000001.SZ"}]))])
    client = FtshareClient(session=session)

    df = client.stk_limit()

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"symbol": "000001.SZ"}]


def test_endpoint_default_returns_dataframe_from_items():
    session = FakeSession(
        [
            FakeResponse(
                payload={
                    "items": [{"symbol": "000001.SZ"}],
                    "total_pages": 1,
                    "total_items": 1,
                }
            )
        ]
    )
    client = FtshareClient(session=session)

    df = client.stk_limit()

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"symbol": "000001.SZ"}]


def test_endpoint_as_dataframe_false_returns_rows():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "000001.SZ"}]))])
    client = FtshareClient(session=session)

    rows = client.stk_limit(as_dataframe=False)

    assert rows == [{"symbol": "000001.SZ"}]


def test_endpoint_raw_true_returns_full_payload():
    payload = paginated_records([{"symbol": "000001.SZ"}])
    session = FakeSession([FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    assert client.stk_limit(raw=True) == payload


def test_fields_extract_and_filter_tabular_data():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "000001.SZ", "up_limit": "11.55"}]))])
    client = FtshareClient(session=session)

    df = client.stk_limit(fields=["symbol"])

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"symbol": "000001.SZ"}]


def test_limit_sets_total_rows_and_uses_page_size_for_first_page():
    session = FakeSession([FakeResponse(payload=paginated_records([{"id": 1}]))])
    client = FtshareClient(session=session)

    df = client.baidu_financial_calendar(
        start_date="2026-05-01",
        end_date="2026-05-02",
        limit=5,
    )

    assert isinstance(df, pd.DataFrame)
    assert session.calls[0]["params"] == {
        "start_date": "2026-05-01",
        "end_date": "2026-05-02",
        "page": 1,
        "page_size": 5,
    }


def test_limit_caps_requested_page_size_when_smaller():
    session = FakeSession([FakeResponse(payload=paginated_records([{"id": 1}]))])
    client = FtshareClient(session=session)

    client.baidu_financial_calendar(
        start_date="2026-05-01",
        end_date="2026-05-02",
        limit=5,
        page_size=10,
    )

    assert session.calls[0]["params"]["page_size"] == 5


def test_limit_above_single_page_fetches_multiple_pages():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"id": i} for i in range(1, 201)], page=1, pages=2)),
            FakeResponse(payload=paginated_records([{"id": i} for i in range(201, 301)], page=2, pages=2)),
        ]
    )
    client = FtshareClient(session=session)

    df = client.baidu_financial_calendar(
        start_date="2026-05-01",
        end_date="2026-05-02",
        limit=300,
    )

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 300
    assert session.calls[0]["params"]["page"] == 1
    assert session.calls[0]["params"]["page_size"] == 200
    assert session.calls[1]["params"]["page"] == 2
    assert session.calls[1]["params"]["page_size"] == 200


def test_limit_does_not_duplicate_rows_across_pages():
    rows = [{"id": i} for i in range(1, 1001)]
    session = OffsetPagingSession(rows, pages=5)
    client = FtshareClient(session=session)

    df = client.baidu_financial_calendar(start_date="2026-05-01", end_date="2026-05-02", limit=250)

    assert list(df["id"]) == list(range(1, 251))
    assert session.calls[0]["params"]["page_size"] == 200
    assert session.calls[1]["params"]["page_size"] == 200
    assert len(session.calls) == 2


def test_limit_trims_raw_page_payloads():
    rows = [{"id": i} for i in range(1, 1001)]
    session = OffsetPagingSession(rows, pages=5)
    client = FtshareClient(session=session)

    payloads = client.baidu_financial_calendar(
        start_date="2026-05-01",
        end_date="2026-05-02",
        limit=250,
        raw=True,
    )

    assert len(payloads) == 2
    assert [row["id"] for row in payloads[0]["data"]["records"]] == list(range(1, 201))
    assert [row["id"] for row in payloads[1]["data"]["records"]] == list(range(201, 251))


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"page": 0}, "page must be >= 1"),
        ({"limit": 0}, "limit must be >= 1"),
        ({"page_size": 201}, "page_size must be between 1 and 200"),
        ({"all_pages": True, "max_pages": 0}, "max_pages must be >= 1"),
    ],
)
def test_paginated_endpoint_validates_pagination_controls(kwargs, message):
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match=message):
        client.baidu_financial_calendar(
            start_date="2026-05-01",
            end_date="2026-05-02",
            **kwargs,
        )


def test_stk_limit_uses_500_as_default_request_page_size():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"id": i} for i in range(1, 501)], page=1, pages=2)),
            FakeResponse(payload=paginated_records([{"id": 501}], page=2, pages=2)),
        ]
    )
    client = FtshareClient(session=session)

    df = client.stk_limit(limit=501)

    assert isinstance(df, pd.DataFrame)
    assert len(df) == 501
    assert session.calls[0]["params"]["page_size"] == 500
    assert session.calls[1]["params"]["page_size"] == 500


def test_stk_limit_allows_500_page_size():
    session = FakeSession([FakeResponse(payload=paginated_records([{"id": 1}]))])
    client = FtshareClient(session=session)

    client.stk_limit(page_size=500)

    assert session.calls[0]["params"]["page_size"] == 500


def test_stk_limit_rejects_page_size_above_500():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.stk_limit(page_size=501)


def test_all_pages_combines_paginated_endpoint_rows():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"id": 1}, {"id": 2}], page=1, pages=2)),
            FakeResponse(payload=paginated_records([{"id": 3}], page=2, pages=2)),
        ]
    )
    client = FtshareClient(session=session)

    df = client.baidu_financial_calendar(
        start_date="2026-05-01",
        end_date="2026-05-02",
        page_size=2,
        all_pages=True,
    )

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert session.calls[0]["params"]["page"] == 1
    assert session.calls[0]["params"]["page_size"] == 2
    assert session.calls[1]["params"]["page"] == 2
    assert session.calls[1]["params"]["page_size"] == 2


def test_shibor_daily_combines_all_pages():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"id": 1}, {"id": 2}], page=1, pages=2)),
            FakeResponse(payload=paginated_records([{"id": 3}], page=2, pages=2)),
        ]
    )
    client = FtshareClient(session=session)

    df = client.shibor_daily(start_date="2026-05-01", end_date="2026-05-02", page_size=2, all_pages=True)

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert session.calls[0]["params"]["page"] == 1
    assert session.calls[1]["params"]["page"] == 2


def test_documented_page_size_cap_is_accepted_and_enforced():
    session = FakeSession([FakeResponse(payload=paginated_records([{"id": 1}]))])
    client = FtshareClient(session=session)

    client.fut_settle(futures_code="A2609", trade_date="20260717", page_size=4000)

    assert session.calls[0]["params"]["page_size"] == 4000

    with pytest.raises(ValueError, match="page_size must be between 1 and 4000"):
        FtshareClient(session=FakeSession([])).fut_settle(page_size=4001)


def test_all_pages_raw_true_returns_page_payloads():
    first = paginated_records([{"id": 1}], page=1, pages=2)
    second = paginated_records([{"id": 2}], page=2, pages=2)
    session = FakeSession([FakeResponse(payload=first), FakeResponse(payload=second)])
    client = FtshareClient(session=session)

    payloads = client.baidu_financial_calendar(
        start_date="2026-05-01",
        end_date="2026-05-02",
        page_size=1,
        all_pages=True,
        raw=True,
    )

    assert payloads == [first, second]


def test_fetch_all_combines_pages():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"id": 1}, {"id": 2}], page=1, pages=2)),
            FakeResponse(payload=paginated_records([{"id": 3}], page=2, pages=2)),
        ]
    )
    client = FtshareClient(session=session)

    df = client.fetch_all("baidu_financial_calendar", start_date="2026-05-01", end_date="2026-05-02", page_size=2)

    assert isinstance(df, pd.DataFrame)
    assert df.to_dict("records") == [{"id": 1}, {"id": 2}, {"id": 3}]
    assert session.calls[0]["params"]["page"] == 1
    assert session.calls[1]["params"]["page"] == 2


def test_fetch_all_as_dataframe_false_returns_rows():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"id": 1}, {"id": 2}], page=1, pages=2)),
            FakeResponse(payload=paginated_records([{"id": 3}], page=2, pages=2)),
        ]
    )
    client = FtshareClient(session=session)

    rows = client.fetch_all(
        "baidu_financial_calendar",
        start_date="2026-05-01",
        end_date="2026-05-02",
        page_size=2,
        as_dataframe=False,
    )

    assert rows == [{"id": 1}, {"id": 2}, {"id": 3}]


def test_as_dataframe_true_returns_dataframe():
    session = FakeSession([FakeResponse(payload=paginated_records([{"symbol": "000001.SZ"}]))])
    client = FtshareClient(session=session)

    df = client.stk_limit(as_dataframe=True)

    assert list(df.columns) == ["symbol"]
    assert df.iloc[0]["symbol"] == "000001.SZ"


def test_get_query_booleans_are_lowercase_strings():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.get("api/v1/market/data/demo", enabled=True, disabled=False, as_dataframe=False)

    assert session.calls[0]["params"] == {"enabled": "true", "disabled": "false"}


def test_etf_candlesticks_uses_get_query_params():
    session = FakeSession([FakeResponse(payload=[{"close": "4.5"}])])
    client = FtshareClient(session=session)

    client.etf_candlesticks(
        symbol="510300.XSHG",
        interval_unit="Day",
        until_ts_millis=1756791000000,
        limit=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/etf-candlesticks"
    assert session.calls[0]["params"] == {
        "symbol": "510300.XSHG",
        "interval_unit": "Day",
        "until_ts_millis": 1756791000000,
        "limit": 5,
    }


def test_convertible_bond_candlesticks_uses_get_query_params():
    session = FakeSession([FakeResponse(payload=[{"close": "200"}])])
    client = FtshareClient(session=session)

    client.convertible_bond_candlesticks(
        symbol="113027.XSHG",
        interval_unit="Day",
        until_ts_millis=1756791000000,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/convertible-bond-candlesticks"
    assert session.calls[0]["params"] == {
        "symbol": "113027.XSHG",
        "interval_unit": "Day",
        "until_ts_millis": 1756791000000,
    }


def test_convertible_bond_kline_family_forwards_documented_parameters():
    kline = [{"symbol": "113042.SH", "close": "116.8380"}]
    grouped = [{"symbol": "113042.SH", "items": kline, "total": 1}]

    cases = [
        (
            "convertible_bond_candlesticks",
            "api/v1/market/data/convertible-bond-candlesticks",
            kline,
            {"symbol": "113042.SH", "interval_unit": "Day", "since_ts_millis": 1786291200000, "until_ts_millis": 1786377599999, "limit": 1},
        ),
        (
            "convertible_bond_candlesticks_batch",
            "api/v2/market/data/convertible-bond-candlesticks/batch",
            kline,
            {"symbols": "113042.SH,123107.SZ", "interval_unit": "Day", "since_ts_millis": 1786291200000, "until_ts_millis": 1786377599999, "limit": 1},
        ),
        (
            "convertible_bond_minute_candlesticks",
            "api/v2/market/data/convertible-bond-minute-candlesticks",
            kline,
            {"symbol": "113042.SH", "interval_value": 1, "since_ts_millis": 1786291200000, "until_ts_millis": 1786377599999, "limit": 1},
        ),
    ]

    for method_name, path, payload, kwargs in cases:
        session = FakeSession([FakeResponse(payload=payload)])
        client = FtshareClient(session=session)

        getattr(client, method_name)(as_dataframe=False, **kwargs)

        assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + path
        assert session.calls[0]["params"] == kwargs

    session = FakeSession([FakeResponse(payload=grouped)])
    client = FtshareClient(session=session)

    client.convertible_bond_minute_candlesticks(
        symbols=["113042.SH", "123107.SZ"],
        since_ts_millis=1786291200000,
        until_ts_millis=1786377599999,
        as_dataframe=False,
    )

    assert session.calls[0]["params"] == {
        "symbols": "113042.SH,123107.SZ",
        "since_ts_millis": 1786291200000,
        "until_ts_millis": 1786377599999,
    }

    for method_name in ("convertible_bond_realtime_day_kline", "convertible_bond_realtime_minute_kline"):
        session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": grouped})])
        client = FtshareClient(session=session)

        getattr(client, method_name)(symbols=["113042.SH", "123107.SZ"], as_dataframe=False)

        assert session.calls[0]["params"] == {"symbols": "113042.SH,123107.SZ"}


def test_stock_intraday_forwards_range_days_and_ts_ms():
    session = FakeSession([FakeResponse(payload=[{"ts_ms": 1789522200000, "price": 9.19}])] * 2)
    client = FtshareClient(session=session)

    client.stock_intraday(symbol="600000.SH", range="Today", as_dataframe=False)
    client.stock_intraday(symbol="600000.SH", days=3, ts_ms=1789522200000, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v4/market/data/stock-intraday"
    assert session.calls[0]["params"] == {"symbol": "600000.SH", "range": "Today"}
    assert session.calls[1]["params"] == {"symbol": "600000.SH", "days": 3, "ts_ms": 1789522200000}


def test_stock_prospectuses_supports_stock_and_date_modes():
    session = FakeSession(
        [
            FakeResponse(payload=paginated_records([{"stock_code": "600000.SH"}])),
            FakeResponse(payload=paginated_records([{"stock_code": "920002.BJ"}])),
        ]
    )
    client = FtshareClient(session=session)

    client.stock_prospectuses(stock_code="600000.SH", page=1, page_size=500, as_dataframe=False)
    client.stock_prospectuses(start_date="20061114", end_date="20061114", page=1, page_size=500, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/announcements/stock-prospectuses"
    assert session.calls[0]["params"] == {"stock_code": "600000.SH", "page": 1, "page_size": 500}
    assert session.calls[1]["params"] == {"start_date": "20061114", "end_date": "20061114", "page": 1, "page_size": 500}


def test_stock_prospectuses_rejects_page_size_above_documented_maximum():
    session = FakeSession([])
    client = FtshareClient(session=session)

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.stock_prospectuses(stock_code="600000.SH", page_size=501, as_dataframe=False)

    assert session.calls == []


def test_index_candlesticks_uses_get_query_params():
    session = FakeSession([FakeResponse(payload=[{"close": "4500"}])])
    client = FtshareClient(session=session)

    client.index_candlesticks(
        symbol="000300.XSHG",
        interval_unit="Day",
        until_ts_millis=1756791000000,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/index-candlesticks"
    assert session.calls[0]["params"] == {
        "symbol": "000300.XSHG",
        "interval_unit": "Day",
        "until_ts_millis": 1756791000000,
    }


def test_limit_event_timeline_3s_forwards_symbol_and_trade_date():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.limit_event_timeline_3s(symbol="000504.XSHE", trade_date="20260713", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/limit-event-timeline-3s"
    assert session.calls[0]["params"] == {"symbol": "000504.XSHE", "trade_date": "20260713"}


def test_supply_chain_industry_names_calls_route_without_params():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": ["3D打印", "3D打印材料"]})])
    client = FtshareClient(session=session)

    result = client.supply_chain_industry_names(as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v3/market/data/supply-chain/industry-names"
    assert session.calls[0]["params"] == {}
    assert result == ["3D打印", "3D打印材料"]


def test_stock_filter_forwards_symbol_param():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.stock_filter(symbol="600519.SH", page=1, page_size=5, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/stock-list/filter"
    assert session.calls[0]["params"]["symbol"] == "600519.SH"
    assert "board" not in session.calls[0]["params"]
    assert "listing_date_since" not in session.calls[0]["params"]


def test_stock_float_holders_forwards_is_last_paging():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.stock_float_holders(is_last=True, page=1, page_size=5, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/holder/stock-holder-ften"
    assert session.calls[0]["params"]["is_last"] == "true"


def test_stock_share_chg_forwards_is_last_paging():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.stock_share_chg(is_last=True, page=1, page_size=5, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/holder/stock-share-chg"
    assert session.calls[0]["params"]["is_last"] == "true"


def test_stock_share_forwards_date_type_and_full_market_pagination():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.stock_share(date="20261012", date_type="end_date", page=1, page_size=5, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/share/get-stock-share"
    assert session.calls[0]["params"] == {"date": "20261012", "date_type": "end_date", "page": 1, "page_size": 5}


def test_stock_share_rejects_page_size_above_500():
    client = FtshareClient(session=FakeSession([]))

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.stock_share(date="20261012", page_size=501)


def test_stock_factor_unwraps_values_object():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"values": {"stock_code": "000001.SZ", "trade_date": "20261012", "close": 11.73}}})])
    client = FtshareClient(session=session)

    result = client.stock_factor(symbol="000001.SZ", trade_date="20261012", category="quote", as_dataframe=False)

    assert result == {"stock_code": "000001.SZ", "trade_date": "20261012", "close": 11.73}


def test_stock_factor_values_object_dataframe_is_single_row():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"values": {"stock_code": "000001.SZ", "close": 11.73}}})])
    client = FtshareClient(session=session)

    frame = client.stock_factor(symbol="000001.SZ")

    assert isinstance(frame, pd.DataFrame)
    assert len(frame) == 1
    assert frame.loc[0, "stock_code"] == "000001.SZ"
    assert frame.loc[0, "close"] == 11.73


def test_stock_factor_forwards_symbol_date_and_category():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"values": {}}})])
    client = FtshareClient(session=session)

    client.stock_factor(symbol="000001.SZ", trade_date="20261012", category="trend", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/stock-factor"
    assert session.calls[0]["params"] == {"symbol": "000001.SZ", "trade_date": "20261012", "category": "trend"}


def test_stk_code_change_timeline_hits_documented_path_and_extracts_data():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": [{"stock_name": "上海医药", "new_code": "601607", "market": "SH"}]})])
    client = FtshareClient(session=session)

    rows = client.stk_code_change_timeline(as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/stk_code_change_timeline"
    assert session.calls[0]["params"] == {}
    assert rows == [{"stock_name": "上海医药", "new_code": "601607", "market": "SH"}]


def test_ths_industry_constituents_forwards_filters_and_pagination():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.ths_industry_constituents(industry_name="证券", page=1, page_size=1000, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/ths-industry-constituents"
    assert session.calls[0]["params"] == {"industry_name": "证券", "page": 1, "page_size": 1000}


def test_fund_basicinfo_paginated_with_fund_code():
    session = FakeSession([FakeResponse(payload={
        "code": 200,
        "message": "success",
        "data": {"items": [{"fund_code": "110011", "fund_name": "易方达优质精选混合(QDII)"}],
                 "page_num": 1, "page_size": 500, "total": 1, "pages": 1},
    })])
    client = FtshareClient(session=session)

    rows = client.fund_basicinfo(fund_code="110011", page=1, page_size=500, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-basicinfo"
    assert session.calls[0]["params"] == {"fund_code": "110011", "page": 1, "page_size": 500}
    assert rows == [{"fund_code": "110011", "fund_name": "易方达优质精选混合(QDII)"}]


def test_fund_basicinfo_rejects_page_size_over_max():
    session = FakeSession([])
    client = FtshareClient(session=session)

    with pytest.raises(ValueError):
        client.fund_basicinfo(page=1, page_size=501, as_dataframe=False)

    assert session.calls == []


def test_fund_cal_return_forwards_fund_code_and_cal_type():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.fund_cal_return(fund_code="110011", cal_type="1M", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-cal-return"
    assert session.calls[0]["params"] == {"fund_code": "110011", "cal-type": "1M"}


def test_fund_cal_return_extracts_bare_array_data():
    session = FakeSession([FakeResponse(payload={
        "code": 200,
        "message": "success",
        "data": [{"date": 20260522, "return": 0.0}, {"date": 20260525, "return": 0.0016}],
    })])
    client = FtshareClient(session=session)

    df = client.fund_cal_return(fund_code="110011", cal_type="1M")

    assert list(df.columns) == ["date", "return"]
    assert len(df) == 2


def test_fund_share_forwards_paginated_params():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_share(fund_code="000001", stati_perd="日", start_date=20260101, end_date=20260717,
                     page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-share"
    assert session.calls[0]["params"] == {
        "fund_code": "000001",
        "stati_perd": "日",
        "start_date": 20260101,
        "end_date": 20260717,
        "page": 1,
        "page_size": 50,
    }


def test_fund_company_paginated_filter():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_company(fund_company="华夏基金", page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-company"
    assert session.calls[0]["params"]["fund_company"] == "华夏基金"


def test_fund_net_value_performance_interval_params():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_net_value_performance(fund_code="000001", start_date=20260101, end_date=20260717,
                                       page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-net-value-performance"
    assert session.calls[0]["params"]["start_date"] == 20260101


def test_fund_net_value_paginated():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_net_value(fund_code="000001", nav_date=20260717, page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-net-value"
    assert session.calls[0]["params"]["nav_date"] == 20260717


def test_fund_classification_single_object():
    session = FakeSession([FakeResponse(payload={"fund_code": "000001", "fund_name": "华夏成长",
                                                  "classifications": {}})])
    client = FtshareClient(session=session)

    client.fund_classification(fund_code="000001", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-classification"
    assert session.calls[0]["params"]["fund_code"] == "000001"


def test_fund_list_paginated_filter():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_list(fund_type="股票型", page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-list"
    assert session.calls[0]["params"]["fund_type"] == "股票型"


def test_fund_portfolio_paginated():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_portfolio(fund_code="000001", report_date=20260331, page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-portfolio"
    assert session.calls[0]["params"]["report_date"] == 20260331


def test_fund_holder_structure_array_response():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.fund_holder_structure(fund_code="000001", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-holder-structure"
    assert session.calls[0]["params"]["fund_code"] == "000001"


def test_fund_new_found_paginated():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_new_found(start_date=20260101, end_date=20260717, fund_type="混合型",
                          page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-new-found"
    assert session.calls[0]["params"]["fund_type"] == "混合型"


def test_fund_manager_paginated():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_manager(fund_code="000001", is_inoffice="1", page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-manager"
    assert session.calls[0]["params"]["is_inoffice"] == "1"


def test_fund_fee_paginated_filter():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_fee(fund_code="000001", charge_type="日常申购费", client_type="一般",
                    page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-fee"
    assert session.calls[0]["params"]["charge_type"] == "日常申购费"


def test_fund_asset_allocation_paginated():
    session = FakeSession([FakeResponse(payload={"items": [], "total_pages": 0, "total_items": 0})])
    client = FtshareClient(session=session)

    client.fund_asset_allocation(fund_code="000001", report_date=20260331,
                                 page=1, page_size=50, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-asset-allocation"
    assert session.calls[0]["params"]["report_date"] == 20260331


def test_fund_risk_level_array_response():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.fund_risk_level(fund_code="000001", history=True, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/fund/fund-risk-level"
    assert session.calls[0]["params"]["history"] == "true"


def test_fund_index_fund_array_response():
    session = FakeSession([FakeResponse(payload=[])])
    client = FtshareClient(session=session)

    client.fund_index_fund(index_code="000300", scope="etf", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/fund/index-fund"
    assert session.calls[0]["params"] == {"index_code": "000300", "scope": "etf"}


@pytest.mark.parametrize(
    ("method_name", "kwargs", "expected_path", "expected_params"),
    [
        (
            "namechange",
            {"trade_code": "600848.SH", "start_date": "20200101", "end_date": "20241231"},
            "api/v1/market/data/namechange",
            {"trade_code": "600848.SH", "start_date": "20200101", "end_date": "20241231"},
        ),
        (
            "stk_managers",
            {"trade_code": "600848.SH,000001.SZ", "begin_date": "20200101", "end_date": "20241231"},
            "api/v1/market/data/stk-managers",
            {"trade_code": "600848.SH,000001.SZ", "begin_date": "20200101", "end_date": "20241231"},
        ),
        (
            "stk_manager_hold",
            {"trade_code": "600848.SH", "end_date": "20241231"},
            "api/v1/market/data/stk-manager-hold",
            {"trade_code": "600848.SH", "end_date": "20241231"},
        ),
        (
            "stk_manager_pay",
            {"trade_code": "600848.SH", "end_date": "20241231"},
            "api/v1/market/data/stk-manager-pay",
            {"trade_code": "600848.SH", "end_date": "20241231"},
        ),
    ],
)
def test_a_share_reference_endpoints_map_to_expected_paths(
    method_name, kwargs, expected_path, expected_params
):
    session = FakeSession([FakeResponse(payload={"items": []})])
    client = FtshareClient(session=session)

    getattr(client, method_name)(**kwargs)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + expected_path
    assert session.calls[0]["params"] == expected_params


def test_stock_candlesticks_daily_forwards_documented_parameters():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.stock_candlesticks_daily(trade_date="20261008", page=1, page_size=10, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/stock-candlesticks-daily"
    assert session.calls[0]["params"] == {"trade_date": "20261008", "page": 1, "page_size": 10}


def test_stock_candlesticks_daily_allows_page_size_up_to_500():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.stock_candlesticks_daily(trade_date="20261008", page=1, page_size=500, as_dataframe=False)

    assert session.calls[0]["params"] == {"trade_date": "20261008", "page": 1, "page_size": 500}

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.stock_candlesticks_daily(trade_date="20261008", page_size=501)


def test_eastmoney_board_constituents_forwards_date_and_pagination():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.eastmoney_board_constituents(board_code="BK0475", date="20260930", page=1, page_size=20, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/eastmoney-board-constituents"
    assert session.calls[0]["params"] == {"board_code": "BK0475", "date": "20260930", "page": 1, "page_size": 20}


def test_ths_board_constituents_forwards_documented_parameters():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.ths_board_constituents(board_code="300082", board_name="军工", board_type="concept", date="20260915", page=1, page_size=100, as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/ths-board-constituents"
    assert session.calls[0]["params"] == {
        "board_code": "300082",
        "board_name": "军工",
        "board_type": "concept",
        "date": "20260915",
        "page": 1,
        "page_size": 100,
    }


def test_ths_board_constituents_allows_page_size_up_to_1000():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.ths_board_constituents(board_code="300082", page=1, page_size=1000, as_dataframe=False)

    assert session.calls[0]["params"] == {"board_code": "300082", "page": 1, "page_size": 1000}

    with pytest.raises(ValueError, match="page_size must be between 1 and 1000"):
        client.ths_board_constituents(board_code="300082", page_size=1001)


def test_sge_spot_description_all_forwards_filters():
    rows = [{"symbol": "AUTD.SGEX", "category": "spot_deferred"}]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": rows})])
    client = FtshareClient(session=session)

    result = client.sge_spot_description_all(category="spot_deferred", active_only=True, as_dataframe=False)

    assert result == rows
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/sge-spot-description-all"
    assert session.calls[0]["params"] == {"category": "spot_deferred", "active_only": "true"}


def test_market_announcements_forwards_filters_and_allows_page_size_500():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.market_announcements(
        keyword="年度报告",
        category="annual",
        stock_code="000001.SZ",
        start_date="20261001",
        end_date="20261031",
        plate="sh",
        column_type="stock",
        page=1,
        page_size=500,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/announcements/market-announcements"
    assert session.calls[0]["params"] == {
        "keyword": "年度报告",
        "category": "annual",
        "stock_code": "000001.SZ",
        "start_date": "20261001",
        "end_date": "20261031",
        "plate": "sh",
        "column_type": "stock",
        "page": 1,
        "page_size": 500,
    }

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.market_announcements(page_size=501)


def test_periodic_reports_forwards_filters_and_allows_page_size_500():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.periodic_reports(
        stock_code="000001.SZ",
        report_type="annual",
        report_year=2025,
        document_variant="full",
        page=1,
        page_size=500,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/announcements/periodic-reports"
    assert session.calls[0]["params"] == {
        "stock_code": "000001.SZ",
        "report_type": "annual",
        "report_year": 2025,
        "document_variant": "full",
        "page": 1,
        "page_size": 500,
    }

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.periodic_reports(page_size=501)


def test_index_fut_depth_unwraps_bare_object_data():
    data = {
        "count": 1,
        "futures": [{"trade_date": "20261030", "code_prefix": "IF"}],
        "index": [{"trade_date": "20261030", "symbol_id": 300, "name": "沪深300"}],
        "instrument_map": {"fut_info": [], "index_info": []},
    }
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": data})])
    client = FtshareClient(session=session)

    result = client.index_fut_depth(trade_date="20261030", code_prefix="IF", as_dataframe=False)

    assert result == data
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/index-fut/depth"
    assert session.calls[0]["params"] == {"trade_date": "20261030", "code_prefix": "IF"}


def test_futures_daily_kline_forwards_symbol_range_and_allows_page_size_500():
    payload = {
        "code": 200,
        "message": "success",
        "data": {
            "items": [
                {
                    "symbol": "A9999",
                    "trade_date": 20261117,
                    "open": 5011.0,
                    "high": 5040.0,
                    "low": 4998.0,
                    "close": 5023.0,
                    "volume": 233487,
                    "amount": 11730307300.0,
                    "open_interest": 342838,
                }
            ],
            "total": 1,
            "page": 1,
            "page_size": 500,
        },
    }
    session = FakeSession([FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    df = client.futures_daily_kline(
        symbol="A9999.DCE",
        start_date="20261101",
        end_date="20261117",
        rule_version="v1",
        page=1,
        page_size=500,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/futures/daily-kline"
    assert session.calls[0]["params"] == {
        "symbol": "A9999.DCE",
        "start_date": "20261101",
        "end_date": "20261117",
        "rule_version": "v1",
        "page": 1,
        "page_size": 500,
    }
    assert df["symbol"].tolist() == ["A9999"]

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.futures_daily_kline(symbol="A9999.DCE", page_size=501)


def test_futures_minutes_single_forwards_bare_symbol_and_interval():
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": {"items": [], "total": 0}})])
    client = FtshareClient(session=session)

    client.futures_minutes_single(
        symbol="A2611",
        interval="5min",
        start=1791475200000,
        end=1791647999000,
        limit=500,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/futures_minutes/single"
    assert session.calls[0]["params"] == {
        "symbol": "A2611",
        "interval": "5min",
        "start": 1791475200000,
        "end": 1791647999000,
        "limit": 500,
    }


def test_sw_index_daily_quotes_forwards_filters_and_extracts_records():
    session = FakeSession([FakeResponse(payload=paginated_records([{"index_code": "801001", "trade_date": "2026-11-02"}]))])
    client = FtshareClient(session=session)

    rows = client.sw_index_daily_quotes(
        index_code="801001.SI",
        start_date="20261101",
        end_date="20261111",
        index_type="市场表征",
        page=1,
        page_size=200,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/sw-index/daily-quotes"
    assert session.calls[0]["params"] == {
        "index_code": "801001.SI",
        "start_date": "20261101",
        "end_date": "20261111",
        "index_type": "市场表征",
        "page": 1,
        "page_size": 200,
    }
    assert rows == [{"index_code": "801001", "trade_date": "2026-11-02"}]

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.sw_index_daily_quotes(page_size=201)


def test_sector_knowledge_facts_forwards_filters_and_extracts_records():
    records = [{"sector_name": "A股半导体", "title": "存储涨价", "fact_category": "行业供需"}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.sector_knowledge_facts(
        sector_name="A股半导体",
        fact_category=["行业供需", "公司事件"],
        start_date="20260101",
        end_date="20261123",
        sort="latest",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["sector_knowledge_facts"].path
    assert session.calls[0]["params"] == {
        "sector_name": "A股半导体",
        "fact_category": ["行业供需", "公司事件"],
        "start_date": "20260101",
        "end_date": "20261123",
        "sort": "latest",
        "page": 1,
        "page_size": 5,
    }
    assert rows == records
    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.sector_knowledge_facts(sector_name="A股半导体", page_size=201)


def test_sector_knowledge_insights_forwards_confidence_filter():
    records = [{"sector_name": "A股半导体", "title": "景气兑现", "confidence": 0.95}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.sector_knowledge_insights(
        sector_name="A股半导体",
        insight_category="产业景气研判",
        min_confidence=0.8,
        sort="confidence",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["sector_knowledge_insights"].path
    assert session.calls[0]["params"] == {
        "sector_name": "A股半导体",
        "insight_category": "产业景气研判",
        "min_confidence": 0.8,
        "sort": "confidence",
        "page": 1,
        "page_size": 5,
    }
    assert rows == records


def test_sector_knowledge_sectors_calls_route_without_pagination():
    data = [{"sector_name": "A股半导体", "sector_type": "industry", "market": "CN", "description": "..."}]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": data})])
    client = FtshareClient(session=session)

    rows = client.sector_knowledge_sectors(market="CN", name_keyword="半导体", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["sector_knowledge_sectors"].path
    assert session.calls[0]["params"] == {"market": "CN", "name_keyword": "半导体"}
    assert rows == data


def test_sector_knowledge_search_options_unwraps_data_object():
    data = {
        "fact": {"category_list": [], "searchable_field_list": ["title", "content"], "keyword_match": "substring"},
        "insight": {"category_list": [], "searchable_field_list": ["title", "summary"], "keyword_match": "substring"},
        "sector_type_list": ["industry", "concept"],
        "market_list": ["CN"],
        "sort": {"fact": ["relevance"], "insight": ["relevance"]},
    }
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": data})])
    client = FtshareClient(session=session)

    result = client.sector_knowledge_search_options(as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["sector_knowledge_search_options"].path
    assert session.calls[0]["params"] == {}
    assert result == data


def test_futures_dominant_mapping_calls_route_without_pagination():
    data = [
        {"trade_date": "20261123", "exchange": "CFFEX", "variety": "IF", "dominant_symbol": "IF2612", "rule_version": "v1"},
        {"trade_date": "20261123", "exchange": "CZCE", "variety": "AP", "dominant_symbol": "AP2701", "rule_version": "v1"},
    ]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": data})])
    client = FtshareClient(session=session)

    rows = client.futures_dominant_mapping(trade_date="20261123", as_dataframe=False)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS["futures_dominant_mapping"].path
    assert session.calls[0]["params"] == {"trade_date": "20261123"}
    assert rows == data


def test_futures_dominant_mapping_forwards_rule_version():
    data = [{"trade_date": "20261123", "exchange": "DCE", "variety": "A", "dominant_symbol": "a2701", "rule_version": "v4"}]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": data})])
    client = FtshareClient(session=session)

    rows = client.futures_dominant_mapping(trade_date="20261123", rule_version="v4", as_dataframe=False)

    assert session.calls[0]["params"] == {"trade_date": "20261123", "rule_version": "v4"}
    assert rows == data


def test_limit_ladder_daily_forwards_filters_and_paginates():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.limit_ladder_daily(
        trade_date="20261125",
        stock_code="002579.SZ",
        status="limit_up",
        include_st=False,
        include_new=False,
        sort="seal_amount_desc",
        page=1,
        page_size=200,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/limit-ladder/daily"
    assert session.calls[0]["params"] == {
        "trade_date": "20261125",
        "stock_code": "002579.SZ",
        "status": "limit_up",
        "include_st": "false",
        "include_new": "false",
        "sort": "seal_amount_desc",
        "page": 1,
        "page_size": 200,
    }

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.limit_ladder_daily(trade_date="20261125", page_size=201)


def test_limit_ladder_summary_returns_trade_date_rows_without_pagination():
    rows = [{"trade_date": 20261125, "limit_up_count": 58, "max_board": 5}]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": rows})])
    client = FtshareClient(session=session)

    result = client.limit_ladder_summary(start_date="20261119", end_date="20261125", as_dataframe=False)

    assert result == rows
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/limit-ladder/summary"
    assert session.calls[0]["params"] == {"start_date": "20261119", "end_date": "20261125"}


def test_market_sentiment_unwraps_data_object():
    sentiment = {"trade_date": "20261203", "limit_up_count": 88, "max_boards": 6}
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": sentiment})])
    client = FtshareClient(session=session)

    result = client.market_sentiment(trade_date="20261203", as_dataframe=False)

    assert result == sentiment
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/market-sentiment"
    assert session.calls[0]["params"] == {"trade_date": "20261203"}


def test_hk_market_announcements_forwards_filters_and_allows_page_size_500():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.hk_market_announcements(
        keyword="报告",
        category="年报",
        stock_code="00700.HK",
        start_date="20260101",
        end_date="20261231",
        page=1,
        page_size=500,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/announcements/hk-market-announcements"
    assert session.calls[0]["params"] == {
        "keyword": "报告",
        "category": "年报",
        "stock_code": "00700.HK",
        "start_date": "20260101",
        "end_date": "20261231",
        "page": 1,
        "page_size": 500,
    }

    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.hk_market_announcements(page_size=501)


def test_hk_periodic_announcements_forwards_report_type():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.hk_periodic_announcements(
        stock_code="00700.HK",
        report_type="semi_annual",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/announcements/hk-periodic-announcements"
    assert session.calls[0]["params"] == {
        "stock_code": "00700.HK",
        "report_type": "semi_annual",
        "page": 1,
        "page_size": 5,
    }


def test_parsed_stock_reports_forwards_filters_and_paginates():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.parsed_stock_reports(
        stock_code="000661.SZ",
        start_date="20261101",
        end_date="20261203",
        page=1,
        page_size=200,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v3/market/data/stock-reports"
    assert session.calls[0]["params"] == {
        "stock_code": "000661.SZ",
        "start_date": "20261101",
        "end_date": "20261203",
        "page": 1,
        "page_size": 200,
    }

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.parsed_stock_reports(start_date="20261101", end_date="20261203", page_size=201)


def test_parsed_stock_reports_preview_unwraps_data_object():
    preview = {
        "report_id": "report-1",
        "content_preview": "# 标题",
        "analyst_names": ["张三"],
        "page_count": 12,
        "asset_count": 46,
        "download_url": "/stock-reports/report-1/r1/package.zip",
    }
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": preview})])
    client = FtshareClient(session=session)

    result = client.parsed_stock_reports_preview("/stock-reports/report-1/r1/package.zip", as_dataframe=False)

    assert result == preview
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v3/market/data/stock-reports/preview"
    assert session.calls[0]["params"] == {"download_url": "/stock-reports/report-1/r1/package.zip"}


def test_parsed_stock_reports_download_requests_zip_and_derives_report_id(tmp_path):
    archive = b"PK\x03\x04fake report package"
    session = FakeSession([FakeResponse(payload={}, content=archive)])
    client = FtshareClient(session=session)
    download_url = "/stock-reports/0c0e4fcd-7a1f/r2/abc.zip"

    saved = client.parsed_stock_reports_download(download_url, save_dir=tmp_path)

    expected = tmp_path / "0c0e4fcd-7a1f.zip"
    assert saved == str(expected)
    assert expected.read_bytes() == archive
    assert session.calls[0]["url"] == (
        "https://ftai.chat/ftshare-gateway/api/v3/market/data/stock-reports/download?"
        + urlencode({"download_url": download_url})
    )
    assert session.calls[0]["params"] is None


def test_parsed_industry_reports_forwards_sw_codes():
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    client.parsed_industry_reports(
        start_date="20261101",
        end_date="20261203",
        sw_l1_code="110000",
        sw_l2_code="110700",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v3/market/data/industry-reports"
    assert session.calls[0]["params"] == {
        "start_date": "20261101",
        "end_date": "20261203",
        "sw_l1_code": "110000",
        "sw_l2_code": "110700",
        "page": 1,
        "page_size": 5,
    }


def test_parsed_industry_reports_preview_unwraps_relevant_stocks():
    preview = {
        "report_id": "report-2",
        "relevant_stocks": {"000876": {"stock_name": "新希望"}},
        "analyst_names": ["张三"],
        "page_count": 12,
        "download_url": "/industry-reports/report-2/r1/pkg.zip",
    }
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": preview})])
    client = FtshareClient(session=session)

    result = client.parsed_industry_reports_preview("/industry-reports/report-2/r1/pkg.zip", as_dataframe=False)

    assert result == preview
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v3/market/data/industry-reports/preview"
    assert session.calls[0]["params"] == {"download_url": "/industry-reports/report-2/r1/pkg.zip"}


def test_parsed_industry_reports_download_falls_back_to_url_filename(tmp_path):
    archive = b"PK\x03\x04industry report"
    session = FakeSession([FakeResponse(payload={}, content=archive)])
    client = FtshareClient(session=session)

    saved = client.parsed_industry_reports_download("/packages/report.zip", save_dir=tmp_path)

    assert saved == str(tmp_path / "report.zip")
    assert (tmp_path / "report.zip").read_bytes() == archive
    assert session.calls[0]["url"].startswith(
        "https://ftai.chat/ftshare-gateway/api/v3/market/data/industry-reports/download?"
    )


def test_auction_summary_unwraps_data_object_and_preserves_null_envelope():
    summary = {
        "trade_date": "20261203",
        "auction_turnover": "16916334.6336",
        "prev_auction_turnover": "16090332.1430",
        "up_count": 3534,
        "down_count": 1866,
        "prev_up_count": 3803,
        "prev_down_count": 1598,
        "prev_turnover": "1818126279.1890",
    }
    null_payload = {"code": 200, "message": "success", "data": None}
    session = FakeSession([
        FakeResponse(payload={"code": 200, "message": "success", "data": summary}),
        FakeResponse(payload=null_payload),
    ])
    client = FtshareClient(session=session)

    result = client.auction_summary(trade_date="20261203", as_dataframe=False)
    no_data = client.auction_summary(trade_date="20261204", as_dataframe=False)

    assert result == summary
    assert no_data == null_payload
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/auction-summary"
    assert session.calls[0]["params"] == {"trade_date": "20261203"}


def test_abnormal_trading_details_full_paginates_and_preserves_nested_seats():
    buyers = [{"seat_name": "沪股通专用", "seat_type": "northbound", "buy": "65889064.8", "sell": "0", "net": "65889064.8"}]
    sellers = [{"seat_name": "沪股通专用", "seat_type": "northbound", "buy": "0", "sell": "81881537.55", "net": "-81881537.55"}]
    first = {
        "stock_code": "600127.SH",
        "stock_name": "金健米业",
        "trade_date": "20261202",
        "group_id": 1,
        "group_type": "daily",
        "reasons": ["有价格涨跌幅限制的日换手率达到20%的前五只证券"],
        "top_buyers": buyers,
        "top_sellers": sellers,
    }
    second = {"stock_code": "600130.SH", "trade_date": "20261202", "group_id": 2, "top_buyers": [], "top_sellers": []}
    session = FakeSession([
        FakeResponse(payload=paginated_records([first], page=1, pages=2)),
        FakeResponse(payload=paginated_records([second], page=2, pages=2)),
    ])
    client = FtshareClient(session=session)

    rows = client.abnormal_trading_details_full(
        trade_date="20261202",
        stock_code="600127.SH",
        page_size=1,
        all_pages=True,
        as_dataframe=False,
    )

    assert rows == [first, second]
    assert rows[0]["top_buyers"] == buyers
    assert rows[0]["top_sellers"] == sellers
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/abnormal-trading-details-full"
    assert session.calls[0]["params"] == {"trade_date": "20261202", "stock_code": "600127.SH", "page": 1, "page_size": 1}
    assert session.calls[1]["params"]["page"] == 2

    with pytest.raises(ValueError, match="page_size must be between 1 and 200"):
        client.abnormal_trading_details_full(trade_date="20261202", page_size=201)


@pytest.mark.parametrize(
    ("method_name", "kwargs", "expected_params"),
    [
        ("member_build_process", {"futures_code": "A2609"}, {"futures_code": "A2609"}),
        ("member_position_ranking", {"futures_code": "A2609"}, {"futures_code": "A2609"}),
        ("ft_limit", {"futures_code": "A2609"}, {"futures_code": "A2609"}),
        ("fut_settle", {"futures_code": "A2609"}, {"futures_code": "A2609"}),
        ("stk_surv", {"stock_code": "001896.SZ"}, {"stock_code": "001896.SZ"}),
        ("stk_shock", {"stock_code": "000779.SZ"}, {"stock_code": "000779.SZ"}),
        ("stk_alert_broker", {"stock_code": "513310.SH"}, {"stock_code": "513310.SH"}),
        (
            "tdx_board_members",
            {"board_code": "881002", "stock_code": "000552", "stock_name": "甘肃能化"},
            {"board_code": "881002", "stock_code": "000552", "stock_name": "甘肃能化"},
        ),
        ("tdx_board_index", {"index_code": "881002"}, {"index_code": "881002"}),
        ("tdx_board_daily", {"board_code": "881002"}, {"board_code": "881002"}),
        ("stk_premarket", {"stock_code": "000001.SZ"}, {"stock_code": "000001.SZ"}),
        ("auction_results", {"stock_code": "000001.XSHE"}, {"stock_code": "000001.XSHE"}),
        ("report_announcement_list", {"stock_code": "600000"}, {"stock_code": "600000"}),
        ("stk_ah_comparison", {"stock_code": "600000.SH"}, {"stock_code": "600000.SH"}),
    ],
)
def test_renamed_request_parameters_are_sent_on_the_wire(method_name, kwargs, expected_params):
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    getattr(client, method_name)(as_dataframe=False, **kwargs)

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + ENDPOINTS[method_name].path
    assert session.calls[0]["params"] == expected_params


@pytest.mark.parametrize("method_name", ["stk_surv", "stk_shock", "stk_alert_broker"])
def test_abnormal_stock_methods_allow_1000_and_reject_1001_page_size(method_name):
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    getattr(client, method_name)(page_size=1000, as_dataframe=False)

    assert session.calls[0]["params"] == {"page_size": 1000}
    with pytest.raises(ValueError, match="page_size must be between 1 and 1000"):
        getattr(client, method_name)(page_size=1001)


def test_member_position_ranking_supports_volume_and_new_response_fields():
    records = [{
        "variety": "豆一",
        "futures_code": "A2605",
        "date": "2026-01-05",
        "direction": "volume",
        "broker": "中信期货",
        "broker_id": "001",
        "oi": 19931,
        "oi_chg": 1821,
        "net_position": None,
    }]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.member_position_ranking(
        exchange="DCE",
        futures_code="a2605",
        trade_date="20260105",
        direction="volume",
        as_dataframe=False,
    )

    assert rows == records
    assert session.calls[0]["params"] == {
        "exchange": "DCE",
        "futures_code": "a2605",
        "trade_date": "20260105",
        "direction": "volume",
    }


def test_auction_results_uses_v2_route_and_symbol_response_field():
    records = [{"symbol": "000001.XSHE", "close": "10.6800", "open": "10.6800"}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.auction_results(stock_code="000001.XSHE", as_dataframe=False)

    assert rows == records
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/auction-results"
    assert session.calls[0]["params"] == {"stock_code": "000001.XSHE"}


def test_report_announcement_summary_unwraps_stock_fields():
    summary = {
        "announcement_id": "1225521898",
        "stock_code": "600000",
        "stock_name": "浦发银行",
        "announcement_title": "2026年半年度报告",
        "summary": "摘要",
        "status": "summarized",
    }
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": summary})])
    client = FtshareClient(session=session)

    result = client.report_announcement_summary(announcement_id="1225521898", as_dataframe=False)

    assert result == summary
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/report-announcements/summary"
    assert session.calls[0]["params"] == {"announcement_id": "1225521898"}


@pytest.mark.parametrize(
    ("method_name", "record"),
    [
        ("sw_industry_daily_metrics", {"industry_code": "801010.SI", "trade_date": "20261203", "pe_ttm": "12.34"}),
        ("stock_unlock", {"stock_code": "600000.SH", "stock_name": "浦发银行", "unlock_date": "20261203", "holders": []}),
        ("ths_hot_list", {"stock_code": "600000.SH", "stock_name": "浦发银行", "trade_date": "20261203"}),
    ],
)
def test_documented_snake_case_response_fields_pass_through(method_name, record):
    session = FakeSession([FakeResponse(payload=paginated_records([record]))])
    client = FtshareClient(session=session)

    rows = getattr(client, method_name)(as_dataframe=False)

    assert rows == [record]


def test_a50_realtime_minute_kline_calls_v4_endpoint():
    bars = [
        {
            "futures_code": "CN2612",
            "product_code": "CN",
            "market_id": 8232,
            "trade_date": 20261215,
            "minute": "2026-12-15 09:01",
            "ts_ms": 1797296460000,
            "ts_open_ms": 1797296400000,
            "open": "12596",
            "high": "12604",
            "low": "12588",
            "close": "12591",
            "turnover": "16413164",
            "volume": 1303,
        }
    ]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": bars})])
    client = FtshareClient(session=session)

    rows = client.a50_realtime_minute_kline(futures_code="CN2612", market_id=8232, as_dataframe=False)

    assert rows == bars
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v4/market/data/a50-realtime-minute-kline"
    assert session.calls[0]["params"] == {"futures_code": "CN2612", "market_id": 8232}


def test_a50_history_minute_kline_uses_v2_route_and_params():
    bars = [{
        "futures_code": "CN2612",
        "product_code": "CN",
        "market_id": 8232,
        "trade_date": 20261215,
        "minute": "2026-12-15 09:01",
        "ts_ms": 1797296460000,
        "ts_open_ms": 1797296400000,
        "open": "12596",
        "high": "12604",
        "low": "12588",
        "close": "12591",
        "turnover": "16413164",
        "volume": 1303,
    }]
    session = FakeSession([FakeResponse(payload={"code": 200, "message": "success", "data": bars})])
    client = FtshareClient(session=session)

    rows = client.a50_history_minute_kline(
        futures_code="CN2612",
        market_id=8232,
        since_ts_millis=1797296400000,
        until_ts_millis=1797296700000,
        limit=5,
        interval_value=1,
        as_dataframe=False,
    )

    assert rows == bars
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/a50-history-minute-kline"
    assert session.calls[0]["params"] == {
        "futures_code": "CN2612",
        "market_id": 8232,
        "since_ts_millis": 1797296400000,
        "until_ts_millis": 1797296700000,
        "limit": 5,
        "interval_value": 1,
    }


def test_options_endpoints_use_public_paths_and_pagination():
    records = [{"security_id": "10011425.SH", "close": 0.1045}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.options_daily(
        trade_date="20261218",
        exchange="SSE",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert rows == records
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/options/daily-kline"
    assert session.calls[0]["params"] == {
        "trade_date": "20261218",
        "exchange": "SSE",
        "page": 1,
        "page_size": 5,
    }
    with pytest.raises(ValueError, match="page_size must be between 1 and 10000"):
        FtshareClient(session=FakeSession([])).options_greeks(page_size=10001)


def test_options_member_ranking_returns_items_and_raw_summaries():
    items = [{"series": "HO2612.CFFEX", "call_put": "ALL", "metric": "volume", "rank": 1}]
    summaries = [{"series": "HO2612.CFFEX", "metric": "volume", "source": "derived"}]
    payload = {
        "code": 200,
        "message": "success",
        "data": {
            "trade_date": "20261218",
            "exchange": "CFFEX",
            "opt_type": "指数期权",
            "unit": "手",
            "items": items,
            "summaries": summaries,
        },
    }
    session = FakeSession([FakeResponse(payload=payload), FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    rows = client.options_member_volume_position_rankings(
        exchange="CFFEX",
        trade_date="20261218",
        as_dataframe=False,
    )
    raw = client.options_member_volume_position_rankings(
        exchange="CFFEX",
        trade_date="20261218",
        raw=True,
    )

    assert rows == items
    assert raw == payload
    assert [call["url"] for call in session.calls] == [
        "https://ftai.chat/ftshare-gateway/options/member-volume-position-rankings",
        "https://ftai.chat/ftshare-gateway/options/member-volume-position-rankings",
    ]
    assert session.calls[0]["params"] == {"exchange": "CFFEX", "trade_date": "20261218"}


def test_us_lastprice_endpoints_return_snapshots_and_forward_symbols():
    quotes = [
        {"symbol": "AAPL", "ts_millis": 1797949275000, "last_price": "343.5000"},
        {"symbol": "MSFT", "ts_millis": 1797949275000, "last_price": "461.2000"},
    ]
    payload = {"code": 200, "message": "success", "data": quotes}
    session = FakeSession([FakeResponse(payload=payload), FakeResponse(payload=payload)])
    client = FtshareClient(session=session)

    all_rows = client.us_lastprice_all(as_dataframe=False)
    batch_rows = client.us_lastprice_batch(symbols="AAPL,MSFT", as_dataframe=False)

    assert all_rows == quotes
    assert batch_rows == quotes
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/us-lastprice/all"
    assert session.calls[0]["params"] == {}
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/api/v1/market/data/us-lastprice/batch"
    assert session.calls[1]["params"] == {"symbols": "AAPL,MSFT"}


@pytest.mark.parametrize("method_name", ["fut_wsr", "fut_weekly_detail"])
def test_futures_wsr_and_weekly_allow_4000_and_reject_4001_page_size(method_name):
    session = FakeSession([FakeResponse(payload=paginated_records([]))])
    client = FtshareClient(session=session)

    getattr(client, method_name)(page_size=4000, as_dataframe=False)

    assert session.calls[0]["params"] == {"page_size": 4000}
    with pytest.raises(ValueError, match="page_size must be between 1 and 4000"):
        getattr(client, method_name)(page_size=4001)


def test_lof_endpoints_forward_documented_parameters():
    candles = [{"open": "0.5470", "close": "0.5380", "ts_millis": 1784876400000}]
    groups = [{"symbol": "161725.SZ", "items": candles, "total": 1}]
    session = FakeSession([
        FakeResponse(payload={"code": 200, "message": "success", "data": candles}),
        FakeResponse(payload={"code": 200, "message": "success", "data": groups}),
        FakeResponse(payload={"code": 200, "message": "success", "data": groups}),
        FakeResponse(payload={"code": 200, "message": "success", "data": groups}),
    ])
    client = FtshareClient(session=session)

    rows = client.lof_candlesticks(
        symbol="161725.SZ",
        interval_unit="day",
        adjust_kind="forward",
        since_ts_millis=1782748800000,
        until_ts_millis=1785427200000,
        limit=5,
        as_dataframe=False,
    )
    batch_rows = client.lof_candlesticks_batch(
        symbols=["161725.SZ", "501018.SH"],
        interval_unit="day",
        adjust_kind="forward",
        since_ts_millis=1782748800000,
        until_ts_millis=1785427200000,
        limit=5,
        as_dataframe=False,
    )
    minute_rows = client.lof_realtime_minute_kline(
        symbols=["161725.SZ", "501018.SH"],
        as_dataframe=False,
    )
    day_rows = client.lof_realtime_day_kline(
        symbols=["161725.SZ", "501018.SH"],
        as_dataframe=False,
    )

    assert rows == candles
    assert batch_rows == groups
    assert minute_rows == groups
    assert day_rows == groups
    assert [call["url"] for call in session.calls] == [
        "https://ftai.chat/ftshare-gateway/api/v1/market/data/lof-candlesticks",
        "https://ftai.chat/ftshare-gateway/api/v2/market/data/lof-candlesticks/batch",
        "https://ftai.chat/ftshare-gateway/api/v4/market/data/lof-realtime-minute-kline",
        "https://ftai.chat/ftshare-gateway/api/v4/market/data/lof-realtime-day-kline",
    ]
    assert session.calls[0]["params"] == {
        "symbol": "161725.SZ",
        "interval_unit": "day",
        "adjust_kind": "forward",
        "since_ts_millis": 1782748800000,
        "until_ts_millis": 1785427200000,
        "limit": 5,
    }
    assert session.calls[1]["params"] == {
        "symbols": "161725.SZ,501018.SH",
        "interval_unit": "day",
        "adjust_kind": "forward",
        "since_ts_millis": 1782748800000,
        "until_ts_millis": 1785427200000,
        "limit": 5,
    }
    assert session.calls[2]["params"] == {"symbols": "161725.SZ,501018.SH"}
    assert session.calls[3]["params"] == {"symbols": "161725.SZ,501018.SH"}


@pytest.mark.parametrize(
    ("method_name", "kwargs", "expected_path", "expected_params"),
    [
        (
            "options_institution_volume_ranking",
            {"trade_date": "20261218", "page": 1, "page_size": 5},
            "options/institution-volume-ranking",
            {"trade_date": "20261218", "page": 1, "page_size": 5},
        ),
        (
            "options_institution_position_ranking",
            {"security_id": "510050.SH", "start_date": "20261201", "end_date": "20261218", "page": 1, "page_size": 5},
            "options/institution-position-ranking",
            {"security_id": "510050.SH", "start_date": "20261201", "end_date": "20261218", "page": 1, "page_size": 5},
        ),
        (
            "options_market_daily",
            {"trade_date": "20261218", "exchange": "SSE", "page": 1, "page_size": 5},
            "options/market-daily",
            {"trade_date": "20261218", "exchange": "SSE", "page": 1, "page_size": 5},
        ),
        (
            "options_market_monthly",
            {"month": "202611", "page": 1, "page_size": 5},
            "options/market-monthly",
            {"month": "202611", "page": 1, "page_size": 5},
        ),
    ],
)
def test_new_options_market_endpoints_use_public_paths_and_pagination(
    method_name, kwargs, expected_path, expected_params,
):
    records = [{"security_id": "510300.SH", "trade_date": "20261218"}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = getattr(client, method_name)(as_dataframe=False, **kwargs)

    assert rows == records
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + expected_path
    assert session.calls[0]["params"] == expected_params
    with pytest.raises(ValueError, match="page_size must be between 1 and 10000"):
        getattr(client, method_name)(page_size=10001)


def test_futures_kline_pattern_annotations_paginates_with_4000_page_cap():
    records = [{
        "date": "2026-12-18",
        "futures_code": "A2705.DCE",
        "futures_name": "黄大豆1号",
        "pattern": "上升三角形",
        "status": "confirmed",
        "confidence": 0.68,
        "key_points": [{"label": "左底", "time": "2026-12-15 11:00", "price": 5128.0}],
        "image_hash": None,
    }]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.futures_kline_pattern_annotations(
        date="20261218",
        futures_code="A2705.DCE",
        pattern="上升三角形",
        version="v1_0",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert rows == records
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v3/market/data/futures/kline-pattern-annotations"
    assert session.calls[0]["params"] == {
        "date": "20261218",
        "futures_code": "A2705.DCE",
        "pattern": "上升三角形",
        "version": "v1_0",
        "page": 1,
        "page_size": 5,
    }

    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)
    client.futures_kline_pattern_annotations(page=1, page_size=4000, as_dataframe=False)
    assert session.calls[0]["params"] == {"page": 1, "page_size": 4000}
    with pytest.raises(ValueError, match="page_size must be between 1 and 4000"):
        client.futures_kline_pattern_annotations(page_size=4001)



@pytest.mark.parametrize(
    ("method_name", "expected_path", "metric_fields"),
    [
        (
            "fzt_us_financials_income_statement",
            "fzt/data/us-financials/income-statement",
            ["operating_revenue", "consolidated_net_income"],
        ),
        (
            "fzt_us_financials_cash_flow",
            "fzt/data/us-financials/cash-flow",
            ["operating_cash_flow", "capital_expenditures"],
        ),
        (
            "fzt_us_financials_balance_sheet",
            "fzt/data/us-financials/balance-sheet",
            ["total_assets", "total_equity"],
        ),
    ],
)
def test_fzt_us_financials_forwards_fields_and_preserves_common_columns(
    method_name,
    expected_path,
    metric_fields,
):
    records = [{
        "stock_code": "AAPL.US",
        "fiscal_year": 2024,
        "report_type": "FY",
        metric_fields[0]: "100.0000000000",
        metric_fields[1]: "50.0000000000",
    }]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = getattr(client, method_name)(
        stock_code="AAPL.US",
        fiscal_year=2024,
        fields=metric_fields,
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert rows == records
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/" + expected_path
    assert session.calls[0]["params"] == {
        "stock_code": "AAPL.US",
        "fiscal_year": 2024,
        "fields": ",".join(metric_fields),
        "page": 1,
        "page_size": 5,
    }
    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        getattr(client, method_name)(page_size=501)


def test_fzt_supply_chain_heat_forwards_boolean_ranking_and_page_cap():
    records = [{"chain_name": "3D打印", "rank": 1, "heat_rank": 1, "heat_score": 95.2}]
    session = FakeSession([FakeResponse(payload=paginated_records(records))])
    client = FtshareClient(session=session)

    rows = client.fzt_supply_chain_heat(
        ranking=True,
        trade_date=20261214,
        sort_by="heat_score",
        order="desc",
        page=1,
        page_size=5,
        as_dataframe=False,
    )

    assert rows == records
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/supply-chain/heat"
    assert session.calls[0]["params"] == {
        "ranking": "true",
        "trade_date": 20261214,
        "sort_by": "heat_score",
        "order": "desc",
        "page": 1,
        "page_size": 5,
    }
    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.fzt_supply_chain_heat(page_size=501)


def test_fzt_congress_and_macro_reserves_contracts():
    session = FakeSession([
        FakeResponse(payload=paginated_records([{"stock_code": "AAPL.US", "filing_date": 20261027}])),
        FakeResponse(payload=paginated_records([{"period": "2026-11", "frequency": "monthly"}])),
    ])
    client = FtshareClient(session=session)

    client.fzt_congress_trades(
        stock_code="AAPL.US",
        filing_start_date=20260801,
        filing_end_date=20261027,
        page_size=3,
        as_dataframe=False,
    )
    client.fzt_macro_reserves(
        reserve_type="gold",
        start_period="2026-09",
        end_period="2026-11",
        page_size=3,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/congress/trades"
    assert session.calls[0]["params"] == {
        "stock_code": "AAPL.US",
        "filing_start_date": 20260801,
        "filing_end_date": 20261027,
        "page_size": 3,
    }
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/macro/reserves"
    assert session.calls[1]["params"] == {
        "reserve_type": "gold",
        "start_period": "2026-09",
        "end_period": "2026-11",
        "page_size": 3,
    }
    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.fzt_macro_reserves(reserve_type="gold", page_size=501)


def test_lof_minutes_and_batch_serialize_symbols():
    session = FakeSession(
        [
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": [{"close": "0.6130", "volume": 401900}],
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": [
                        {"symbol": "161725.SZ", "items": [], "total": 0},
                        {"symbol": "501018.SH", "items": [], "total": 0},
                    ],
                },
            ),
        ]
    )
    client = FtshareClient(api_key="test-key", session=session)
    client.lof_minutes(
        symbol="161725.SZ",
        interval_value=5,
        since_ts_millis=1798075800000,
        until_ts_millis=1798095600000,
        limit=5,
        as_dataframe=False,
    )
    client.lof_minutes_batch(
        symbols=["161725.SZ", "501018.SH"],
        interval_value=5,
        since_ts_millis=1798075800000,
        until_ts_millis=1798095600000,
        limit=3,
        as_dataframe=False,
    )

    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/lof_minutes"
    assert session.calls[0]["params"]["symbol"] == "161725.SZ"
    assert session.calls[0]["params"]["interval_value"] == 5
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/lof_minutes/batch"
    assert session.calls[1]["params"]["symbols"] == "161725.SZ,501018.SH"


def test_options_exercise_endpoints_forward_fields_and_page_cap():
    session = FakeSession(
        [
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {
                        "pageNum": 1,
                        "pageSize": 2,
                        "total": 2,
                        "pages": 1,
                        "records": [
                            {"security_id": "510050.SH", "call_put": "C", "exercise_volume": 5443, "unit": "张"}
                        ],
                    },
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {"pageNum": 1, "pageSize": 2, "total": 0, "pages": 0, "records": []},
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {"pageNum": 1, "pageSize": 2, "total": 0, "pages": 0, "records": []},
                },
            ),
        ]
    )
    client = FtshareClient(api_key="test-key", session=session)
    rows = client.options_exercise_expiry(
        expiry_date="20261125",
        fields=["security_id", "call_put", "exercise_volume", "unit"],
        page_size=2,
        as_dataframe=False,
    )
    client.options_exercise_daily(
        trade_date="20261215",
        fields="trade_date,security_id,exercise_volume,unit",
        page_size=2,
        as_dataframe=False,
    )
    client.options_exercise_monthly(
        month="202611",
        fields="month,series,exercise_volume,unit",
        page_size=2,
        as_dataframe=False,
    )

    assert len(rows) == 1
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/options/exercise-expiry"
    assert session.calls[0]["params"]["fields"] == "security_id,call_put,exercise_volume,unit"
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/options/exercise-daily"
    assert session.calls[1]["params"]["fields"] == "trade_date,security_id,exercise_volume,unit"
    assert session.calls[2]["url"] == "https://ftai.chat/ftshare-gateway/options/exercise-monthly"
    assert session.calls[2]["params"]["fields"] == "month,series,exercise_volume,unit"
    with pytest.raises(ValueError, match="page_size must be between 1 and 10000"):
        client.options_exercise_expiry(expiry_date="20261125", page_size=10001)


def test_options_minutes_kline_and_index_open_weights():
    session = FakeSession(
        [
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {
                        "pageNum": 1,
                        "pageSize": 2,
                        "total": 240,
                        "pages": 120,
                        "records": [
                            {
                                "security_id": "IO2701-C-4200.CFX",
                                "symbol": "IO2701-C-4200",
                                "exchange": "CFFEX",
                                "trade_date": "20261225",
                                "bar_interval": "1min",
                                "datetime": 1798162200000,
                                "open": 4.2,
                                "high": 4.2,
                                "low": 4.2,
                                "close": 4.2,
                                "volume": 2,
                                "amount": 840.0,
                                "vwap": 4.2,
                            }
                        ],
                    },
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {
                        "pageNum": 1,
                        "pageSize": 1,
                        "total": 300,
                        "pages": 300,
                        "records": [
                            {
                                "index_code": "000300.SH",
                                "trade_date": 20261229,
                                "stock_code": "000001.SZ",
                                "weight": 0.00514548548158,
                            }
                        ],
                    },
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {
                        "pageNum": 1,
                        "pageSize": 1,
                        "total": 18,
                        "pages": 18,
                        "data_status": "ok",
                        "warnings": [],
                        "records": [],
                    },
                },
            ),
        ]
    )
    client = FtshareClient(api_key="test-key", session=session)
    mk_rows = client.options_minutes_kline(
        security_id="IO2701-C-4200.CFX",
        trade_date="20261225",
        only_traded=True,
        fields=["datetime", "close", "volume", "amount"],
        page_size=2,
        as_dataframe=False,
    )
    ow_rows = client.fzt_index_open_weights(
        index_code="000300.SH",
        trade_date=20261229,
        page_size=1,
        as_dataframe=False,
    )
    client.options_exercise_expiry(
        expiry_date="20261125",
        fields="*",
        page_size=1,
        as_dataframe=False,
    )

    assert len(mk_rows) == 1
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/options/minutes-kline"
    assert session.calls[0]["params"]["only_traded"] == "true"
    assert session.calls[0]["params"]["fields"] == "datetime,close,volume,amount"
    assert len(ow_rows) == 1
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/index/open-weights"
    assert session.calls[1]["params"]["index_code"] == "000300.SH"
    assert session.calls[2]["params"]["fields"] == "*"
    with pytest.raises(ValueError, match="page_size must be between 1 and 10000"):
        client.options_minutes_kline(security_id="IO2701-C-4200.CFX", trade_date="20261225", page_size=10001)
    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.fzt_index_open_weights(index_code="000300.SH", trade_date=20261229, page_size=501)


def test_hk_financials_and_options_realtime():
    session = FakeSession(
        [
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {
                        "pageNum": 1,
                        "pageSize": 1,
                        "total": 3,
                        "pages": 3,
                        "records": [{"stock_code": "00700.HK", "operating_revenue": "751766000000.0000000000"}],
                    },
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {"pageNum": 1, "pageSize": 1, "total": 0, "pages": 0, "records": []},
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {"pageNum": 1, "pageSize": 1, "total": 0, "pages": 0, "records": []},
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": [
                        {
                            "security_id": "HO2701-C-2450.CFX",
                            "symbol": "HO2701-C-2450",
                            "exchange": "CFFEX",
                            "trade_date": "20261230",
                            "total": 1,
                            "items": [{"datetime": 1798594200000, "close": 12.0, "open_interest": 100}],
                        }
                    ],
                },
            ),
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": [
                        {
                            "security_id": "HO2701-C-2450.CFX",
                            "symbol": "HO2701-C-2450",
                            "exchange": "CFFEX",
                            "trade_date": "20261230",
                            "total": 1,
                            "items": [{"datetime": 1798560000000, "close": 12.0, "open_interest": 100}],
                        }
                    ],
                },
            ),
        ]
    )
    client = FtshareClient(api_key="test-key", session=session)
    inc = client.fzt_hk_financials_income_statement(
        stock_code="00700.HK",
        fields=["operating_revenue", "operating_profit"],
        page_size=1,
        as_dataframe=False,
    )
    client.fzt_hk_financials_cash_flow(
        stock_code="00700.HK",
        fields="operating_cash_flow,investing_cash_flow",
        page_size=1,
        as_dataframe=False,
    )
    client.fzt_hk_financials_balance_sheet(
        stock_code="00700.HK",
        fields="total_assets,total_liabilities,total_equity",
        page_size=1,
        as_dataframe=False,
    )
    client.options_realtime_minutes_kline(
        symbols=["HO2701-C-2450.CFX", "AG2702C11000.SHF"],
        as_dataframe=False,
    )
    client.options_realtime_daily_kline(
        symbols=["HO2701-C-2450.CFX", "AG2702C11000.SHF"],
        as_dataframe=False,
    )

    assert len(inc) == 1
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/hk-financials/income-statement"
    assert session.calls[0]["params"]["fields"] == "operating_revenue,operating_profit"
    assert session.calls[1]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/hk-financials/cash-flow"
    assert session.calls[2]["url"] == "https://ftai.chat/ftshare-gateway/fzt/data/hk-financials/balance-sheet"
    assert session.calls[3]["url"] == "https://ftai.chat/ftshare-gateway/options/realtime-minutes-kline"
    assert session.calls[3]["params"]["symbols"] == "HO2701-C-2450.CFX,AG2702C11000.SHF"
    assert session.calls[4]["url"] == "https://ftai.chat/ftshare-gateway/options/realtime-daily-kline"
    with pytest.raises(ValueError, match="page_size must be between 1 and 500"):
        client.fzt_hk_financials_income_statement(stock_code="00700.HK", page_size=501)


def test_alpha_factors_json_and_csv():
    session = FakeSession(
        [
            FakeResponse(
                200,
                {
                    "code": 200,
                    "message": "success",
                    "data": {
                        "family": "alpha101",
                        "variant": "recommended_v1.1",
                        "pageNum": 1,
                        "pageSize": 1,
                        "total": 1,
                        "pages": 1,
                        "records": [
                            {
                                "trade_date": "20261225",
                                "symbol": "000001.SZ",
                                "alpha101_001": 0.28357271095152603,
                            }
                        ],
                    },
                },
            ),
            FakeResponse(
                200,
                text="trade_date,symbol,alpha101_001\n20261225,000001.SZ,0.28357271095152603\n",
                json_error=True,
            ),
        ]
    )
    client = FtshareClient(api_key="test-key", session=session)
    rows = client.alpha_factors(
        family="alpha101",
        variant="recommended_v1.1",
        trade_date="20261225",
        symbol=["000001.SZ"],
        factors=["alpha101_001"],
        page_size=1,
        as_dataframe=False,
    )
    csv_text = client.alpha_factors(
        family="alpha101",
        trade_date="20261225",
        symbol="000001.SZ",
        factors="alpha101_001",
        format="csv",
    )

    assert len(rows) == 1
    assert rows[0]["alpha101_001"] == 0.28357271095152603
    assert session.calls[0]["url"] == "https://ftai.chat/ftshare-gateway/api/v2/market/data/alpha-factors"
    assert session.calls[0]["params"]["symbol"] == "000001.SZ"
    assert session.calls[0]["params"]["factors"] == "alpha101_001"
    assert csv_text.startswith("trade_date,symbol,alpha101_001\n")
    assert session.calls[1]["params"]["format"] == "csv"
    with pytest.raises(ValueError, match="page_size must be between 1 and 2000"):
        client.alpha_factors(family="alpha101", trade_date="20261225", page_size=2001)
    with pytest.raises(ValueError, match="does not support all_pages or limit"):
        client.alpha_factors(family="alpha101", trade_date="20261225", format="csv", all_pages=True)
