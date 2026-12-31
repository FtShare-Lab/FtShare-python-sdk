"""US market API methods grouped by ftshare-doc."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ..endpoints import ENDPOINTS


class UsApiMixin:
    """Endpoint methods for the us ftshare-doc topic."""

    def eastmoney_us_stock_list(
        self,
        refresh: Any | None = None,
        page: int | None = None,
        page_size: int | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """东方财富美股列表.

        Endpoint: ``api/v1/market/data/eastmoney-us-stock-list``.
        Method: ``GET``.
        Documented endpoint: ``eastmoney_us_stock_list``.

        Args:
            refresh: 为 true 时刷新列表数据 (type: bool; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged. Useful when the service adds parameters before the SDK is regenerated.
        """
        request_params = {'refresh': refresh}
        request_params.update(kwargs)
        path = ENDPOINTS['eastmoney_us_stock_list'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def eastmoney_us_stock_daily_ohlc(
        self,
        stock_code: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        page: int | None = None,
        page_size: int | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """东方财富美股日OHLC.

        Endpoint: ``api/v1/market/data/eastmoney-us-stock-daily-ohlc``.
        Method: ``GET``.
        Documented endpoint: ``eastmoney_us_stock_daily_kline``.

        Args:
            stock_code: 股票代码，如 AAPL (type: string; required: Y).
            start_date: 起始日期（含），YYYY-MM-DD 或 YYYYMMDD；不传从最早开始 (type: string; required: N).
            end_date: 截止日期（含），YYYY-MM-DD 或 YYYYMMDD；不传到最晚 (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged. Useful when the service adds parameters before the SDK is regenerated.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {'stock_code': stock_code, 'start_date': start_date, 'end_date': end_date}
        request_params.update(kwargs)
        path = ENDPOINTS['eastmoney_us_stock_daily_ohlc'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def us_lastprice_all(
        self,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """美股最新价全市场行情.

        Endpoint: ``api/v1/market/data/us-lastprice/all``.
        Method: ``GET``.
        Documented endpoint: ``us_lastprice_all``.

        Args:
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``. 服务端返回
            最新交易日全部美股标的的最新价数组，数据通过公开渠道获取，无数据时为空数组。
        """
        return self._call_endpoint(
            'us_lastprice_all',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **kwargs,
        )

    def us_lastprice_batch(
        self,
        symbols: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """美股最新价批量行情.

        Endpoint: ``api/v1/market/data/us-lastprice/batch``.
        Method: ``GET``.
        Documented endpoint: ``us_lastprice_batch``.

        Args:
            symbols: 美股代码列表，支持逗号分隔、重复参数和 URL 编码 JSON 字符串数组，例如 ``AAPL,MSFT``；去除首尾空格并转为大写后按首次出现顺序去重，1～20 个；单个代码不超过 20 字符，仅含字母、数字、点、连字符且首字符为字母或数字 (type: string; required: Y).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``. 服务端按
            请求标的顺序返回有数据的标的最新价数组，数据通过公开渠道获取，无命中时为空数组。
        """
        request_params = {'symbols': symbols}
        request_params.update(kwargs)
        return self._call_endpoint(
            'us_lastprice_batch',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def fzt_congress_trades(
        self,
        member_name: Any | None = None,
        stock_code: Any | None = None,
        chamber: Any | None = None,
        owner_type: Any | None = None,
        transaction_type: Any | None = None,
        trade_date: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        filing_date: Any | None = None,
        filing_start_date: Any | None = None,
        filing_end_date: Any | None = None,
        page: int | None = None,
        page_size: int | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """美国国会议员交易披露明细（覆盖当前已收录的全部非空议员姓名）.

        Endpoint: ``fzt/data/congress/trades``.
        Method: ``GET``.
        Documented endpoint: ``fzt_congress_trades``.
        """
        request_params = {
            'member_name': member_name,
            'stock_code': stock_code,
            'chamber': chamber,
            'owner_type': owner_type,
            'transaction_type': transaction_type,
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
            'filing_date': filing_date,
            'filing_start_date': filing_start_date,
            'filing_end_date': filing_end_date,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['fzt_congress_trades']
        return self.get_paginated(
            endpoint.path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=endpoint.max_page_size,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def fzt_us_financials_income_statement(
        self,
        stock_code: Any | None = None,
        fiscal_year: Any | None = None,
        report_type: Any | None = None,
        period_end: Any | None = None,
        basis: Any | None = None,
        period_end_from: Any | None = None,
        period_end_to: Any | None = None,
        filed_through: Any | None = None,
        report_currency: Any | None = None,
        revision: Any | None = None,
        fields: Sequence[str] | str | None = None,
        page: int | None = None,
        page_size: int | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """美股SEC利润表.

        Endpoint: ``fzt/data/us-financials/income-statement``.
        Method: ``GET``.
        Documented endpoint: ``fzt_us_financials_income_statement``.

        Coverage: Nasdaq 100 or S&P 500 constituents.
        ``fields`` is forwarded to the server as a comma-separated query parameter
        so requested financial metrics are returned alongside common report fields.
        """
        request_params = {
            'stock_code': stock_code,
            'fiscal_year': fiscal_year,
            'report_type': report_type,
            'period_end': period_end,
            'basis': basis,
            'period_end_from': period_end_from,
            'period_end_to': period_end_to,
            'filed_through': filed_through,
            'report_currency': report_currency,
            'revision': revision,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['fzt_us_financials_income_statement']
        return self.get_paginated(
            endpoint.path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=endpoint.max_page_size,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            forward_fields=True,
            **request_params,
        )

    def fzt_us_financials_cash_flow(
        self,
        stock_code: Any | None = None,
        fiscal_year: Any | None = None,
        report_type: Any | None = None,
        period_end: Any | None = None,
        basis: Any | None = None,
        period_end_from: Any | None = None,
        period_end_to: Any | None = None,
        filed_through: Any | None = None,
        report_currency: Any | None = None,
        revision: Any | None = None,
        fields: Sequence[str] | str | None = None,
        page: int | None = None,
        page_size: int | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """美股SEC现金流量表.

        Endpoint: ``fzt/data/us-financials/cash-flow``.
        Method: ``GET``.
        Documented endpoint: ``fzt_us_financials_cash_flow``.

        Coverage: Nasdaq 100 or S&P 500 constituents.
        ``fields`` is forwarded to the server as a comma-separated query parameter
        so requested financial metrics are returned alongside common report fields.
        """
        request_params = {
            'stock_code': stock_code,
            'fiscal_year': fiscal_year,
            'report_type': report_type,
            'period_end': period_end,
            'basis': basis,
            'period_end_from': period_end_from,
            'period_end_to': period_end_to,
            'filed_through': filed_through,
            'report_currency': report_currency,
            'revision': revision,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['fzt_us_financials_cash_flow']
        return self.get_paginated(
            endpoint.path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=endpoint.max_page_size,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            forward_fields=True,
            **request_params,
        )

    def fzt_us_financials_balance_sheet(
        self,
        stock_code: Any | None = None,
        fiscal_year: Any | None = None,
        report_type: Any | None = None,
        period_end: Any | None = None,
        basis: Any | None = None,
        period_end_from: Any | None = None,
        period_end_to: Any | None = None,
        filed_through: Any | None = None,
        report_currency: Any | None = None,
        revision: Any | None = None,
        fields: Sequence[str] | str | None = None,
        page: int | None = None,
        page_size: int | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """美股SEC资产负债表.

        Endpoint: ``fzt/data/us-financials/balance-sheet``.
        Method: ``GET``.
        Documented endpoint: ``fzt_us_financials_balance_sheet``.

        Coverage: Nasdaq 100 or S&P 500 constituents.
        ``fields`` is forwarded to the server as a comma-separated query parameter
        so requested financial metrics are returned alongside common report fields.
        """
        request_params = {
            'stock_code': stock_code,
            'fiscal_year': fiscal_year,
            'report_type': report_type,
            'period_end': period_end,
            'basis': basis,
            'period_end_from': period_end_from,
            'period_end_to': period_end_to,
            'filed_through': filed_through,
            'report_currency': report_currency,
            'revision': revision,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['fzt_us_financials_balance_sheet']
        return self.get_paginated(
            endpoint.path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=endpoint.max_page_size,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            forward_fields=True,
            **request_params,
        )
