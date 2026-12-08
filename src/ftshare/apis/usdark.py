"""US dark-pool market API methods grouped by ftshare-doc."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ..endpoints import ENDPOINTS


class UsdarkApiMixin:
    """Endpoint methods for the usdark ftshare-doc topic."""

    def usdark_symbols(
        self,
        page: int | None = None,
        page_size: int | None = None,
        market: Any | None = None,
        q: Any | None = None,
        limit: int | None = None,
        all_pages: bool = False,
        max_pages: int | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """暗盘标的列表.

        Endpoint: ``api/v1/market/data/usdark/symbols``.
        Method: ``GET``.
        Documented endpoint: ``usdark_symbols``.

        Args:
            page: 页码，从 1 开始，默认 1 (type: integer; required: N).
            page_size: 每页条数，默认 50，范围 1～200 (type: integer; required: N).
            market: 市场过滤，支持 EQUITY、HK_EQUITY、KR_EQUITY、TW_EQUITY、CN_EQUITY、COMMODITY、FX、PREMARKET (type: string; required: N).
            q: 按对外 symbol 前缀搜索，大小写不敏感 (type: string; required: N).
            limit: Maximum number of rows to return. The SDK may fetch multiple pages to satisfy this limit.
            all_pages: Fetch and combine pages until the server reports the last page.
            max_pages: Optional safety cap for ``all_pages``.
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged. Useful when the service adds parameters before the SDK is regenerated.

        Returns:
            服务端 ``data`` 为包含 ``page``、``page_size``、``total_pages``、
            ``total_items`` 和 ``items`` 的分页对象；SDK 默认提取 ``data.items``，
            返回 DataFrame，或在 ``as_dataframe=False`` 时返回标的字典列表。
            ``raw=True`` 返回完整响应。``onboard_date``、``first_bar`` 和
            ``last_bar`` 均按北京时间（UTC+8）解释，首末分钟时间为分钟 K 开始时间。
        """
        request_params = {'market': market, 'q': q}
        request_params.update(kwargs)
        path = ENDPOINTS['usdark_symbols'].path
        return self.get_paginated(
            path,
            page=page,
            page_size=page_size,
            limit=limit,
            all_pages=all_pages,
            max_pages=max_pages,
            max_page_size=200,
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def usdark_stock_intraday(
        self,
        symbol: Any | None = None,
        range: Any | None = None,
        days: Any | None = None,
        ts_ms: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """暗盘分时.

        Endpoint: ``api/v4/market/data/usdark/stock-intraday``.
        Method: ``GET``.
        Documented endpoint: ``usdark_stock_intraday``.

        Args:
            symbol: 暗盘标的代码，支持裸 base 代码或原生 USDT 合约代码 (type: string; required: Y).
            range: Today（当日）或 FiveDays（当日及此前 4 个北京时间自然日），默认 FiveDays；days 存在时不生效 (type: string; required: N).
            days: 查询最近 1～5 个北京时间自然日，1 表示当日；优先于 range (type: integer; required: N).
            ts_ms: 分时输出过滤起点，Unix 毫秒时间戳（UTC 时间轴）；不影响当天累计成交量额，不能晚于当前时间 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged. Useful when the service adds parameters before the SDK is regenerated.

        Returns:
            服务端 ``data`` 为按时间升序排列的分时点数组，字段包括 ``symbol``、
            ``name_cn``、``ts_ms``、``price``、``avg_price``、``volume`` 和
            ``turnover``；SDK 默认返回 DataFrame，``as_dataframe=False`` 返回点字典列表，
            ``raw=True`` 返回完整响应。分时按北京时间自然日切分，累计成交量额从当天
            零点开始；``ts_ms`` 是 UTC 时间轴上的分钟起点，北京时间展示需按 UTC+8 转换。
        """
        request_params = {'symbol': symbol, 'range': range, 'days': days, 'ts_ms': ts_ms}
        request_params.update(kwargs)
        return self._call_endpoint(
            'usdark_stock_intraday',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def usdark_stock_candlesticks(
        self,
        symbol: Any | None = None,
        interval_unit: Any | None = None,
        until_ts_millis: Any | None = None,
        since_ts_millis: Any | None = None,
        adjust_kind: Any | None = None,
        limit: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """暗盘历史日K线.

        Endpoint: ``api/v1/market/data/usdark/stock-candlesticks``.
        Method: ``GET``.
        Documented endpoint: ``usdark_stock_candlesticks``.

        Args:
            symbol: 暗盘标的代码，支持裸 base 代码或原生 USDT 合约代码 (type: string; required: Y).
            interval_unit: 周期单位，一期仅支持 day，大小写不敏感 (type: string; required: Y).
            until_ts_millis: 查询终点，Unix 毫秒时间戳（UTC 时间轴），按北京时间自然日解释且包含终点日期 (type: integer; required: Y).
            since_ts_millis: 查询起点，Unix 毫秒时间戳（UTC 时间轴），按北京时间自然日解释；与 limit 至少提供一个 (type: integer; required: N).
            adjust_kind: 复权类型，仅支持 none 或省略，大小写不敏感 (type: string; required: N).
            limit: 返回最新 N 根日 K，范围 1～1000 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged. Useful when the service adds parameters before the SDK is regenerated.

        Returns:
            服务端 ``data`` 为日 K 数组，字段包括 ``symbol``、``name_cn``、开高低收、
            ``ts_millis``、``ts_millis_open``、``turnover`` 和 ``volume``；SDK 默认返回
            DataFrame，``as_dataframe=False`` 返回 K 线字典列表，``raw=True`` 返回完整响应。
            日 K 按北京时间自然日聚合，``ts_millis_open`` 和 ``ts_millis`` 分别是当天
            00:00:00.000 与 23:59:59.999 对应的 UTC Unix 毫秒时间戳；查询跨度最多
            12 个北京时间自然月。
        """
        request_params = {
            'symbol': symbol,
            'interval_unit': interval_unit,
            'until_ts_millis': until_ts_millis,
            'since_ts_millis': since_ts_millis,
            'adjust_kind': adjust_kind,
            'limit': limit,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'usdark_stock_candlesticks',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def usdark_stock_minutes(
        self,
        symbol: Any | None = None,
        since_ts_millis: Any | None = None,
        until_ts_millis: Any | None = None,
        interval_value: Any | None = None,
        adjust_kind: Any | None = None,
        limit: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """暗盘历史分钟K线.

        Endpoint: ``api/v2/market/data/usdark/stock_minutes``.
        Method: ``GET``.
        Documented endpoint: ``usdark_stock_minutes``.

        Args:
            symbol: 暗盘标的代码，支持裸 base 代码或原生 USDT 合约代码 (type: string; required: Y).
            since_ts_millis: 查询起点，Unix 毫秒时间戳（UTC 时间轴），按精确毫秒过滤 (type: integer; required: Y).
            until_ts_millis: 查询终点，Unix 毫秒时间戳（UTC 时间轴），按精确毫秒过滤 (type: integer; required: Y).
            interval_value: 分钟周期，支持 1、5、15、30、60，默认 1 (type: integer; required: N).
            adjust_kind: 复权类型，仅支持 none 或省略，大小写不敏感 (type: string; required: N).
            limit: 返回区间内最新的 N 根，范围 1～1000 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged. Useful when the service adds parameters before the SDK is regenerated.

        Returns:
            服务端 ``data`` 为按标的分组数组，每组包含 ``symbol``、``name_cn``、
            ``total`` 和按 ``ts_millis_open`` 升序排列的 ``items`` K 线数组；SDK 默认返回
            分组 DataFrame，``as_dataframe=False`` 原样返回分组字典列表，``raw=True``
            返回完整响应。所有时间戳均为 UTC Unix 毫秒时间戳，``ts_millis_open`` 是
            K 线开始时间，``ts_millis`` 是结束时间；查询跨度最多 30 个北京时间自然日。
        """
        request_params = {
            'symbol': symbol,
            'since_ts_millis': since_ts_millis,
            'until_ts_millis': until_ts_millis,
            'interval_value': interval_value,
            'adjust_kind': adjust_kind,
            'limit': limit,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'usdark_stock_minutes',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )
