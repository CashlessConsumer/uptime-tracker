#!/usr/bin/env python3
"""Generate gatus/config.yaml from the endpoint table below.

    python3 gatus/build_config.py

Why a table instead of hand-edited YAML: 50 endpoints x 4 keys is a place
where a typo silently monitors a dead URL for weeks. Edit the table, regenerate,
and validate.

Verification rule before adding or changing a row: fetch the URL from the box
that actually runs the checks (Fly Singapore today) with Gatus' own UA
(`curl -A "Gatus/1.0"`), confirm the status the condition expects, and confirm
the body keyword still appears. A bank that answers 200 with a WAF stub is not
"up" in any useful sense, and a keyword that no longer exists makes the row a
permanent red.

Columns: (group, name, url, body keyword or None)
"""
import datetime
import json
import os

INTERVAL = "5m"
CERT_MIN = "336h"          # flag certificates with less than 14 days left
SHOW_RESULTS = 2016        # 7 days of 5-minute checks rendered in the dashboard
REGISTRY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "registry_endpoints.json")

# (group, name, url, needle)
ENDPOINTS = [
    # --- net-banking entry points ------------------------------------------
    ("NetBanking", "SBI NetBanking",           "https://retail.onlinesbi.sbi/", "SBI"),
    ("NetBanking", "PNB NetBanking",           "https://iretail.pnb.bank.in/", "PNB"),
    ("NetBanking", "Indian Bank NetBanking",   "https://netbanking.indianbank.bank.in/jsp/startIBPreview.jsp", None),
    ("NetBanking", "Union Bank NetBanking",    "https://unionbankonline.bank.in/", "Union Bank"),
    ("NetBanking", "IOB NetBanking",           "https://netbanking.iob.bank.in/", None),
    ("NetBanking", "UCO NetBanking",           "https://ebanking.uco.bank.in/", "UCO"),
    ("NetBanking", "IDBI NetBanking",          "https://ebanking.idbi.bank.in/", None),
    ("NetBanking", "J&K NetBanking",           "https://netbanking.jkb.bank.in/", "J&K"),
    ("NetBanking", "City Union NetBanking",    "https://onlinebanking.cub.bank.in/", "City Union"),
    ("NetBanking", "ICICI NetBanking",         "https://retailnetbanking.icici.bank.in/", "ICICI"),
    ("NetBanking", "Kotak NetBanking",         "https://netbanking.kotak.bank.in/knb2/", "Kotak"),
    ("NetBanking", "IndusInd NetBanking",      "https://indusnet.indusind.bank.in/", "IndusInd"),
    ("NetBanking", "Federal NetBanking",       "https://fednet.federal.bank.in/", "FedNet"),
    ("NetBanking", "IDFC FIRST NetBanking",    "https://www.my.idfcfirst.bank.in/", "IDFC"),
    ("NetBanking", "RBL NetBanking",           "https://digitalcug.rbl.bank.in/fe-dsa/savings", "RBL"),
    ("NetBanking", "CSB NetBanking",           "https://netbanking.csb.bank.in/", None),
    ("NetBanking", "TMB NetBanking",           "https://www.ib.tmbonline.bank.in/obmb/?bank_id=TMB", "TMB"),
    ("NetBanking", "Equitas NetBanking",       "https://ib.equip.equitas.bank.in/login", "Equitas"),
    ("NetBanking", "Ujjivan NetBanking",       "https://netbankingezy.ujjivansfb.bank.in/RetailBanking/", None),
    ("NetBanking", "Jana NetBanking",          "https://ebanking.jana.bank.in/", None),
    ("NetBanking", "Bandhan NetBanking",       "https://retail.bandhan.bank.in/", None),
    ("NetBanking", "DBS NetBanking",           "https://mobile-banking.dbs.bank.in/", None),
    ("NetBanking", "Deutsche NetBanking",      "https://online.deutsche.bank.in/", "Deutsche"),
    ("NetBanking", "Doha Bank NetBanking",     "https://dbankonline.dohabank.bank.in/", None),
    # --- bank websites ------------------------------------------------------
    ("Bank Website", "SBI",                    "https://sbi.bank.in/", "SBI"),
    ("Bank Website", "PNB",                    "https://www.pnb.bank.in/", "PNB"),
    ("Bank Website", "Canara Bank",            "https://www.canarabank.bank.in/", "Canara"),
    ("Bank Website", "Bank of Baroda",         "https://www.bankofbaroda.bank.in/", "Bank of Baroda"),
    ("Bank Website", "Indian Bank",            "https://www.indianbank.bank.in/", "Indian Bank"),
    ("Bank Website", "Central Bank",           "https://www.centralbank.bank.in/", "Central Bank"),
    ("Bank Website", "Bank of Maharashtra",    "https://www.bankofmaharashtra.bank.in/", "Maharashtra"),
    ("Bank Website", "HDFC Bank",              "https://www.hdfc.bank.in/", "HDFC"),
    ("Bank Website", "ICICI Bank",             "https://www.icici.bank.in/", "ICICI"),
    ("Bank Website", "Kotak Mahindra",         "https://www.kotak.bank.in/", "Kotak"),
    ("Bank Website", "Axis Bank",              "https://www.axis.bank.in/", "Axis"),
    ("Bank Website", "Bandhan Bank",           "https://www.bandhan.bank.in/", "Bandhan"),
    ("Bank Website", "IDFC FIRST Bank",        "https://www.idfcfirst.bank.in/", "IDFC"),
    ("Bank Website", "KVB",                    "https://www.kvb.bank.in/", None),
    ("Bank Website", "Dhanlaxmi Bank",         "https://www.dhan.bank.in/", "Dhanlaxmi"),
    ("Bank Website", "DCB Bank",               "https://www.dcb.bank.in/", "DCB"),
    ("Bank Website", "Ujjivan SFB",            "https://www.ujjivansfb.bank.in/", "Ujjivan"),
    ("Bank Website", "Punjab & Sind Bank",     "https://punjabandsind.bank.in/", "Punjab"),
    ("Bank Website", "Karnataka Bank",         "https://www.karnatakabank.bank.in/", "Karnataka"),
    ("Bank Website", "SBM Bank India",         "https://www.sbm.bank.in/", "SBM"),
    ("Bank Website", "HSBC India",             "https://hsbc.bank.in/", "HSBC"),
    ("Bank Website", "Nainital Bank",          "https://www.nainitalbank.bank.in/", "Nainital"),
]

