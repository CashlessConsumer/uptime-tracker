import json, csv

# Read the monitors currently in use
with open('config.yaml', 'r') as f:
    existing = f.read()

# Parse bank domains CSV for website endpoints
csv_path = "/home/.z/workspaces/con_Q1g8wdsw6H8coyUO/read_webpage/raw.githubusercontent.com~~2fCCAgentOrg~~2fbank-in-domains~~2fmain~~2fdata~~2fbank_domains_status.csv.csv"

with open(csv_path, newline='') as f:
    reader = csv.DictReader(f)
    rows = list(reader)

# Map of known bank names to their website domain identifiers
websites = {}
seen = set()

for r in rows:
    domain = r['domain']
    if not domain.startswith('www.'):
        continue
    if r['https_works'].strip().lower() != 'true':
        continue
    sc = r['status_code'].strip()
    if sc not in ('200', '301', '302'):
        continue
    url = r.get('final_url', '').strip() or f"https://{domain}/"
    
    # Match to a bank name from domain
    parts = domain.split('.')
    if len(parts) >= 4:
        bank_ident = parts[1]
    else:
        bank_ident = parts[0].replace('www.', '')
    
    if bank_ident not in seen:
        seen.add(bank_ident)
        websites[bank_ident] = (f"https://{domain}/", url)

# Bank display names
bank_names = {
    "sbi": "SBI", "hdfc": "HDFC Bank", "icici": "ICICI Bank", "axis": "Axis Bank",
    "kotak": "Kotak Mahindra", "pnb": "PNB", "canarabank": "Canara Bank", "idbi": "IDBI Bank",
    "yes": "Yes Bank", "indusind": "IndusInd Bank", "federal": "Federal Bank",
    "idfcfirst": "IDFC FIRST Bank", "rbl": "RBL Bank", "dcb": "DCB Bank",
    "dhanbank": "Dhanlaxmi Bank", "jkb": "J&K Bank", "cub": "City Union Bank",
    "kvb": "Karur Vysya Bank", "dbs": "DBS Bank India", "equitas": "Equitas SFB",
    "ujjivansfb": "Ujjivan SFB", "au": "AU SFB", "jana": "Jana SFB",
    "sbm": "SBM Bank India", "bandhan": "Bandhan Bank",
    "bankofmaharashtra": "Bank of Maharashtra", "centralbank": "Central Bank",
    "iob": "Indian Overseas Bank", "ucobank": "UCO Bank",
    "bankofbaroda": "Bank of Baroda", "indianbank": "Indian Bank",
    "unionbankofindia": "Union Bank of India",
}

# NetBanking endpoints - cleaned list grouped under "NetBanking"
netbanking = [
    ("SBI Retail", "https://retail.sbi.bank.in/"),
    ("ICICI Retail", "https://retailnetbanking.icici.bank.in/"),
    ("Kotak NetBanking", "https://netbanking.kotak.bank.in/knb2/"),
    ("IndusInd IndusNet", "https://indusnet.indusind.bank.in/"),
    ("Federal FedNet", "https://fednet.federal.bank.in/"),
    ("IDFC FIRST NetBanking", "https://www.my.idfcfirst.bank.in/"),
    ("RBL Digital", "https://digitalcug.rbl.bank.in/fe-dsa/savings"),
    ("DCB Digital", "https://digitalservices.dcb.bank.in/"),
    ("DBS Digital", "https://mobile-banking.dbs.bank.in/"),
    ("Deutsche Online", "https://online.deutsche.bank.in/"),
    # PSBs
    ("PNB Retail", "https://iretail.pnb.bank.in/"),
    ("Canara Online", "https://online.canarabank.bank.in/"),
    ("Indian Bank NetBanking", "https://netbanking.indianbank.bank.in/jsp/startIBPreview.jsp"),
    ("Union Online", "https://unionbankonline.bank.in/"),
    ("BOB MLLPS", "https://mllps.bankofbaroda.bank.in/"),
    ("IOB NetBanking", "https://netbanking.iob.bank.in/"),
    ("UCO E-Banking", "https://ebanking.uco.bank.in/"),
    ("IDBI E-Banking", "https://ebanking.idbi.bank.in/"),
    ("Central NetBanking", "https://www.inb.centralbank.bank.in/"),
    ("BOM Internet", "https://www.bankofmaharashtra.bank.in/"),
    ("J&K NetBanking", "https://netbanking.jkb.bank.in/"),
    ("CUB Online", "https://onlinebanking.cub.bank.in/"),
    ("KVB NetBanking", "https://www.kvb.bank.in/"),
    ("TMB NetBanking", "https://www.ib.tmbonline.bank.in/obmb/?bank_id=TMB"),
    # RRBs
    ("Karnataka GB", "https://netbanking.karnatakagb.bank.in/"),
    ("AP Grameena", "https://netbanking.apgb.bank.in/"),
    # SFBs
    ("Equitas iNet", "https://inet.equitas.bank.in/EquitasConsumerApp/"),
    ("Ujjivan NetBanking", "https://netbanking.ujjivansfb.bank.in/Ujjivan/"),
    ("Jana E-Banking", "https://ebanking.jana.bank.in/"),
    ("Bandhan Retail", "https://retail.bandhan.bank.in/"),
    ("AU NetBanking", "https://netbanking.au.bank.in/"),
]

