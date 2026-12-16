# Infrastructure grant proposal — CashlessConsumer bank transparency stack

**Applicant:** CashlessConsumer (consumer collective, India)
**Maintainer/contact:** Srikanth, CashlessConsumer
**Date:** 2026-12-16
**Ask:** 24 months of E2E Networks India VPS compute **in kind** (preferred), or a **₹26,000 one-time cash grant** to pay E2E directly — covering 24 months of infrastructure for two public-interest projects
**Suggested programme:** FOSS United infrastructure grant / FLOSS/fund

## One-line summary

Keep two independent, open-data watchdogs alive and running 24×7, and **scale Indian Bank Uptime Watch from 710 banks to every active bank in India**: live portal and net-banking availability for all 1,291 active-bank records in Bank Registry, plus Bank Registry (a public census and trust registry of India's `.bank.in` namespace).

## What the two projects do

### 1. Indian Bank Uptime Watch — https://uptime.cashlessconsumer.in

Watches whether Indian banks' public net-banking and website entry pages actually answer from an ordinary user's vantage.

- **Current coverage:** 732 public entry points across **710 banks** (bank websites + net-banking pages, including co-operative banks, DCCBs, small finance banks and foreign banks).
- **Scale-up target:** cover **all banks in India** — automate portal + NetBanking endpoint discovery and validation for all **1,291 active-bank records** in Bank Registry (currently 710 banks covered; 581 to add), keeping separate statuses for `endpoint found` vs `no public portal found` vs `probe-blocked` rather than silently omitting banks.
- **Cadence:** every 5 minutes. Currently on a Singapore datacentre (Fly.io `sin`); planned migration to an **E2E Networks VPS in Delhi NCR or Chennai** for Indian-vantage polling, fewer false negatives from overseas blocks, and predictable INR billing.
- **History:** local SQLite on the VPS volume, plus an hourly incremental archive (Turso/libSQL Free tier after the write-reduction optimisation). The public dashboard shows live status, last-failure timestamps and 7-day percentages.
- **Why it matters:** consumers, journalists and researchers cannot easily tell whether a bank's net-banking is down, silently blocking datacentre probes, or simply broken. The monitor is an early-warning layer for digital financial exclusion and a public evidence trail for outages.
- **Community value:** outage history is quotable and inspectable; code and configuration are reproducible; no tracking, ads or paywall.
- **Known limits (stated publicly):** some banks block overseas datacentre probes with 403s or empty responses (e.g. Bank of India, South Indian Bank, several RRBs), and some co-operative banks may have no distinct public NetBanking portal. These are reported as probe limitations or `no public endpoint found`, not asserted as outages; the Indian-vantage VPS removes the datacentre-location excuse where possible.

### 2. Bank Registry — https://bankregistry.cashlessconsumer.in

A public census of India's `.bank.in` namespace and an active-bank register.

- **Current coverage:** 18,090 hosts across 1,609 apex banks; 1,291 active-bank records; daily refresh of DNS, HTTPS, WHOIS, email-trust, DNSSEC and certificate evidence.
- **What it provides:** "Check your bank" consumer lookup, death registry, changes feed, monthly reports, per-bank Kundli pages, sanctions/regulatory mapping and bulk CSV/JSON exports.
- **Data layer:** fed by the companion CC0 daily probe ledger `bank-in-domains` (public).
- **Why it matters:** `.bank.in` was created as a trusted namespace for Indian banking; the registry measures whether that trust promise is real, and gives consumers and regulators primary evidence rather than vendor claims.
- **Cost profile:** GitHub Pages + public GitHub Actions + static data. Incremental cash cost is **₹0**; work runs on free public infrastructure.

## Target architecture and cost — E2E Networks India VPS

All figures are E2E Networks list-price estimates as of 2026-12-16. E2E list price for **E1LC-2.6GB** (2 vCPU, 6 GB RAM; Delhi NCR/Chennai) is **₹894.02/month + 18% GST = ₹1,054.94/month**. Storage/transfer are per the E2E plan; confirm final plan size at order. The VPS replaces the current Fly.io Singapore machine.

| Component | Project | Planned use | Monthly (INR, incl. GST) | Notes |
|---|---|---:|---:|---|
| **E2E Networks VPS — E1LC-2.6GB** (2 vCPU, 6 GB RAM; Delhi NCR / Chennai) | Uptime Watch | Gatus 24×7, 732 endpoints every 5m, local SQLite | ₹1,055 | Indian-vantage polling; ~₹894/mo plus 18% GST. 6 GB RAM is ample for 247 MB observed RSS |
| E2E VPS disk/backups | Uptime Watch | SQLite history + state + local recovery copy | included / small | Plan storage; external archive remains exportable |
| Turso/libSQL archive | Uptime Watch | Free tier after folding condition rows into result rows | ₹0 | Projected ~6M writes/month after optimisation vs 10M Free cap; no paid plan assumed |
| GitHub Actions + Pages | Bank Registry | Daily rebuild + static site | ₹0 | Public repos: free minutes and Pages |
| GitHub Actions | `bank-in-domains` data layer | Daily probe ledger | ₹0 | Public repo |
| Oracle Cloud `ocitwo` Mumbai VM | Both | Indian-vantage checks, manual verification | ₹0 | Oracle Always Free; in-kind; retained as secondary vantage |
| Domain `cashlessconsumer.in` | Both | Existing domain; subdomains only | ₹0 incremental | Already held by CashlessConsumer |

### Budget request

**Preferred: in-kind compute grant — 24 months of one E2E Networks VPS (2 vCPU / 6 GB class; Delhi NCR or Chennai), value ≈ ₹25,319 incl. 18% GST.**

**Fallback: ₹26,000 one-time cash grant** to pay E2E Networks directly for 24 months (₹25,319 list + ₹681 buffer for plan/GST changes). No other recurring cash line.

| Line | 24-month estimate |
|---|---:|
| E2E Networks VPS — 24 × ₹1,054.94 incl. GST | ₹25,319 |
| Buffer for E2E price/GST changes | ₹681 |
| Turso archive, GitHub Pages/Actions, secondary Oracle vantage, domain | ₹0 |
| **Cash request (if not in kind)** | **₹26,000** |

**What we are asking FOSS United to do:** either (a) route an **in-kind compute grant** through E2E Networks (its cloud-support relationship) for one E2E VPS for 24 months, or (b) disburse a **₹26,000 cash grant** so CashlessConsumer can place the order and share the E2E GST invoice. Bank Registry remains ₹0 on GitHub infrastructure and needs no grant line.

## What the grant buys and what we commit to

1. **Keep both services live for 24 months** — no paywall, no tracking, no ads; public status endpoints and monthly cost notes.
2. **Publish the uptime stack as free software** — done on 2026-12-16: the repo is public at `https://github.com/CashlessConsumer/uptime-tracker` under **AGPL-3.0** (data under CC0 1.0), covering the generator/config, Gatus deployment and archive sync. `bank-in-domains` is CC0; a licence will be added to `bank-registry` as well.
3. **Publish a `funding.json` manifest** — the machine-readable manifest is at the repo root: `https://raw.githubusercontent.com/CashlessConsumer/uptime-tracker/main/funding.json` (funding.json schema v1.1.0).
4. **Coverage and scale-up work:**
   - Scale from **710 to all 1,291 active banks in Bank Registry**, adding both portal and NetBanking entry points where a defensible public endpoint exists, and recording `no public endpoint found` / `probe-blocked` states explicitly.
   - Add a documented "probe-blocked / not comparable" category for banks that return 403/empty to datacentre probes, rather than counting them as down (Indian vantage via E2E may improve some cases but is not assumed to fix banks that block all datacentres).
   - Expand registry checks for missing major banks and RRBs where a defensible endpoint exists.
   - Keep 90-day Turso history and publish a simple quarterly coverage/uptime note.
5. **Operational hygiene** — dead-man's-switch checks, retention job, dependency updates, documented restore path from the archived SQLite/Turso data.
6. **Transparency** — publish actual monthly infrastructure spend alongside the project update; report incidents and data gaps openly.

## Milestones

| When | Output |
|---|---|
| Month 1 | `CashlessConsumer/uptime-tracker` public under AGPL-3.0 with `funding.json` (done 2026-12-16); add licence to `bank-registry`; document cost and restore runbook |
| Months 2–3 | Scale endpoint discovery/validation from 710 to all 1,291 active banks, adding portal + NetBanking checks and "probe-blocked vs no endpoint vs down" classification; Turso write-reduction optimisation already done |
| Months 4–6 | Publish first quarterly transparency note (uptime coverage, monthly spend, incident log); evaluate alternate Indian vantage only if a free/zero-cost option is available |
| Months 7–24 | Maintain daily refresh, 5-minute checks, archive and public pages; publish quarterly notes; carry out dependency/security updates |

## Not requested

- No salaries, stipends, travel, laptops or conferences.
- No new domain purchase (the existing CashlessConsumer domain covers both services).
- No charge for the Oracle Always Free Indian-vantage VM or the Zo workspace automation used by the maintainer.
- No paid analytics, ads or third-party trackers.

## Sustainability and exit

Both projects are designed to survive on free tiers: `bank-registry` and `bank-in-domains` already cost ₹0, and the Gatus config is a single generated YAML file plus SQLite. If grant support ends, the uptime service can be moved to a self-hosted or free-tier machine using the published Docker image; archived history stays exportable from Turso/SQLite. The public data remains CC0. E2E VPS pricing is INR-denominated and portable to any Indian provider.

## Open questions for FOSS United (optional)

- Should the grant be disbursed as an in-kind E2E Networks compute credit (preferred), or as a one-time ₹26,000 cash grant against E2E invoices? We are happy with either; E2E GST invoices/receipts can be shared quarterly.

## FOSS United application format

FOSS United project grants are submitted by giving the raw URL of a public `funding.json` manifest (schema v1.1.0). The manifest is at the repo root and declares:

- raw manifest URL: `https://raw.githubusercontent.com/CashlessConsumer/uptime-tracker/main/funding.json`
- entity: CashlessConsumer (group maintainer)
- projects: `uptime-tracker` (now public under AGPL-3.0), `bank-registry`, `bank-in-domains`
- plan: `infra-24-months`, 26,000 INR, one-time — requirements and future goals are in the plan `description` field, including scaling uptime to cover all 1,291 active Indian banks

Validate the manifest against https://fundingjson.org/schema/v1.1.0.json before submitting.

Provenance note: the manifest is hosted on `raw.githubusercontent.com` while the entity website is `cashlessconsumer.in`, so FLOSS/fund's validator will mark the entity URL unverified unless `https://cashlessconsumer.in/.well-known/funding-manifest-urls` exists and lists the manifest URL. Add that one-line file to the website repo before submission if a verified badge is needed.