# Institutions that answer 200 to a domestic browser but refuse or empty out for
# an overseas datacentre probe. They are deliberately absent rather than shown as
# a permanent red: BoB NetBanking (mllps), AU, Yes Bank, City Union website,
# Equitas (netbanking + website), Emirates NBD, Canara NetBanking (serves a stub).
# Fixing this properly means checking from an Indian IP, not moving the URL.

REGISTRY_ROWS = []
REGISTRY_BANKS = 38
if os.path.isfile(REGISTRY_FILE):
    _registry = json.load(open(REGISTRY_FILE))
    REGISTRY_ROWS = [
        (e["group"], e["name"], e["url"], e.get("needle"))
        for e in _registry.get("endpoints", [])
    ]
    REGISTRY_BANKS = int(_registry.get("banks_covered") or REGISTRY_BANKS)

ALL_ENDPOINTS = ENDPOINTS + REGISTRY_ROWS

SUBHEADING = (
    f"{len(ALL_ENDPOINTS)} public entry points across {REGISTRY_BANKS} banks, checked every five minutes. "
    "A row is green only when the page answers 200, still contains the content we expect, "
    "and its TLS certificate has more than 14 days left (HTTPS only). It says nothing about UPI, IMPS, "
    "cards or ATMs. Some pages that block overseas probes will show red even when they work in India — see Method & caveats."
)

HEADER = """\
# Cashlessconsumer Uptime Watch
# Live at https://uptime.cashlessconsumer.in
#
# GENERATED FILE — edit gatus/build_config.py, then: python3 gatus/build_config.py
#
# Results are persisted to sqlite on the Fly volume (/data/gatus.db).
# The dashboard renders the last seven days; backup.sh prunes at 90 days.
"""


def q(value):
    return '"%s"' % value.replace('"', '\\"')


def main():
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = [HEADER]
    out.append(
        "storage:\n"
        "  type: sqlite\n"
        "  path: /data/gatus.db\n"
        "  caching: true\n"
        f"  maximum-number-of-results: {SHOW_RESULTS}\n"
        "  maximum-number-of-events: 50\n"
    )
    out.append(
        "announcements:\n"
        "- type: information\n"
        f"  timestamp: {q(now)}\n"
        f"  message: \"Expanded to {len(ALL_ENDPOINTS)} public entry points across {REGISTRY_BANKS} banks. "
        "Failing checks sort first; choose Group under Sort by to browse categories. "
        "Percentages cover the last seven days.\"\n"
    )
    out.append("endpoints:\n")
    for group, name, url, needle in ALL_ENDPOINTS:
        out.append(f"- group: {group}\n")
        out.append(f"  name: {q(name)}\n")
        out.append(f"  url: {q(url)}\n")
        out.append(f"  interval: {INTERVAL}\n")
        out.append("  client:\n    timeout: 15s\n")
        out.append("  conditions:\n")
        out.append('  - "[STATUS] == 200"\n')
        if url.startswith("https://"):
            out.append(f'  - "[CERTIFICATE_EXPIRATION] > {CERT_MIN}"\n')
        if needle:
            out.append(f'  - "[BODY] == pat(*{needle}*)"\n')
    out.append(f"""ui:
  title: "Indian Bank Uptime Watch — Cashlessconsumer"
  description: "Live uptime and TLS checks for Indian banks' public websites and net-banking entry points, probed every five minutes from Singapore."
  dashboard-heading: "Indian Bank Uptime Watch"
  dashboard-subheading: {q(SUBHEADING)}
  default-sort-by: health
  default-filter-by: none
  header: "© Cashlessconsumer — Indian Bank Uptime Watch"
  buttons:
  - name: Plain-language view
    link: https://cashlessconsumer.zo.space/uptime
  - name: Method & caveats
    link: https://cashlessconsumer.zo.space/uptime-method
  - name: cashlessconsumer.in
    link: https://cashlessconsumer.in
  - name: DPI Watch newsletter
    link: https://dpiwatch.cashlessconsumer.in
""")
    with open("gatus/config.yaml", "w") as fh:
        fh.writelines(out)
    nb = sum(1 for e in ALL_ENDPOINTS if e[0] == "NetBanking")
    print(f"wrote gatus/config.yaml — {len(ALL_ENDPOINTS)} endpoints ({nb} net-banking, {len(ALL_ENDPOINTS)-nb} websites)")


if __name__ == "__main__":
    main()
