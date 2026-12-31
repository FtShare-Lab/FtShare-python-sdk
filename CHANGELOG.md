# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Updated `fzt_congress_trades` metadata, docstring, and API reference from `美国国会议员交易精选` (`美国国会议员交易精选.md`, 10-member curated list) to `美国国会议员交易披露明细` (`美国国会议员交易披露明细.md`, all currently collected non-empty member names).

## [1.0.26] - 2026-12-31

### Added

- Add `alpha_factors` (`GET /api/v2/market/data/alpha-factors`) supporting Alpha101 and Alpha191 factor queries with `max_page_size=2000` and `format="csv"` raw CSV output.

## [1.0.25] - 2026-12-30

### Added

- Add HK financials endpoints: `fzt_hk_financials_income_statement` (`GET /fzt/data/hk-financials/income-statement`), `fzt_hk_financials_cash_flow` (`GET /fzt/data/hk-financials/cash-flow`), and `fzt_hk_financials_balance_sheet` (`GET /fzt/data/hk-financials/balance-sheet`) with `max_page_size=500` and server-side `fields` forwarding.
- Add options realtime endpoints: `options_realtime_minutes_kline` (`GET /options/realtime-minutes-kline`) and `options_realtime_daily_kline` (`GET /options/realtime-daily-kline`).

### Changed

- Update `options_minutes_kline` docstring and `docs/API_REFERENCE.md` to reflect all 8 exchanges (including SSE/SZSE) and `open_interest` (14 fields).

## [1.0.24] - 2026-12-29

### Added

- Add `options_minutes_kline` (`GET /options/minutes-kline`) with `fields` forwarding and `max_page_size=10000`.
- Add `fzt_index_open_weights` (`GET /fzt/data/index/open-weights`) with `max_page_size=500`.

### Changed

- Update docstrings and API reference for `options_exercise_expiry`, `options_exercise_daily`, and `options_exercise_monthly` to reflect `data_status`, `warnings`, default column subsets, and `fields="*"`.

## [1.0.23] - 2026-12-28

### Added
- New LOF historical minute endpoints: `lof_minutes` (`GET /api/v2/market/data/lof_minutes`) and `lof_minutes_batch` (`GET /api/v2/market/data/lof_minutes/batch`).
- New options exercise endpoints: `options_exercise_expiry` (`GET /options/exercise-expiry`), `options_exercise_daily` (`GET /options/exercise-daily`), and `options_exercise_monthly` (`GET /options/exercise-monthly`) with `page_size` cap 10000 and server-side `fields` forwarding.

### Changed
- Noted Nasdaq 100 / S&P 500 constituent coverage in `fzt_us_financials_income_statement`, `fzt_us_financials_cash_flow`, and `fzt_us_financials_balance_sheet` docstrings.
- Updated `fzt_congress_trades` metadata and documentation title from `美国国会议员交易披露明细` to `美国国会议员交易精选` (`美国国会议员交易精选.md`), clarifying that the endpoint covers a fixed 10-member curated list.

## [1.0.22] - 2026-12-26

### Added
- New US congress & SEC financial endpoints: `fzt_congress_trades` (`GET /fzt/data/congress/trades`), `fzt_us_financials_income_statement` (`GET /fzt/data/us-financials/income-statement`), `fzt_us_financials_cash_flow` (`GET /fzt/data/us-financials/cash-flow`), and `fzt_us_financials_balance_sheet` (`GET /fzt/data/us-financials/balance-sheet`) with `page_size` cap 500. Added `forward_fields` support on `BaseClient` so server-side `fields` query projection works while preserving common report fields.
- New supply-chain endpoints: `fzt_supply_chain_chains`, `fzt_supply_chain_industries`, `fzt_supply_chain_companies`, `fzt_supply_chain_products`, `fzt_supply_chain_statistics`, `fzt_supply_chain_heat`, and `fzt_supply_chain_exposure` under `/fzt/data/supply-chain/*` with `page_size` cap 500.
- New macro reserves endpoint: `fzt_macro_reserves` (`GET /fzt/data/macro/reserves`) with `page_size` cap 500.

## [1.0.21] - 2026-12-24

