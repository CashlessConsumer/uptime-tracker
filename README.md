# Indian Bank Uptime Watch

Watches whether Indian banks' public net-banking and website entry pages answer
from an ordinary consumer's browser. Live dashboard:
**https://uptime.cashlessconsumer.in** (no auth, no tracking). Plain-language
read of the same data: https://cashlessconsumer.zo.space/uptime — method and
exclusions: https://cashlessconsumer.zo.space/uptime-method.

Coverage: **732 endpoints across 710 banks** — 38 net-banking login front doors and
694 bank websites/portals. The expansion above the original 38 banks is generated
from `Projects/bank-registry/master/active-banks.json` and validated from the Fly
Singapore vantage with Gatus/1.0 before adding; candidate data is in
`gatus/registry_endpoints.json`. Checks run every 5 minutes from a Fly.io machine
in Singapore. This is the current baseline; the grant proposal and manifest in
this repo target scaling coverage to every active bank in Bank Registry's
1,291-bank register (portal + NetBanking endpoints where they exist).

## What "green" means

An endpoint is green only when all three pass:

| Condition | Catches |
| --- | --- |
| `[STATUS] == 200` | Host down, WAF block pages, 5xx during deployments |
| `[BODY] == pat(*Bank Name*)` | A generic error/challenge page served with HTTP 200 |
| `[CERTIFICATE_EXPIRATION] > 336h` | A certificate expiring within 14 days — the first thing a consumer sees as "not secure" |

Endpoints that answer with a redirect stub or a body we cannot verify carry the
first and third conditions only. Their row says "the host answered", not "the
login page is intact".

A green row says nothing about UPI, IMPS, NEFT, cards, ATMs, or whether your
money moves. It measures one thing: the public entry point a consumer would
type into a browser.

## Known limitation: Singapore vantage point

Banks that refuse overseas datacentre IPs (Cloudflare/Akamai/Radware bot rules)
cannot be verified honestly from this host, so they are excluded rather than
left permanently red:

| Bank | Endpoint | What happens from Singapore |
| --- | --- | --- |
| Bank of Baroda | `mllps.bankofbaroda.bank.in` | Connection dies |
| AU Small Finance Bank | `netbanking.au.bank.in/drb/` | 403 challenge |
| Canara Bank | `online.canarabank.bank.in` | TLS reset |
| Yes Bank | `www.yesbank.in` | Timeout |
| City Union Bank | `cityunionbank.com` | Timeout |
| Emirates NBD India | `www.emiratesnbd.bank.in` | 403 challenge |
| Equitas SFB | `equitas.bank.in`, `ib.equip.equitas.bank.in` | 503 to non-browser clients |
| Federal Bank / CSB Bank websites | home pages | Radware JS challenge |

Their net-banking portals are still monitored where the host answers (Union,
Federal FedNet, CSB, City Union online banking, J&K). Moving the probe to an
Indian vantage point is the fix; see "Next" below.

## Data

- Gatus stores hot results in sqlite at `/data/gatus.db` on the Fly volume, so
  history survives deploys and restarts.
- The dashboard renders the last 7 days (`maximum-number-of-results: 2016` at a
  5-minute interval); hourly uptime buckets cover the same 90-day window.
- `maintain.py` (cron, every 30 min) prunes raw results, hourly buckets and
  events at 90 days.
- `archive.py` (cron, hourly at :17) incrementally upserts new rows to the
  **Turso** archive database using the libsql HTTP pipeline API. Cursors live in
  `/data/archive_state.json`; all tables use natural keys so reruns are
  idempotent. Config: `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` (Fly secrets),
  optional `ARCHIVE_STATE`, `ARCHIVE_BATCH_ROWS` (default 300).

Archive tables: `endpoints`, `endpoint_results`,
`endpoint_result_conditions`, `endpoint_events`, `endpoint_uptimes` — same
shapes as Gatus, keyed by `(endpoint_key, timestamp)` (or hour for uptimes).
Timestamps in the archive are normalised to UTC ISO-8601.

Quick check from a Turso session:

```sql
SELECT COUNT(*), MIN(timestamp), MAX(timestamp) FROM endpoint_results;
SELECT endpoint_key, timestamp, status, errors
FROM endpoint_results WHERE success = 0 ORDER BY timestamp DESC LIMIT 20;
```

## Layout

```
gatus/build_config.py   generator — base table + registry JSON, writes config.yaml
gatus/registry_endpoints.json  generated registry-derived endpoints (686 entries)
gatus/config.yaml       generated; do not hand-edit
Dockerfile              gatus binary + cron for retention
fly.toml                app bank-uptime-tracker, sin region, 512 MB, volume uptime_data
maintain.py             retention pruning (90 days)
archive.py              incremental offload to Turso
archive.sh              cron wrapper for archive.py
```

Add or fix an endpoint by editing `ENDPOINTS` in `gatus/build_config.py`, then:

```bash
python3 gatus/build_config.py
GATUS_CONFIG_PATH=gatus/config.yaml /path/to/gatus   # local sanity check on :8080
flyctl deploy -a bank-uptime-tracker --remote-only
```

The image copies the gatus binary from `twinproduction/gatus:latest`, so a
deploy can pick up a newer gatus than the config was tested against. If the app
starts crash-looping on a config error, `flyctl releases rollback` and re-check
the config against the version you roll back to.

Verify from an Indian vantage before trusting a keyword condition — several
banks serve different content (or block entirely) depending on where the request
originates.

### Deploy and roll back

```bash
flyctl deploy -a bank-uptime-tracker          # builds, replaces the machine
flyctl logs -a bank-uptime-tracker | head     # expect "Validated 46 endpoints" then "storage provider type=sqlite"
flyctl releases rollback <version> -a bank-uptime-tracker
```

The Dockerfile pulls `twinproduction/gatus:latest`, so a rebuild can pick up a
newer Gatus than the one the config was tested against. Confirm the endpoint
count and a green row after every deploy; rolling back returns the previous
image with its config.

## Next

- Run the checks from an Indian IP and keep only the dashboard on Fly (Gatus
  remote/client mode, or a small agent writing to the same sqlite db off-volume).
- Add an announcement/incident feed so simultaneous failures across banks are
  recorded as a single event.

## Licence and funding

Code is released under **AGPL-3.0-only** (`LICENSE`); data is **CC0-1.0**.
The machine-readable funding manifest is `funding.json` (funding.json schema
v1.1.0), targeting FOSS United project grants:
https://fossunited.org/grants/projects/apply
