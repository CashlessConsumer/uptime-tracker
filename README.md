# Bank NetBanking Uptime Tracker

Monitors the health of 32 major Indian bank netbanking portals, powered by [Gatus](https://gatus.io/).

**Live Dashboard**: https://bank-uptime-tracker.fly.dev/ (no auth required)

## Architecture

`gatus/config.yaml` ──► Gatus (Go binary) ──► Public dashboard at port 8080

**Stack**: Gatus on Fly.io (Singapore region, 256MB free-tier machine)

## Banks Monitored

| # | Bank | URL |
|---|------|-----|
| 1 | SBI Retail | retail.sbi.bank.in |
| 2 | ICICI Retail | retailnetbanking.icici.bank.in |
| 3 | HDFC Now | now.hdfc.bank.in |
| 4 | Axis Retail | retail.axis.bank.in |
| 5 | Kotak NetBanking | netbanking.kotak.bank.in |
| 6 | PNB Retail | iretail.pnb.bank.in |
| 7 | Bank of Baroda | mllps.bankofbaroda.bank.in |
| 8 | Canara Bank | online.canarabank.bank.in |
| 9 | IndusInd IndusNet | indusnet.indusind.bank.in |
| 10 | Federal FedNet | fednet.federal.bank.in |
| 11 | Indian Bank | netbanking.indianbank.bank.in |
| 12 | Union Bank | unionbankonline.bank.in |
| 13 | IOB | netbanking.iob.bank.in |
| 14 | UCO Bank | ebanking.uco.bank.in |
| 15 | IDBI Bank | ebanking.idbi.bank.in |
| 16 | Central Bank | inb.centralbank.bank.in |
| 17 | Bank of Maharashtra | bankofmaharashtra.bank.in |
| 18 | J&K Bank | netbanking.jkb.bank.in |
| 19 | IDFC FIRST | my.idfcfirst.bank.in |
| 20 | RBL Digital | digitalcug.rbl.bank.in |
| 21 | DCB Digital | digitalservices.dcb.bank.in |
| 22 | CSB NetBanking | netbanking.csb.bank.in |
| 23 | Dhanlaxmi Bank | dhan.bank.in |
| 24 | KVB NetBanking | kvb.bank.in |
| 25 | City Union Bank | onlinebanking.cub.bank.in |
| 26 | TMB NetBanking | ib.tmbonline.bank.in |
| 27 | Equitas SFB | inet.equitas.bank.in |
| 28 | Ujjivan SFB | netbanking.ujjivansfb.bank.in |
| 29 | Jana SFB | ebanking.jana.bank.in |
| 30 | Bandhan Bank | retail.bandhan.bank.in |
| 31 | DBS Bank India | mobile-banking.dbs.bank.in |
| 32 | Yes Bank | netbanking.yesbank.bank.in |

## Deploy

After updating config, deploy with:



## Data Source

Domains sourced from [CCAgentOrg/bank-in-domains](https://github.com/CCAgentOrg/bank-in-domains) — daily DNS/HTTPS audit of all `.bank.in` subdomains.