### Added
- New LOF endpoints: `lof_candlesticks` (LOFK线, `GET /api/v1/market/data/lof-candlesticks`), `lof_candlesticks_batch` (批量LOFK线, `GET /api/v2/market/data/lof-candlesticks/batch`), `lof_realtime_minute_kline` (LOF实时分钟K线, `GET /api/v4/market/data/lof-realtime-minute-kline`), and `lof_realtime_day_kline` (LOF实时日K线, `GET /api/v4/market/data/lof-realtime-day-kline`), including a new `LofApiMixin` and `lof` endpoint registry.
- New options endpoints: `options_institution_volume_ranking` (期权机构成交量排名, `GET /options/institution-volume-ranking`), `options_institution_position_ranking` (期权机构持仓量排名, `GET /options/institution-position-ranking`), `options_market_daily` (期权标的日成交持仓汇总, `GET /options/market-daily`), and `options_market_monthly` (期权标的月成交持仓汇总, `GET /options/market-monthly`) with pagination up to 10000 rows per page.
- New futures endpoint: `futures_kline_pattern_annotations` (期货K线形态标注, `GET /api/v3/market/data/futures/kline-pattern-annotations`) with pagination up to 4000 rows per page.

## [1.0.20] - 2026-12-23

### Added
- New US stock latest-price endpoints: `us_lastprice_all` (美股最新价全市场行情, `GET /api/v1/market/data/us-lastprice/all`) and `us_lastprice_batch` (美股最新价批量行情, `GET /api/v1/market/data/us-lastprice/batch`).
- New futures endpoint: `a50_history_minute_kline` (A50历史分钟K线, `GET /api/v2/market/data/a50-history-minute-kline`) for historical SGX A50 minute K-lines with contract, millisecond range and limit filters.
- New options endpoints: `options_daily` (期权日线行情, `GET /options/daily-kline`), `options_greeks` (期权风险指标, `GET /options/greeks`) and `options_member_volume_position_rankings` (期权会员成交持仓排名, `GET /options/member-volume-position-rankings`).
- New futures endpoint: `a50_realtime_minute_kline` (A50实时分钟K线, `GET /api/v4/market/data/a50-realtime-minute-kline`) for current SGX trading-day real-time minute K-lines.
- New US dark-pool endpoints: `usdark_symbols` (暗盘标的列表), `usdark_stock_intraday` (暗盘分时), `usdark_stock_candlesticks` (暗盘历史日K线), and `usdark_stock_minutes` (暗盘历史分钟K线), including pagination, intraday filtering, daily candles, and grouped minute-candle responses.
- New stock endpoints: `auction_summary` (竞价汇总) for daily auction turnover and advance/decline summaries, and `abnormal_trading_details_full` (龙虎榜个股全量明细) for paginated reason-group records with nested top buyer/seller seats.
- New sector knowledge endpoints: `sector_knowledge_facts` (板块事实检索) and `sector_knowledge_insights` (板块洞察检索) with keyword/expression, category, date, score and sort filters plus pagination; `sector_knowledge_sectors` (板块描述列表) and `sector_knowledge_search_options` (板块知识检索选项) for name and enum discovery.
- New `futures_dominant_mapping` (期货主力合约映射) endpoint returning each exchange/variety's dominant contract for a trade date, with the `v1`–`v4` rule selection.
- New limit-up and sentiment endpoints: `limit_ladder_daily` (连板天梯明细), `limit_ladder_summary` (连板天梯汇总) and `market_sentiment` (市场情绪) for daily limit-up tiers, board distribution, promotion/break rates and previous-day limit-up performance.
- New Hong Kong announcement endpoints: `hk_market_announcements` (港股公告列表) and `hk_periodic_announcements` (港股定期公告列表) with category, date and pagination filters.
- New parsed research report endpoints: `parsed_stock_reports` / `parsed_industry_reports` list, `_preview` for content preview and `_download` for ZIP packages with `ETag` conditional download.