# Bank Website endpoints
website_endpoints = []
for ident, url_data in sorted(websites.items()):
    name = bank_names.get(ident, ident.replace('_', ' ').title())
    if name not in [n for n, _ in netbanking]:
        website_endpoints.append((name, url_data[1]))

# Generate YAML manually (keeping it clean)
lines = []
lines.append("# Cashlessconsumer Bank Uptime Watch")
lines.append("# https://uptime.cashlessconsumer.in")
lines.append("ui:")
lines.append("  header: \"\u00a9 Cashlessconsumer Uptime Watch\"")
lines.append("  logo: \"\"")
lines.append("  link: \"https://cashlessconsumer.in\"")
lines.append("  description: \"Real-time health monitoring of Indian bank digital infrastructure\"")
lines.append("  buttons:")
lines.append("    - text: \"GitHub\"")
lines.append("      link: \"https://github.com/CCAgentOrg/uptime-tracker\"")
lines.append("    - text: \"Cashlessconsumer\"")
lines.append("      link: \"https://cashlessconsumer.in\"")
lines.append("    - text: \"Subscribe\"")
lines.append("      link: \"https://newsletter.cashlessconsumer.in\"")
lines.append("")
lines.append("endpoints:")

# NetBanking group
for name, url in sorted(netbanking, key=lambda x: x[0].split()[-1] if ' ' in x[0] else x[0]):
    lines.append("")
    lines.append('  - group: "NetBanking"')
    lines.append(f'    name: "{name}"')
    lines.append(f'    url: "{url}"')
    lines.append("    interval: 5m")
    lines.append("    conditions:")
    lines.append('      - "[STATUS] == 200"')
    lines.append("    alerts: []")

# Bank Website group - top banks
top_websites = [(name, url) for name, url in website_endpoints 
                if any(n in name for n in ["SBI", "HDFC", "ICICI", "Axis", "Kotak", 
                    "Baroda", "PNB", "Canara", "Union", "Indian", "Yes", "IndusInd",
                    "Federal", "IDFC", "RBL", "Bandhan", "Central", "IDBI", "IOB",
                    "Maharashtra", "DBS", "Equitas", "Ujjivan", "AU", "Dhanlaxmi"])]
top_websites.sort()

for name, url in top_websites:
    lines.append("")
    lines.append('  - group: "Bank Website"')
    lines.append(f'    name: "{name}"')
    lines.append(f'    url: "{url}"')
    lines.append("    interval: 5m")
    lines.append("    conditions:")
    lines.append('      - "[STATUS] == 200"')
    lines.append("    alerts: []")

# Add custom CSS for branding
lines.append("")
lines.append("custom-css: |")
lines.append("  body { background: #0a0a0a !important; }")
lines.append("  .main-header { background: #111 !important; border-bottom: 1px solid #222 !important; }")
lines.append("  .main-header .title { color: #e2e8f0 !important; font-family: 'Inter', sans-serif !important; font-weight: 600 !important; }")
lines.append("  .main-header .btn { color: #e2e8f0 !important; border-color: #333 !important; }")
lines.append("  .main-header .btn:hover { background: #1a1a1a !important; border-color: #10b981 !important; }")
lines.append("  .endpoint { background: #111 !important; border: 1px solid #222 !important; }")
lines.append("  .endpoint .status-badge.status-0 { background: #10b981 !important; }")
lines.append("  .endpoint .status-badge.status-1 { background: #ef4444 !important; }")
lines.append("  .endpoint-group-title { color: #e2e8f0 !important; font-size: 1.1rem !important; border-bottom: 2px solid #10b981 !important; }")
lines.append("  a { color: #10b981 !important; }")

result = "\n".join(lines) + "\n"

with open('config.yaml', 'w') as f:
    f.write(result)

print(f"Generated config with {len(netbanking)} netbanking + {len(top_websites)} website endpoints")
print(f"Total: {len(netbanking) + len(top_websites)} monitors")
