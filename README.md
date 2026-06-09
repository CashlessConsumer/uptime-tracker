# Bank NetBanking Uptime Tracker

Monitors uptime of 32 Indian bank netbanking portals, deployed on [Fly.io](https://fly.io) using [Uptime Kuma](https://github.com/louislam/uptime-kuma).

## Public Status Page

**https://bank-uptime-tracker.fly.dev/status/bank-uptime** — no auth required.

## Architecture

```
monitors.json  --->  sync-monitors.ts  --->  Uptime Kuma API (Socket.io)  --->  SQLite (persistent volume)
       ^
       +--- CI/CD on push
```

## Monitors (32 banks)

| # | Bank | URL |
|---|------|-----|
| 1 | ICICI Bank - Retail | https://retailnetbanking.icici.bank.in/ |
| 2 | SBI - Retail | https://retail.sbi.bank.in/ |
| 3 | Kotak Mahindra | https://netbanking.kotak.bank.in/knb2/ |
| 4 | Canara Bank | https://online.canarabank.bank.in/ |
| 5 | PNB | https://ibanking.pnb.bank.in/ |
| 6 | IndusInd Bank | https://indusnet.indusind.bank.in/ |
| 7 | Indian Bank | https://netbanking.indianbank.bank.in/jsp/startIBPreview.jsp |
| 8 | Federal Bank - FedNet | https://fednet.federal.bank.in/ |
| 9 | Union Bank of India | https://unionbankonline.bank.in/ |
| 10 | J&K Bank | https://netbanking.jkb.bank.in/ |
| 11 | HDFC Bank - NetBanking | https://netbanking.hdfc.bank.in/ |
| 12 | Axis Bank | https://axisbank.bank.in/ |
| 13 | Bank of Baroda | https://www.bankofbaroda.bank.in/ |
| 14 | Yes Bank | https://corp.yesbank.bank.in/ |
| 15 | IDFC First Bank | https://banking.idfcfirstbank.bank.in/ |
| 16 | South Indian Bank | https://southindianbank.bank.in/ |
| 17 | Indian Overseas Bank | https://www.iob.bank.in/ |
| 18 | UCO Bank | https://www.ucobank.bank.in/ |
| 19 | Bank of Maharashtra | https://www.bankofmaharashtra.bank.in/ |
| 20 | Punjab & Sind Bank | https://www.psbindia.bank.in/ |
| 21 | Central Bank of India | https://www.centralbank.bank.in/ |
| 22 | Dhanlaxmi Bank | https://www.dhan.bank.in/ |
| 23 | Karnataka Bank | https://ktkbank.bank.in/ |
| 24 | Karur Vysya Bank | https://www.kvb.bank.in/ |
| 25 | Tamilnad Mercantile Bank | https://tmb.bank.in/ |
| 26 | City Union Bank | https://www.cityunionbank.bank.in/ |
| 27 | Equitas Bank | https://equitas.bank.in/ |
| 28 | Bandhan Bank | https://bandhanbank.bank.in/ |
| 29 | ESAF Bank | https://www.esafbank.bank.in/ |
| 30 | CSB Bank | https://www.csb.bank.in/ |
| 31 | RBL Bank | https://www.rblbank.bank.in/ |
| 32 | AU Small Finance Bank | https://www.aubank.bank.in/ |

## Quickstart

```bash
# Install deps
bun install

# Sync monitors (requires auth)
KUMA_URL=https://bank-uptime-tracker.fly.dev KUMA_USER=admin KUMA_PASSWORD=your-password bun run sync-monitors.ts
```

## Adding a monitor

Edit `monitors.json`, validate the URL resolves, commit, push. Run sync-monitors.ts to apply.