### Changed
- `fut_wsr` and `fut_weekly_detail` now enforce the updated 4000-row `page_size` cap, and `eastmoney_futures_strange` documentation reflects the 13th `member_positions` panel.
- `limit_ladder_daily`, `limit_ladder_summary`, `market_sentiment`, `hk_market_announcements`, and `hk_periodic_announcements` now use their documented `v1` routes.
- Renamed request parameters to the current contracts: `futures_code` for `member_build_process`, `member_position_ranking`, `ft_limit`, and `fut_settle`; `stock_code` for the affected stock/AH endpoints; `board_code`/`index_code` for TDX boards; and `stock_name` for TDX constituents. `stk_surv`, `stk_shock`, and `stk_alert_broker` now enforce the documented 1000-row page cap.
- Removed the unsupported `report_type` list filter from `parsed_stock_reports`; parsed stock/industry report URLs are now documented as relative paths that may be `null` in list rows, and previews include `analyst_names` and `page_count`.
- `ashare_news_sentiment_factors` now accepts the documented single-day `date` parameter; `start_date`/`end_date` must be passed together and span no more than 31 days, and omitting all dates queries the current prediction day.
- `ashare_rating_factor_snapshot` is now paginated (`page`/`page_size` with the documented 500-row cap, plus `limit`/`all_pages`/`max_pages`); `trade_code` is optional for full-market queries and `top_k` is capped at 10 by the service.

### Fixed
- `report_announcement_summary` now unwraps its single `data` object consistently, including the documented `stock_code` and `stock_name` fields.
- `stock_factor` response examples and fixtures now use the current `stock_code` security-code field (the request parameter remains `symbol`).
- Synchronized response/docstring details for auction results, market sentiment dates, member volume rankings, optional SW industry levels, and stock unlock queries.
- 24 paginated endpoints exposed only `page`/`page_size`; they now also accept `limit`, `all_pages`, and `max_pages`.
- `bse_mapping` endpoint metadata now records its `page`/`page_size` parameters and documented 500-row page cap.
- Documented per-endpoint `page_size` caps (up to 4000) are now validated client-side.
- `tdx_board_daily`/`tdx_board_index`/`tdx_board_members` exposed the dead parameters `idx_name`/`idx_type`/`idx_type_code`; they are now `board_name`/`board_type`/`board_type_code`, which the service actually honors. The three endpoints also document their full parameter set and enforce the documented 1000-row page cap.
- `limit_event_timeline_3s` exposed only `symbol`/`trade_date`; it now records its documented `page`/`page_size` parameters and accepts `limit`, `all_pages`, and `max_pages`, with the documented 200-row page cap.
- `etf_pcf_infos` referenced the non-existent doc `ETF-PCF信息.md`; corrected to `ETF申赎清单.md`.
- `ashare_rating_factor_snapshot` referenced the non-existent doc `A股相关性Top-K.md`; corrected to `A股相关性 Top-K.md`.
- `goodwill_industry` declared `page`/`page_size` although the service ignores both and returns every industry in one response, which made `all_pages=True` re-fetch the same rows forever. The endpoint now exposes only its documented `date` parameter.

## [1.0.19] - 2026-12-22

### Fixed
- `stock_realtime_list` now validates `board` against the service-supported `star`, `chi-next`, and `new` routes, rejecting unsupported values before sending a request.
- Distinguish the DAEC realtime stock list from the fixed-board stock list in endpoint titles and API documentation.
- Remove the duplicate `limit_up_briefs` endpoint definition and add AST checks for duplicate dictionary keys across endpoint registries.

## [0.1.1] - 2026-06-29

### Changed
- Default `base_url` changed from `https://market.ft.tech/data/` to `https://ftai.chat/ftshare-gateway/`.
- Endpoint and API mixin registries are now split by `ftshare-doc/api-doc` topic.
- SDK coverage updated to 179 market-data endpoints.

## [0.1.0] - 2026-06-23

### Added
- First public release of the `ftshare` Python SDK.
- Synchronous client (`ftshare.market_api`) returning pandas `DataFrame` by default.
- 176 market-data endpoints generated from the API documentation.
- Field selection (`fields`), pagination (`page`/`page_size`/`limit`/`all_pages`), and `raw`/`as_dataframe` return controls.
- MIT license and open-source project scaffolding (`.gitignore`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, CI workflow).
