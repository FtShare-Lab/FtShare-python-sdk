"""LOF API methods grouped by ftshare-doc."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ..endpoints import ENDPOINTS
from ..params import symbols_to_csv_string


class LofApiMixin:
    """Endpoint methods for the lof ftshare-doc topic."""

    def lof_candlesticks(
        self,
        symbol: Any | None = None,
        interval_unit: Any | None = None,
        adjust_kind: Any | None = None,
        since_ts_millis: Any | None = None,
        until_ts_millis: Any | None = None,
        limit: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """LOFK线.

        Endpoint: ``api/v1/market/data/lof-candlesticks``.
        Method: ``GET``.
        Documented endpoint: ``lof_candlesticks``.

        Args:
            symbol: LOF 代码，如 ``161725.SZ``、``501018.SH``；支持带后缀及可推断交易所的六码裸代码 (type: string; required: Y).
            interval_unit: 周期单位：``day`` / ``week`` / ``month`` / ``year``，大小写不敏感 (type: string; required: Y).
            adjust_kind: 复权类型：``none``（默认，不复权）/ ``forward``（前复权）/ ``backward``（后复权） (type: string; required: N).
            since_ts_millis: 开始时间戳，单位毫秒；与 ``until_ts_millis`` 的跨度不超过 12 个自然月 (type: integer; required: Y).
            until_ts_millis: 结束时间戳，单位毫秒 (type: integer; required: Y).
            limit: 返回条数上限；传入时返回范围内最新的 N 根 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``.
        """
        request_params = {
            'symbol': symbol,
            'interval_unit': interval_unit,
            'adjust_kind': adjust_kind,
            'since_ts_millis': since_ts_millis,
            'until_ts_millis': until_ts_millis,
            'limit': limit,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'lof_candlesticks',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def lof_candlesticks_batch(
        self,
        symbols: Any | None = None,
        interval_unit: Any | None = None,
        adjust_kind: Any | None = None,
        since_ts_millis: Any | None = None,
        until_ts_millis: Any | None = None,
        limit: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """批量LOFK线.

        Endpoint: ``api/v2/market/data/lof-candlesticks/batch``.
        Method: ``GET``.
        Documented endpoint: ``lof_candlesticks_batch``.

        Args:
            symbols: 逗号分隔的 LOF 代码列表；每项须带交易所后缀，去重后 1–20 个 (type: string; required: Y).
            interval_unit: 周期单位：``day`` / ``week`` / ``month`` / ``year``，大小写不敏感 (type: string; required: Y).
            adjust_kind: 复权类型：``none``（默认，不复权）/ ``forward``（前复权）/ ``backward``（后复权） (type: string; required: N).
            since_ts_millis: 开始时间戳，单位毫秒；与 ``limit`` 至少提供一个 (type: integer; required: N).
            until_ts_millis: 结束时间戳，单位毫秒 (type: integer; required: Y).
            limit: 每只标的返回条数上限，取值 1–1000 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``.
        """
        request_params = {
            'symbols': symbols_to_csv_string(symbols),
            'interval_unit': interval_unit,
            'adjust_kind': adjust_kind,
            'since_ts_millis': since_ts_millis,
            'until_ts_millis': until_ts_millis,
            'limit': limit,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'lof_candlesticks_batch',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def lof_minutes(
        self,
        symbol: Any | None = None,
        interval_value: Any | None = None,
        adjust_kind: Any | None = None,
        since_ts_millis: Any | None = None,
        until_ts_millis: Any | None = None,
        limit: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """LOF历史分钟行情.

        Endpoint: ``api/v2/market/data/lof_minutes``.
        Method: ``GET``.
        Documented endpoint: ``lof_minutes``.

        Args:
            symbol: LOF 代码，须带交易所短后缀，如 ``161725.SZ``、``501018.SH`` (type: string; required: Y).
            interval_value: 分钟周期，取值 ``1``、``5``、``15``、``30``、``60``；缺省为 ``1`` (type: integer; required: N).
            adjust_kind: 复权类型：``none``（默认，不复权）/ ``forward``（前复权）/ ``backward``（后复权） (type: string; required: N).
            since_ts_millis: 开始时间戳，单位毫秒；跨度不超过 30 个北京时间自然日 (type: integer; required: Y).
            until_ts_millis: 结束时间戳，单位毫秒 (type: integer; required: Y).
            limit: 返回条数上限，取值 1–1000，返回范围内最新的 N 根 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``.
        """
        request_params = {
            'symbol': symbol,
            'interval_value': interval_value,
            'adjust_kind': adjust_kind,
            'since_ts_millis': since_ts_millis,
            'until_ts_millis': until_ts_millis,
            'limit': limit,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'lof_minutes',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def lof_minutes_batch(
        self,
        symbols: Any | None = None,
        interval_value: Any | None = None,
        adjust_kind: Any | None = None,
        since_ts_millis: Any | None = None,
        until_ts_millis: Any | None = None,
        limit: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """批量LOF历史分钟行情.

        Endpoint: ``api/v2/market/data/lof_minutes/batch``.
        Method: ``GET``.
        Documented endpoint: ``lof_minutes_batch``.

        Args:
            symbols: 逗号分隔的 LOF 代码列表；每项须带交易所后缀，去重后 1–20 个 (type: string; required: Y).
            interval_value: 分钟周期，取值 ``1``、``5``、``15``、``30``、``60``；缺省为 ``1`` (type: integer; required: N).
            adjust_kind: 复权类型：``none``（默认，不复权）/ ``forward``（前复权）/ ``backward``（后复权） (type: string; required: N).
            since_ts_millis: 开始时间戳，单位毫秒；与 ``limit`` 至少提供一个 (type: integer; required: N).
            until_ts_millis: 结束时间戳，单位毫秒 (type: integer; required: Y).
            limit: 每只标的返回条数上限，取值 1–1000 (type: integer; required: N).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``.
        """
        request_params = {
            'symbols': symbols_to_csv_string(symbols),
            'interval_value': interval_value,
            'adjust_kind': adjust_kind,
            'since_ts_millis': since_ts_millis,
            'until_ts_millis': until_ts_millis,
            'limit': limit,
        }
        request_params.update(kwargs)
        return self._call_endpoint(
            'lof_minutes_batch',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def lof_realtime_minute_kline(
        self,
        symbols: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """LOF实时分钟K线.

        Endpoint: ``api/v4/market/data/lof-realtime-minute-kline``.
        Method: ``GET``.
        Documented endpoint: ``lof_realtime_minute_kline``.

        Args:
            symbols: 逗号分隔的 LOF 代码列表，单次 1 至 20 个 (type: string; required: Y).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``.
        """
        request_params = {'symbols': symbols_to_csv_string(symbols)}
        request_params.update(kwargs)
        return self._call_endpoint(
            'lof_realtime_minute_kline',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )

    def lof_realtime_day_kline(
        self,
        symbols: Any | None = None,
        *,
        raw: bool = False,
        fields: Sequence[str] | str | None = None,
        as_dataframe: bool = True,
        **kwargs: Any,
    ) -> Any:
        """LOF实时日K线.

        Endpoint: ``api/v4/market/data/lof-realtime-day-kline``.
        Method: ``GET``.
        Documented endpoint: ``lof_realtime_day_kline``.

        Args:
            symbols: 逗号分隔的 LOF 代码列表，至少传入 1 个标的 (type: string; required: Y).
            raw: Return the decoded JSON payload without tabular extraction.
            fields: Optional field list or comma-separated field string applied after extraction.
            as_dataframe: Return a pandas ``DataFrame`` by default; set to ``False`` for Python rows.
            **kwargs: Extra request parameters forwarded unchanged.

        Returns:
            A pandas ``DataFrame`` by default, Python rows when
            ``as_dataframe=False``, or raw JSON when ``raw=True``.
        """
        request_params = {'symbols': symbols_to_csv_string(symbols)}
        request_params.update(kwargs)
        return self._call_endpoint(
            'lof_realtime_day_kline',
            raw=raw,
            fields=fields,
            as_dataframe=as_dataframe,
            **request_params,
        )
