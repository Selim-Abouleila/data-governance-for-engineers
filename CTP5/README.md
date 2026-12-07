# CTP5 - Data contracts and governance

## Step 1 - Run the starter contract

Completed on 7 December 2026.

The goal was to run the starter before adding any new rules. All 10 supplied files were copied from the CTP5 ZIP and checked against the originals. They were unchanged at this step.

### Setup

Run these commands in PowerShell from the repository folder:

```powershell
cd CTP5
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\datacontract.exe --version
```

The CLI version is `1.2.10`, matching the course CI example. This run used Python `3.11.2`, DuckDB `1.5.6` and ibis `12.0.0`. The local environment is ignored by Git. The UTF-8 settings let Windows save the CLI symbols correctly.

### Commands and results

Run these from `CTP5`, because the CSV paths in the contract are relative to the working directory:

```powershell
.\.venv\Scripts\datacontract.exe lint payments_contract_starter.yaml
.\.venv\Scripts\datacontract.exe test --server batch_2 payments_contract_starter.yaml
.\.venv\Scripts\datacontract.exe test --server history payments_contract_starter.yaml
```

| Command | Result | Checks passed | Exit code |
| --- | --- | --- | --- |
| Lint the starter | Passed | 1 | 0 |
| Test `batch_2` | Passed | 8 | 0 |
| Test `history` | Passed | 8 | 0 |

The package check also reported `No broken requirements found.` The full command output is saved in [step1_results.txt](step1_results.txt).

### What this shows

Lint checks whether the contract follows the ODCS format. The data test checks the selected CSV against the rules in the contract.

Each data test reported these eight checks:

- Three fields are present: `payment_id`, `order_id` and `payment_date`.
- Those three fields have no missing values.
- `payment_id` has no duplicate values.
- The table has more than 100 rows.

The bad batch still passed. The starter says that amounts are in euros, but it does not yet have an executable amount rule. A passing test only tells us that the checks which ran passed. It does not prove that every value is correct.

The original starter and Step 1 output are kept so we can compare the baseline with the completed contract below.

## Step 2 - Complete and check the payments contract

Completed on 7 December 2026.

The completed contract is [contracts/payments.yaml](contracts/payments.yaml). It has version `1.0.0` and status `active`. It uses the course rules and keeps the original ownership, delivery information and CSV paths.

### Five fields added

| Field | Logical type | Can its value be empty? | Meaning and rule |
| --- | --- | --- | --- |
| `method` | string | No | `card`, `paypal`, `apple_pay` or `bank_transfer` |
| `amount` | number | No | Amount in euros; for example, `12.50` means EUR 12.50 |
| `currency` | string | No | Only `EUR` |
| `card_last4` | string | Yes | Last four card digits, when available; classified `confidential` and tagged `pii` |
| `status` | string | No | `captured` or `refunded` |

For `method`, `currency` and `status`, `invalidValues` counts values outside the allowed list. `mustBe: 0` means there must be zero invalid values. `required: true` separately checks that values are not missing.

`card_last4` is text because digits such as `0042` should keep their leading zeros. It can be empty, but the CSV column must still exist. Its classification and tag describe its sensitivity; they do not mask the data or restrict access by themselves.

### Two amount rules

The first rule counts amounts that are zero, negative or above EUR 2,000:

```sql
SELECT COUNT(*) FROM payments WHERE amount <= 0 OR amount > 2000
```

The result must be `0`. One bad payment is enough to fail this rule, even if the average looks normal.

The second rule checks the average across the file:

```sql
SELECT AVG(amount) FROM payments
```

The result must be between EUR 50 and EUR 500, including the limits. This can catch a shift across the whole file even when individual payments stay below EUR 2,000. These thresholds come from the supplied course example. The historical data supports them: its largest amount is EUR 1,400.79 and its average is about EUR 235.92.

These are checks for this exercise, not universal limits for every business. They catch the supplied cents batch; they do not prove that every amount is correct or enforce exactly two decimal places. The CLI output also does not report separate type checks for these CSV fields.

### Commands and results

From `CTP5`, with the same environment as Step 1:

```powershell
.\.venv\Scripts\datacontract.exe lint contracts/payments.yaml
.\.venv\Scripts\datacontract.exe test --server history contracts/payments.yaml
.\.venv\Scripts\datacontract.exe test --server batch_2 contracts/payments.yaml
```

| Check | Result | Exit code |
| --- | --- | --- |
| Lint | 1 check passed | 0 |
| History: 4,902 rows | All 22 checks passed | 0 |
| Batch 2: 600 rows | 20 checks passed; both amount rules failed | 1 |

The bad batch has 587 amounts above 2,000 and an average of 18,922.69. Its failure is the expected result: the new rules now detect the problem that passed in Step 1. The full command output is saved in [step2_results.txt](step2_results.txt).

Steps 1 and 2 are complete. Breaking-change comparisons, the policy, KPIs and maturity assessment are still to do. The workflow inside `ci_example` is an example, not an active GitHub workflow; setting `status: active` does not automatically run the checks on future deliveries.
