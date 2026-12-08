# ShopFast — Data Retention Policy

**Version:** 1.0 · **Owner:** Sara Martin (Customer & Orders Owner) · **Approved by DPO on:** 1 Dec 2026 · **Review:** every 12 months

## 1. Purpose and scope
This policy enforces **GDPR Article 5.1(e) ("storage limitation")**: personal data must not be kept longer than needed for its purpose.  
It applies to all ShopFast PostgreSQL tables (`raw.*`, `analytics.*`), dbt models/DuckDB files, CSV exports, support tickets, and system backups.

## 2. Retention schedule
| Data category | Example tables | Retention period | Starts from | Legal or business reason | Action at the end (delete / anonymise / archive) |
|---|---|---|---|---|---|
| Customer account | `raw.customers`, `analytics.customers` | **3 years** of inactivity (or immediate on Art. 17 request) | Last login or last order date | Manage active customer relationship (CNIL standard for e-commerce); no reason to keep inactive profiles forever | **Delete** direct PII (or **anonymise** profile fields if linked orders are still in 10-year tax retention) |
| Orders & invoices | `raw.orders`, `raw.order_items`, `raw.payments`, `analytics.orders` | **10 years** (clear `card_last4` after payment settles / on erasure) | Order / invoice date | French Commercial Code Art. L123-22 requires keeping accounting/invoice records for 10 years | **Delete** after 10 years (while **anonymising** `customer_id` & `card_last4` immediately if customer asks for Art. 17 erasure earlier) |
| Support tickets | `raw.support_tickets` | **3 years** | Ticket closure date | Handle follow-up claims, refunds, and quality checks; after 3 years no longer needed | **Anonymise** with Presidio (redact PII in `message` & `agent_notes`, unlink `customer_id`) or **delete** |
| Marketing lists | `raw.marketing_campaign_export`, `analytics.v_marketing_audience` | **3 years** from last interaction or **0 days** on opt-out | Last click / purchase or consent date | GDPR Art. 6.1(a) consent & Art. 21 right to object (CNIL commercial prospecting rule) | **Delete** immediately when `has_marketing_consent = FALSE` or after 3 years of inactivity |
| Analytics aggregates | `analytics.v_ds_churn_features`, dbt `marts` (`fct_orders`, `dim_customers`) | **5 years** (or **indefinitely** once truly k-anonymous / aggregated) | Reporting period end | Long-term sales trends and churn KPIs; aggregated country/month metrics (`k >= 10`) have no personal data | **Anonymise / aggregate** (drop IDs & hashes, keep only group-level stats with `k >= 10`) |
| Logs & backups | DB backups, `governance.erasure_log`, access logs | **30–90 days** for DB backups; **1 year** for security/access logs; **5 years** for `erasure_log` | Creation / backup date | Disaster recovery (backups) and GDPR accountability proof (`erasure_log` stores no PII) | **Delete** expired backups automatically; replay `erasure_log` on any backup restore |

## 3. Legal hold
- **What it is:** A temporary freeze that stops scheduled deletion or anonymisation when data is needed as evidence (e.g., open fraud/payment dispute, court case, tax audit, or police request).
- **Who can place or lift it:** Only the **Data Protection Officer (DPO)** or **Legal Counsel** (never a developer or analyst alone).
- **How it is recorded:** Recorded in a `governance.legal_hold` table/register with `hold_id`, `target_table`, `record_id`, `reason`, `placed_by`, `placed_at`, and a mandatory `review_date` (every 90 days). Automated purge jobs must check `legal_hold` and skip held rows until the DPO lifts the hold.

## 4. Roles (RACI)
| Activity | Accountable / Approves | Responsible (Executes) | Consulted | Informed / Checks |
|---|---|---|---|---|
| **Define retention periods & rules** | Data Owner (`Sara Martin` / `Paul Girard`) | Data Steward (`Karim Benali`) | DPO & Legal | Data Custodian |
| **Approve policy & legal holds** | **DPO** | DPO / Legal Counsel | Data Owner | Data Custodian & Steward |
| **Run automated purge / anonymisation jobs** | Data Owner | **Data Custodian** (Data Engineering) | DPO (checks edge cases) | Data Steward |
| **Check & audit purge results** | **DPO** | **Data Steward** (`Karim Benali`) | Data Custodian | Data Owner |

## 5. Evidence
Every purge or anonymisation run writes one non-PII row to `governance.retention_log` (and `governance.erasure_log` for DSARs) containing:
- `job_id` / `request_id`, `table_name`, `action` (`DELETE` / `ANONYMISE` / `SKIPPED_LEGAL_HOLD`), `rows_affected`, `legal_basis`, and `executed_at` timestamp — **with zero personal data inside the log**.
- Quarterly verification query counts and Presidio scan results are archived for DPO audit.
