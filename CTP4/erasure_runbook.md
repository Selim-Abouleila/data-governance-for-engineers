# Erasure runbook — request DSAR-2026-014 (Camille Rousseau)

**Deadline:** one month from receipt (GDPR art. 12.3) → **1 January 2027** (received 1 Dec 2026)  
**Owner of the decision:** Sara Martin (Customer & Orders Owner)   **DPO informed on:** 1 Dec 2026 (ShopFast DPO)   **Executed by (custodian):** Selim Abouleila

## 1. Identify the person (all accounts!)
| System / table | How we searched | IDs found |
|---|---|---|
| `raw.customers` | Case-insensitive match on email (`camille.rousseau@orange.fr`) and full name (`Camille Rousseau`) | `10423`, `11233` (2 duplicate accounts!) |

## 2. Inventory of her data (use lineage from CTP 3 + your inventory from the CM 2 lab)
| Where | What | Action: DELETE / ANONYMISE / KEEP | Legal reason if kept | Rows |
|---|---|---|---|---|
| `raw.customers` | Name, email, phone, birth date, address, city, postal code, tier | **DELETE** (both IDs `10423` & `11233`) | — | 2 |
| `raw.orders` | 9 orders (7 on `10423`, 2 on `11233`) | **ANONYMISE & KEEP** (`customer_id = 'ERASED'`, keep amounts/dates) | French Commercial Code Art. L123-22 (10-year invoice/accounting archive) | 9 |
| `raw.payments` | 9 payments linked to her 9 orders (5 with `card_last4`) | **ANONYMISE & KEEP** (`card_last4 = NULL`, keep amounts/dates) | French Commercial Code Art. L123-22 (10-year accounting archive; card digits removed) | 9 |
| `raw.support_tickets` | 2 tickets (`30421`, `30422`) with phone, email, address, birth date | **ANONYMISE** (`customer_id = 'ERASED'`, replace `message` & `agent_notes` with `[REDACTED - GDPR ART. 17]`) | Keep anonymous ticket stats without PII | 2 |
| `raw.marketing_campaign_export` | Spring 2026 email list row (`10423`) | **DELETE** | — (consent withdrawn, GDPR Art. 17 & 21) | 1 |
| `analytics.*` / dbt DuckDB file | `analytics.customers` (2 rows) & `analytics.orders` (9 rows) + `CTP3/shopfast_dbt/shopfast.duckdb` | **DELETE** `analytics.customers`; **ANONYMISE** `analytics.orders` (`customer_id = NULL`); rebuild `shopfast.duckdb` | 10-year accounting accuracy for order revenue | 2 / 9 |
| CSV files, exports, OpenRefine projects | `CTP2/customers_clean.csv`, OpenRefine projects, `shopfast-kit/data/` | Remove her rows / re-export `customers_clean.csv` and delete old OpenRefine projects after DB erasure | — (local copies have no legal reason to keep PII) | 2 |
| Backups and logs | Read-only DB snapshots & logs | **KEEP** until normal backup expiry (30–90 days); replay `erase_10423.sql` on any restore | Technical impossibility of editing old snapshots + audit trail | — |

## 3. Execution (SQL file name, date, who)
- **File:** `erase_10423.sql` (wrapped in one `BEGIN; ... COMMIT;` transaction)
- **Date:** 1 December 2026
- **Executed by:** Selim Abouleila (Custodian)
- **Audit table:** Logged all 7 actions in `governance.erasure_log` with `request_id = 'DSAR-2026-014'`, table name, action, row count, legal reason, and timestamp (**zero personal data stored in the log**).

## 4. Verification (queries proving nothing is left, Presidio re-scan)
- `SELECT count(*) FROM raw.customers WHERE customer_id IN ('10423','11233') OR lower(trim(email))='camille.rousseau@orange.fr';` → **`0`**
- `SELECT count(*) FROM analytics.customers WHERE customer_id IN (10423,11233) OR lower(trim(email))='camille.rousseau@orange.fr';` → **`0`**
- `SELECT count(*) FROM raw.marketing_campaign_export WHERE customer_id IN ('10423','11233') OR lower(trim(email))='camille.rousseau@orange.fr';` → **`0`**
- `SELECT count(*) FROM raw.orders WHERE customer_id IN ('10423','11233');` → **`0`**
- `SELECT count(*) FROM raw.payments p JOIN raw.orders o ON p.order_id=o.order_id WHERE o.order_id IN ('703480','701569','703739','703853','700061','700159','702679') AND p.card_last4 IS NOT NULL;` → **`0`**
- **Presidio re-scan on tickets `30421` & `30422`:** `message=[]`, `agent_notes=[]` (**0 PII findings left**).

## 5. Answer to the customer (5 lines: what was deleted, what is kept and why, until when)
> Dear Camille,  
> We have processed your GDPR Article 17 erasure request (Ref: `DSAR-2026-014`) across both of your ShopFast accounts (`10423` and `11233`).  
> Your customer profile, contact details, support message personal data, card last-4 digits, and marketing campaign entry have been permanently deleted or anonymised, and you will no longer receive promotional emails.  
> In accordance with French accounting law (Commercial Code Art. L123-22), we are legally required to keep your anonymised order and payment totals (with no link to your identity) for **10 years** from the transaction date, after which they will be deleted.  
> Existing system backups containing older snapshots will automatically expire on our standard backup cycle and will be re-erased if a restore is ever needed.
