"""CTP 4 - Exercise 3: pseudonymisation is not anonymisation.
Student: Selim Abouleila
Run from CTP4:  python pseudo_kanon.py
"""
import hashlib
import hmac
import os
import re
import pandas as pd

c = pd.read_csv("../shopfast-kit/data/customers.csv", dtype=str).drop_duplicates()
c["email"] = c["email"].str.strip().str.lower()
c = c[c["email"].notna()].copy()

# ---------- Part A: Plain SHA-256 vs HMAC with a secret key ----------
c["email_sha256"] = c["email"].map(lambda e: hashlib.sha256(e.encode()).hexdigest())

# TODO A1: HMAC using a secret key (kept outside Git, e.g. env var)
SECRET = os.environ.get("SHOPFAST_HMAC_SECRET", "local-dev-secret-key-not-in-git").encode()
c["email_hmac"] = c["email"].map(lambda e: hmac.new(SECRET, e.encode(), hashlib.sha256).hexdigest())

leaked = pd.read_csv("../shopfast-kit/data/marketing_campaign_export.csv", dtype=str)
lookup = {hashlib.sha256(e.strip().lower().encode()).hexdigest(): e for e in leaked["email"].dropna()}

reid_plain = c["email_sha256"].map(lookup).notna().sum()
# TODO A2: attacker tries the same plain SHA-256 dictionary on email_hmac (without knowing SECRET)
reid_hmac = c["email_hmac"].map(lookup).notna().sum()
print(f"Part A - re-identified with {len(lookup)} leaked emails: plain SHA-256 = {reid_plain}, HMAC = {reid_hmac}")
# Why does it fail? Without SECRET, the attacker cannot compute matching HMAC digests from raw emails.
# Note: email_hmac is still PSEUDONYMOUS under GDPR because ShopFast holds SECRET and can reverse it.

# ---------- Part B: k-anonymity on quasi-identifiers ----------
c["birth_year"] = c["birth_date"].map(
    lambda v: int(re.search(r"(\d{4})", str(v)).group(1)) if re.search(r"(\d{4})", str(v)) else None
)
qi = ["postal_code", "birth_year", "loyalty_tier"]
k = c.groupby(qi, dropna=False)["customer_id"].transform("count")
print(f"Part B - baseline {qi}: {int((k == 1).sum())} of {len(c)} rows unique (k=1), {int((k < 5).sum())} with k<5")

# Clean simple helpers for generalisation
c["department"] = c["postal_code"].str.zfill(5).str[:2]
c["birth_decade"] = (c["birth_year"] // 10) * 10
c["loyalty_clean"] = c["loyalty_tier"].str.strip().str.lower().replace({"platinium": "platinum"})

country_map = {
    "fr": "FR", "france": "FR", "fra": "FR",
    "de": "DE", "germany": "DE", "allemagne": "DE", "deu": "DE",
    "be": "BE", "belgium": "BE", "belgique": "BE", "bel": "BE",
    "es": "ES", "spain": "ES", "espagne": "ES",
}
c["country_clean"] = c["country"].str.strip().str.lower().map(country_map)

# TODO B1: generalise to department + birth_decade + loyalty_clean
qi_b1 = ["department", "birth_decade", "loyalty_clean"]
k_b1 = c.groupby(qi_b1, dropna=False)["customer_id"].transform("count")
print(f"Part B1 - generalised {qi_b1}: {int((k_b1 == 1).sum())} unique (k=1), {int((k_b1 < 5).sum())} with k<5")

# TODO B2: generalise more -> country_clean + birth_decade + loyalty_clean
qi_b2 = ["country_clean", "birth_decade", "loyalty_clean"]
k_b2 = c.groupby(qi_b2, dropna=False)["customer_id"].transform("count")
print(f"Part B2 - generalised {qi_b2}: {int((k_b2 == 1).sum())} unique (k=1), {int((k_b2 < 5).sum())} with k<5")

# TODO B3: suppress (drop) remaining rows with k < 5
anon = c[k_b2 >= 5][qi_b2].copy()
lost = len(c) - len(anon)
pct_lost = round(100 * lost / len(c), 1)
print(f"Part B3 - suppressed {lost} of {len(c)} rows ({pct_lost}% lost); {len(anon)} rows remain with k >= 5")

print("""
When is an export anonymous enough to leave ShopFast? (3 lines)
1. All direct identifiers and reversible keys/hashes (customer_id, email, HMAC) are completely removed.
2. Quasi-identifiers (location, age, tier) are generalised so every remaining group has at least k >= 5 (ideally k >= 10) rows, and smaller groups are suppressed.
3. Re-identification is practically impossible even with external data, while keeping enough rows (low suppression loss) for the export to stay useful.
""")
