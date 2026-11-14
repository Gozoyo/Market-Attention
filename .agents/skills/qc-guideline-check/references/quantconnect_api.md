# QuantConnect API notes

Base URL `https://www.quantconnect.com/api/v2`. Every call is a `POST` with a JSON body. Official reference: https://www.quantconnect.com/docs/v2/cloud-platform/api-reference

## Authentication

Every request carries two headers, built from the user ID and API token on https://www.quantconnect.com/settings/:

```
Timestamp: <unix seconds>
Authorization: Basic base64("<user_id>:" + sha256_hex("<api_token>:<unix seconds>"))
```

The hash is only valid for a short time, so a fresh header is built for each request. HTTP 401 means wrong credentials or a badly wrong system clock. `python scripts/qc_check.py auth` calls `/authenticate` to test them.

Every response has `success` (bool) and `errors` (list). The script treats `success: false` as an error and retries HTTP 429 and 5xx responses with backoff (4, 8, 16, 32 seconds).

## Endpoints used

| Step | Endpoint | Body | Used from the response |
| --- | --- | --- | --- |
| Check credentials | `authenticate` | `{}` | `success` |
| New project (`--strategy` without `--project-id`) | `projects/create` | `name`, `language: "Py"`, optional `organizationId` | `projects[0].projectId` |
| Read code | `files/read` | `projectId` | `files[].name`, `files[].content` |
| Upload / set dates | `files/update`, falling back to `files/create` | `projectId`, `name`, `content` | `success` |
| Compile | `compile/create`, then poll `compile/read` | `projectId` (+ `compileId`) | `compileId`, `state`: `InQueue`, `BuildSuccess`, `BuildError`; `logs` |
| Start backtest | `backtests/create` | `projectId`, `compileId`, `backtestName` | `backtest.backtestId` |
| Wait for backtest | `backtests/read` (every 10 s) | `projectId`, `backtestId` | `backtest.completed`, `status` (`In Queue...`, `In Progress...`, `Completed.`, `Runtime Error`), `error`, `stacktrace`, `progress`, `statistics` |
| Equity curve | `backtests/chart/read` | `projectId`, `backtestId`, `name: "Strategy Equity"`, `count`, `start`, `end` (unix seconds) | `chart.series.Equity.values`; a `{"status": "loading"}` reply means the chart is still being generated, so poll again |
| Live paper trading | `live/list` (falls back to `live/read`) | `projectId` | `live[].launched`, `stopped`, `status`, `deployId`, `brokerage` |

## The `period_config` convention

The API has no way to override a backtest's start date, end date, or cash: those are set in the algorithm's `initialize`. Before each period the script overwrites one project file, `period_config.py`:

```python
from datetime import datetime

PERIOD_ID = 'oos_a'
START = datetime(2024, 1, 1)
END = datetime(2024, 7, 1)
CASH = 10000000
```

and the strategy uses it:

```python
import period_config

self.set_start_date(period_config.START)
self.set_end_date(period_config.END)
self.set_cash(period_config.CASH)
```

All other files stay untouched. The script hashes every project file except `period_config.py` and notebooks before running. That hash is stored with each result, and the "same code" requirement passes only when every period has the same hash. Cached results are reused only when the hash and the dates match, so editing the strategy re-runs every period automatically.

## Practical limits

- Backtests on one account run one after another. A free account has a single backtest node, so the six periods queue up. The 5-year in-sample run usually takes longest.
- `--timeout-minutes` (default 60) applies to each backtest. A timed-out period is reported as ERROR and is re-run on the next invocation.
- The chart request asks for one point per calendar day of the period, which keeps daily resolution. If QuantConnect returns fewer points (it down-samples long charts), the metrics are computed from what is returned. The report's `trading_days` shows how many daily values were used.
