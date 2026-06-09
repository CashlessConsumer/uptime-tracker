# Bank NetBanking Uptime Tracker

Monitors uptime of Indian bank netbanking portals, deployed on [Fly.io](https://fly.io) using [Uptime Kuma](https://github.com/louislam/uptime-kuma).

Monitors are configured via [`monitors.json`](./monitors.json) — the source of truth. Any change to that file triggers a sync to the running Kuma instance.

## Architecture

```
monitors.json  ──►  sync-monitors.ts  ──►  Uptime Kuma API  ──►  SQLite (persistent volume)
       ▲                                              │
       └──────── CI/CD on push ───────────────────────┘
```

## Quickstart

### Prerequisites

- [Bun](https://bun.sh/) installed locally
- [flyctl](https://fly.io/docs/hands-on/install-flyctl/) authenticated
- Fly volume created for Uptime Kuma data

### Deploy

```bash
flyctl deploy
```

### Seed monitors into a fresh instance

After first deploy, visit the Kuma UI, create an API key (Settings > API Keys), then:

```bash
KUMA_URL=https://bank-uptime-tracker.fly.dev KUMA_TOKEN=xxx bun run sync-monitors.ts
```

### Adding a monitor

Edit `monitors.json`, commit, push. CI runs `sync-monitors.ts` automatically.

## Data Source

Target domains sourced from [CCAgentOrg/bank-in-domains](https://github.com/CCAgentOrg/bank-in-domains) — daily DNS/HTTPS audit of all `.bank.in` subdomains.
