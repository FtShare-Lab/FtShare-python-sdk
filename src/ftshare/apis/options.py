"""Options market API methods grouped by ftshare-doc."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ..endpoints import ENDPOINTS
from ..params import symbols_to_csv_string


class OptionsApiMixin:
    """Endpoint methods for the options ftshare-doc topic."""

    def options_daily(
        self,
        security_id: Any | None = None,
        trade_date: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        exchange: Any | None = None,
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
        """期权日线行情.

        Endpoint: ``options/daily-kline``.
        Method: ``GET``.
        Documented endpoint: ``options_daily``.

        Args:
            security_id: 合约代码，带交易所后缀，如 ``10011425.SH``、``HO2612-C-2450.CFX`` (type: string; required: N).
            trade_date: 单个交易日，``YYYYMMDD`` 或 ``YYYY-MM-DD``；与日期区间互斥 (type: string; required: N).
            start_date: 起始交易日（含），``YYYYMMDD`` 或 ``YYYY-MM-DD``；必须与 ``end_date`` 成对传入 (type: string; required: N).
            end_date: 结束交易日（含），``YYYYMMDD`` 或 ``YYYY-MM-DD``；必须与 ``start_date`` 成对传入 (type: string; required: N).
            exchange: 交易所过滤：``SSE``、``SZSE``、``CFFEX``、``SHFE``、``DCE``、``CZCE``、``GFEX``、``INE``；不能单独作为过滤条件 (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum of 10000.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {
            'security_id': security_id,
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
            'exchange': exchange,
        }
        request_params.update(kwargs)
        path = ENDPOINTS['options_daily'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=10000,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_greeks(
        self,
        trade_date: Any | None = None,
        symbol: Any | None = None,
        symbols: Any | None = None,
        underlying: Any | None = None,
        exchange: Any | None = None,
        call_put: Any | None = None,
        since_date: Any | None = None,
        until_date: Any | None = None,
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
        """期权风险指标.

        Endpoint: ``options/greeks``.
        Method: ``GET``.
        Documented endpoint: ``options_greeks``.

        Args:
            trade_date: 交易日，``YYYYMMDD`` 或 ``YYYY-MM-DD``；截面模式必填，与 ``since_date``、``until_date`` 互斥 (type: string; required: N).
            symbol: 单个合约代码（8 位合约编码或合约简称），必须带 ``.SH`` 或 ``.SZ`` 后缀；时间序列模式与 ``symbols`` 二选一 (type: string; required: N).
            symbols: 批量合约代码，逗号分隔或重复查询键传参，去重后最多 20 个；必须带 ``.SH`` 或 ``.SZ`` 后缀；与 ``symbol`` 互斥 (type: string; required: N).
            underlying: 标的代码过滤，如 ``510050.SH``、``159915.SZ``；仅截面模式可用 (type: string; required: N).
            exchange: 交易所过滤：``SSE`` 或 ``SZSE``；不传时返回两个交易所的数据 (type: string; required: N).
            call_put: 认购/认沽方向：``C`` 或 ``P`` (type: string; required: N).
            since_date: 时间序列起始交易日（含），``YYYYMMDD`` 或 ``YYYY-MM-DD``；须搭配 ``symbol`` 或 ``symbols`` (type: string; required: N).
            until_date: 时间序列结束交易日（含），``YYYYMMDD`` 或 ``YYYY-MM-DD``；缺省为最新交易日，须搭配 ``symbol`` 或 ``symbols`` (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum of 10000.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {
            'trade_date': trade_date,
            'symbol': symbol,
            'symbols': symbols,
            'underlying': underlying,
            'exchange': exchange,
            'call_put': call_put,
            'since_date': since_date,
            'until_date': until_date,
        }
        request_params.update(kwargs)
        path = ENDPOINTS['options_greeks'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=10000,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_member_volume_position_rankings(
        self,
        series: Any | None = None,
        exchange: Any | None = None,
        trade_date: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """期权会员成交持仓排名.

        Endpoint: ``options/member-volume-position-rankings``.
        Method: ``GET``.
        Documented endpoint: ``options_member_volume_position_rankings``.

        Args:
            series: 标准排名系列（带市场后缀），如 ``510300.SH``、``SA2705.CZCE``、``IO2612.CFFEX``；与 ``exchange`` 必须且只能提供一个 (type: string; required: N).
            exchange: 交易所代码：``SSE``、``SZSE``、``DCE``、``CZCE``、``GFEX``、``CFFEX``、``SHFE``、``INE``；与 ``series`` 必须且只能提供一个 (type: string; required: N).
            trade_date: 交易日，``YYYYMMDD`` 或 ``YYYY-MM-DD``；不传时返回该交易所最近一个可用交易日 (type: string; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            服务端 ``data`` 为会员排名对象，包含 ``trade_date``、``exchange``、
            ``opt_type``、``unit``、``items``、``summaries`` 与可选的
            ``empty_reason``；SDK 默认提取 ``data.items`` 返回 DataFrame，
            ``as_dataframe=False`` 返回会员明细字典列表，``raw=True`` 返回完整响应。
        """
        request_params = {
            'series': series,
            'exchange': exchange,
            'trade_date': trade_date,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'options_member_volume_position_rankings',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_institution_volume_ranking(
        self,
        security_id: Any | None = None,
        exchange: Any | None = None,
        trade_date: Any | None = None,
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
        """期权机构成交量排名.

        Endpoint: ``options/institution-volume-ranking``.
        Method: ``GET``.
        Documented endpoint: ``options_institution_volume_ranking``.

        Args:
            security_id: 标的 ETF 代码，如 ``510300.SH``；仅接受 6 位代码加 ``.SH`` 或 ``.SZ`` 后缀 (type: string; required: N).
            exchange: 交易所过滤：``SSE`` 或 ``SZSE``；不能单独作为过滤条件 (type: string; required: N).
            trade_date: 单个交易日，``YYYYMMDD`` 或 ``YYYY-MM-DD``；与日期区间互斥 (type: string; required: N).
            start_date: 起始交易日（含）；必须与 ``end_date`` 成对传入 (type: string; required: N).
            end_date: 结束交易日（含）；必须与 ``start_date`` 成对传入 (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum of 10000.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {
            'security_id': security_id,
            'exchange': exchange,
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
        }
        request_params.update(kwargs)
        path = ENDPOINTS['options_institution_volume_ranking'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=10000,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_institution_position_ranking(
        self,
        security_id: Any | None = None,
        exchange: Any | None = None,
        trade_date: Any | None = None,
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
        """期权机构持仓量排名.

        Endpoint: ``options/institution-position-ranking``.
        Method: ``GET``.
        Documented endpoint: ``options_institution_position_ranking``.

        Args:
            security_id: 标的 ETF 代码，如 ``510050.SH``；仅接受 6 位代码加 ``.SH`` 或 ``.SZ`` 后缀 (type: string; required: N).
            exchange: 交易所过滤：``SSE`` 或 ``SZSE``；不能单独作为过滤条件 (type: string; required: N).
            trade_date: 单个交易日，``YYYYMMDD`` 或 ``YYYY-MM-DD``；与日期区间互斥 (type: string; required: N).
            start_date: 起始交易日（含）；必须与 ``end_date`` 成对传入 (type: string; required: N).
            end_date: 结束交易日（含）；必须与 ``start_date`` 成对传入 (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum of 10000.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {
            'security_id': security_id,
            'exchange': exchange,
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
        }
        request_params.update(kwargs)
        path = ENDPOINTS['options_institution_position_ranking'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=10000,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_market_daily(
        self,
        security_id: Any | None = None,
        trade_date: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        exchange: Any | None = None,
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
        """期权标的日成交持仓汇总.

        Endpoint: ``options/market-daily``.
        Method: ``GET``.
        Documented endpoint: ``options_market_daily``.

        Args:
            security_id: ETF 标的代码，如 ``510050.SH``、``159915.SZ``；仅接受 6 位代码加 ``.SH`` 或 ``.SZ`` 后缀 (type: string; required: N).
            trade_date: 单个交易日，``YYYYMMDD`` 或 ``YYYY-MM-DD``；与日期区间互斥 (type: string; required: N).
            start_date: 起始交易日（含）；可单独传入 (type: string; required: N).
            end_date: 结束交易日（含）；可单独传入 (type: string; required: N).
            exchange: 交易所过滤：``SSE`` 或 ``SZSE``；不能单独作为过滤条件 (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum of 10000.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {
            'security_id': security_id,
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
            'exchange': exchange,
        }
        request_params.update(kwargs)
        path = ENDPOINTS['options_market_daily'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=10000,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_market_monthly(
        self,
        month: Any | None = None,
        start_month: Any | None = None,
        end_month: Any | None = None,
        security_id: Any | None = None,
        exchange: Any | None = None,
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
        """期权标的月成交持仓汇总.

        Endpoint: ``options/market-monthly``.
        Method: ``GET``.
        Documented endpoint: ``options_market_monthly``.

        Args:
            month: 单个统计月份，``YYYYMM``；与 ``start_month``、``end_month`` 互斥 (type: string; required: N).
            start_month: 起始月份（含），``YYYYMM``；可单独传入 (type: string; required: N).
            end_month: 结束月份（含），``YYYYMM``；可单独传入 (type: string; required: N).
            security_id: ETF 标的代码，如 ``510050.SH``、``159915.SZ``；仅接受 6 位代码加 ``.SH`` 或 ``.SZ`` 后缀 (type: string; required: N).
            exchange: 交易所过滤：``SSE`` 或 ``SZSE``；不能单独作为过滤条件 (type: string; required: N).
            page: Page number, starting from 1. If omitted, the server default is used unless ``limit`` or ``all_pages`` is set.
            page_size: Rows per page. The SDK validates this against the endpoint-specific maximum of 10000.
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, raw JSON when ``raw=True``, or raw page
            payloads when multi-page fetching is used with ``raw=True``.
        """
        request_params = {
            'month': month,
            'start_month': start_month,
            'end_month': end_month,
            'security_id': security_id,
            'exchange': exchange,
        }
        request_params.update(kwargs)
        path = ENDPOINTS['options_market_monthly'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=10000,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_exercise_expiry(
        self,
        expiry_date: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        source_date: Any | None = None,
        security_id: Any | None = None,
        exchange: Any | None = None,
        call_put: Any | None = None,
        min_exercise_volume: Any | None = None,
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
        """期权到期行权数据.

        Endpoint: ``options/exercise-expiry``.
        Method: ``GET``.
        Documented endpoint: ``options_exercise_expiry``.

        ``fields`` is forwarded to the server (supports ``*`` for all columns; omitted returns default 7 columns).
        Response ``data`` includes ``data_status`` and ``warnings``.
        """
        request_params = {
            'expiry_date': expiry_date,
            'start_date': start_date,
            'end_date': end_date,
            'source_date': source_date,
            'security_id': security_id,
            'exchange': exchange,
            'call_put': call_put,
            'min_exercise_volume': min_exercise_volume,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['options_exercise_expiry']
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

    def options_exercise_daily(
        self,
        trade_date: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        security_id: Any | None = None,
        series: Any | None = None,
        product: Any | None = None,
        exchange: Any | None = None,
        call_put: Any | None = None,
        min_exercise_volume: Any | None = None,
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
        """期权行权日度数据.

        Endpoint: ``options/exercise-daily``.
        Method: ``GET``.
        Documented endpoint: ``options_exercise_daily``.

        ``fields`` is forwarded to the server (supports ``*`` for all columns; omitted returns default 10 columns).
        Response ``data`` includes ``data_status`` and ``warnings``.
        """
        request_params = {
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
            'security_id': security_id,
            'series': series,
            'product': product,
            'exchange': exchange,
            'call_put': call_put,
            'min_exercise_volume': min_exercise_volume,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['options_exercise_daily']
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

    def options_exercise_monthly(
        self,
        month: Any | None = None,
        start_month: Any | None = None,
        end_month: Any | None = None,
        series: Any | None = None,
        exchange: Any | None = None,
        product: Any | None = None,
        min_exercise_volume: Any | None = None,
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
        """期权行权月度汇总.

        Endpoint: ``options/exercise-monthly``.
        Method: ``GET``.
        Documented endpoint: ``options_exercise_monthly``.

        ``fields`` is forwarded to the server (supports ``*`` for all columns; omitted returns default 8 columns).
        Response ``data`` includes ``data_status`` and ``warnings``.
        """
        request_params = {
            'month': month,
            'start_month': start_month,
            'end_month': end_month,
            'series': series,
            'exchange': exchange,
            'product': product,
            'min_exercise_volume': min_exercise_volume,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['options_exercise_monthly']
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

    def options_minutes_kline(
        self,
        security_id: Any | None = None,
        trade_date: Any | None = None,
        start_date: Any | None = None,
        end_date: Any | None = None,
        exchange: Any | None = None,
        interval: Any | None = None,
        only_traded: bool | None = None,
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
        """期权历史分钟K线.

        Endpoint: ``options/minutes-kline``.
        Method: ``GET``.
        Documented endpoint: ``options_minutes_kline``.

        Coverage: all 8 exchanges (SSE, SZSE, CFFEX, SHFE, DCE, CZCE, GFEX, INE);
        default response includes 14 fields including ``open_interest``.
        ``fields`` is forwarded to the server as a comma-separated query parameter.
        """
        request_params = {
            'security_id': security_id,
            'trade_date': trade_date,
            'start_date': start_date,
            'end_date': end_date,
            'exchange': exchange,
            'interval': interval,
            'only_traded': only_traded,
        }
        request_params.update(kwargs)
        endpoint = ENDPOINTS['options_minutes_kline']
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

    def options_realtime_minutes_kline(
        self,
        symbols: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """期权实时分钟K线.

        Endpoint: ``options/realtime-minutes-kline``.
        Method: ``GET``.
        Documented endpoint: ``options_realtime_minutes_kline``.

        Args:
            symbols: 期权合约代码列表（1～20 个，带交易所后缀），支持字符串或序列 (type: array; required: Y).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.
        """
        request_params = {'symbols': symbols_to_csv_string(symbols)}
        request_params.update(kwargs)
        return self._call_endpoint(
            'options_realtime_minutes_kline',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def options_realtime_daily_kline(
        self,
        symbols: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """期权实时日K线.

        Endpoint: ``options/realtime-daily-kline``.
        Method: ``GET``.
        Documented endpoint: ``options_realtime_daily_kline``.

        Args:
            symbols: 期权合约代码列表（1～20 个，带交易所后缀），支持字符串或序列 (type: array; required: Y).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.
        """
        request_params = {'symbols': symbols_to_csv_string(symbols)}
        request_params.update(kwargs)
        return self._call_endpoint(
            'options_realtime_daily_kline',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )
