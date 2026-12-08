# CTP 4 — Privacy, Security & Access Control (ShopFast)

**Student:** Selim Abouleila

---

## Submission Checklist (All 6 Items)

1. **[`classification_matrix.csv`](./classification_matrix.csv)** *(and [`classification_matrix_template.csv`](./classification_matrix_template.csv))* — 16 columns from `customers`, `payments`, and `support_tickets` classified with personal data Y/N, category, sensitivity level (`internal` / `confidential` / `restricted`), clear-text access roles, masking rules, and quasi-identifiers (`postal_code + birth_date + loyalty_tier`).
2. **[`support_tickets_redacted.csv`](./support_tickets_redacted.csv) + [`presidio_scan.py`](./presidio_scan.py)** — Tuned Microsoft Presidio scan and redaction across 422 tickets.
3. **[`rbac.sql`](./rbac.sql) + [`test_access_output.txt`](./test_access_output.txt)** — Roles, masked views, salted hash view, and Row-Level Security (`ALL TESTS PASS`, 9/9).
4. **[`pseudo_kanon.py`](./pseudo_kanon.py)** — Plain SHA-256 vs. secret HMAC + `k`-anonymity generalisation and suppression (`12.1%` rows lost to reach `k >= 5`).
5. **[`erase_10423.sql`](./erase_10423.sql) + [`erasure_runbook.md`](./erasure_runbook.md) + [`ropa.csv`](./ropa.csv)** — Atomic GDPR Art. 17 erasure across both accounts of Camille Rousseau (`10423` & `11233`) with non-PII `governance.erasure_log` + 2 RoPA rows.
6. **[`retention_policy.md`](./retention_policy.md)** — 6-category retention schedule, legal hold rule, RACI, and purge audit logging.

---

## Exercise 1b — 3-Line Precision Note (20 Findings Checked)

1. Checking 20 `DATE_TIME` findings in `message` showed **0% precision (0/20)** — all 20 matched order numbers (`701180`), phone fragments (`06 25`), or IBAN chunks (`3000 4397`), whereas `agent_notes` `DATE_TIME` had **100% precision** on customer birth dates (`1949-05-28`).
2. Checking 20 `PERSON` findings in `message` showed **85% precision (17/20)** on real names (`Marianne Bruneau`, `Harro`, etc.), with 3 false `PERSON` labels on street/city addresses (`Sainte Édithnec`, `rue Lopez`, `95287 Poirier`) that are still address PII.
3. Removing `DATE_TIME` from `message` and keeping `DATE_TIME + PERSON` on `agent_notes` cut noisy alerts from **1,011** down to **471** targeted hits and preserved order IDs in `support_tickets_redacted.csv` (though the small English spaCy model `en_core_web_sm` still misses some French names like `Victoire`).

---

## Exercise 2 — PostgreSQL Access Control (`rbac.sql`)

- Created 4 job roles (`analyst`, `marketing`, `data_science`, `support_fr`) and assigned users (`ana`, `mkt`, `ds`, `sup_fr`).
- Revoked `raw` from `PUBLIC` and exposed least-privilege views:
  - `analytics.v_customers_masked` (`analyst`): initial (`A.`), masked email (`c***@orange.fr`), `country_code`, `loyalty_tier`, `birth_decade`.
  - `analytics.v_marketing_audience` (`marketing`): `WHERE has_marketing_consent` + 4 columns (`customer_id`, `first_name`, `email`, `loyalty_tier`).
  - `analytics.v_ds_churn_features` (`data_science`): salted SHA-256 `customer_pseudo_id` + order count and total spent.
  - Column-level `GRANT` + Row-Level Security (`USING (country_code = 'FR')`) on `analytics.customers` for `support_fr`.
- **Result:** All **9 / 9** tests in `test_access.py` pass (`ACCESS POLICY: ALL TESTS PASS`).

---

## Exercise 3 — Pseudonymisation vs. Anonymisation (`pseudo_kanon.py`)

- **Part A:** With 600 leaked emails, plain `SHA-256` re-identified **604 rows**; `HMAC` with a secret key cut re-identification to **0** (still **pseudonymous** under GDPR because ShopFast holds the secret key).
- **Part B:** `['postal_code', 'birth_year', 'loyalty_tier']` left **1,079 / 1,185 (91.1%)** rows unique (`k = 1`). Generalising to `['country_clean', 'birth_decade', 'loyalty_clean']` and suppressing `k < 5` lost **143 rows (12.1%)**, leaving **1,042 rows** with `k >= 5`.
- **When is an export anonymous enough to leave ShopFast? (3 lines):**
  1. All direct identifiers and reversible keys/hashes (`customer_id`, email, HMAC) are completely removed.
  2. Quasi-identifiers (location, age, tier) are generalised so every remaining group has at least `k >= 5` (ideally `k >= 10`) rows, and smaller groups are suppressed.
  3. Re-identification is practically impossible even with external data, while keeping enough rows (low suppression loss) for the export to stay useful.

---

## Exercise 4 — Erase Customer 10423 With Proof (`erase_10423.sql`)

- Found **2 duplicate accounts** for Camille Rousseau (`10423` & `11233`), plus 9 orders, 15 order items, 9 payments, 2 support tickets (`30421`, `30422`), and 1 row in `marketing_campaign_export`.
- Executed one transaction (`BEGIN; ... COMMIT;`): deleted both customer rows (`raw` & `analytics`) and marketing row, redacted both support tickets (`[REDACTED - GDPR ART. 17]`), cleared `payments.card_last4`, and unlinked `orders.customer_id` (keeping totals/dates for **10-year** French Commercial Code L123-22).
- Logged 7 non-PII rows in `governance.erasure_log`; all verification queries and Presidio re-scans on `30421`/`30422` return **0**.

---

## Exercise 5 — Data Retention Policy (`retention_policy.md`)

- Defined retention periods for 6 data categories: `Customer account` (3y inactivity), `Orders & invoices` (10y tax law), `Support tickets` (3y), `Marketing lists` (3y or immediate on opt-out), `Analytics aggregates` (5y / indefinite once `k >= 10` anonymous), and `Logs & backups` (30–90d backups, 1y access logs, 5y `erasure_log`).
- Defined **Legal Hold** (DPO / Legal Counsel only, tracked in `governance.legal_hold` with 90-day review blocking purge jobs) and **RACI**.
