# CTP5

In this CTP, I use a data contract to check the payments files. A data contract is a list of rules that the data must follow.

Steps 1 and 2 were done on 7 December 2026.

## Step 1 - Try the starter file

I copied the 10 files from the ZIP into this folder. I kept them as they were so I could first see what the starter contract checked.

### Setup

I used Data Contract CLI version `1.2.10`. These are the setup commands, starting from the main project folder in PowerShell:

```powershell
cd CTP5
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\datacontract.exe --version
```

The `.venv` folder holds the Python tools. It is not uploaded to GitHub. The UTF-8 settings help Windows save the symbols in the output correctly.

### Run the checks

Run the commands from inside `CTP5` so the tool can find the CSV files.

```powershell
.\.venv\Scripts\datacontract.exe lint payments_contract_starter.yaml
.\.venv\Scripts\datacontract.exe test --server batch_2 payments_contract_starter.yaml
.\.venv\Scripts\datacontract.exe test --server history payments_contract_starter.yaml
```

`lint` checks that the contract follows the required format. `test` checks the data using the rules in the contract.

| Check | Result |
| --- | --- |
| Lint | Passed |
| Bad cents file (`batch_2`) | All 8 checks passed |
| Old payments file (`history`) | All 8 checks passed |

The starter only checked that three columns existed and had no empty values: `payment_id`, `order_id` and `payment_date`. It also checked that payment IDs were unique and that the file had more than 100 rows.

The bad file passed because there was no rule checking the amounts yet. Writing "amounts are in euros" in a description does not create a check.

The full output is in [step1_results.txt](step1_results.txt). I kept the starter file so I can compare it with Step 2.

## Step 2 - Add the missing rules

I made [contracts/payments.yaml](contracts/payments.yaml). Its version is `1.0.0` and its status is `active`.

### Add five fields

| Field | Type in the contract | Can the value be empty? | What it means |
| --- | --- | --- | --- |
| `method` | string (text) | No | `card`, `paypal`, `apple_pay` or `bank_transfer` |
| `amount` | number | No | Amount in euros. For example, `12.50` means EUR 12.50 |
| `currency` | string (text) | No | Only `EUR` is allowed |
| `card_last4` | string (text) | Yes | The last four card digits, when available |
| `status` | string (text) | No | `captured` or `refunded` |

`invalidValues` counts values that are not in the allowed list. `mustBe: 0` means there must be zero bad values. For example, one `klarna` payment would give a count of `1` and fail.

`required: true` means a value cannot be empty. For `card_last4`, I used `required: false`, so it can be empty. The column still has to exist in the file.

I used text for `card_last4` so a value like `0042` can keep its zeros. I marked it as `confidential` and added the `pii` tag because it is sensitive data. These labels do not hide the value or control who can see it.

### Check the amounts

I added two rules from the course example. Both rules must pass.

The first rule counts amounts that are zero, negative or above EUR 2,000:

```sql
SELECT COUNT(*) FROM payments WHERE amount <= 0 OR amount > 2000
```

The count must be `0`. Even if the average is EUR 120, one payment of EUR 2,500 makes this rule fail.

The second rule checks the average of all amounts in the file:

```sql
SELECT AVG(amount) FROM payments
```

The average must be between EUR 50 and EUR 500. Exactly 50 or 500 is also allowed. If every payment is EUR 1,000, the first rule passes but the average rule fails.

The old payments file fits these limits. Its biggest payment is EUR 1,400.79 and its average is about EUR 235.92.

These rules catch the cents problem in this exercise. They do not prove that every amount is right. They also do not check the number of decimal places. The output does not show separate checks for the column types.

### Run the checks again

Run these commands from `CTP5`:

```powershell
.\.venv\Scripts\datacontract.exe lint contracts/payments.yaml
.\.venv\Scripts\datacontract.exe test --server history contracts/payments.yaml
.\.venv\Scripts\datacontract.exe test --server batch_2 contracts/payments.yaml
```

| Check | Result | Exit code |
| --- | --- | --- |
| Lint | Passed | 0 |
| Old payments file: 4,902 rows | All 22 checks passed | 0 |
| Bad cents file: 600 rows | 20 checks passed and both amount rules failed | 1 |

Exit code `0` means the checks passed. Exit code `1` here means a check failed.

The bad file has 587 amounts above 2,000. Its average is 18,922.69. It should fail, and now it does. The full output is in [step2_results.txt](step2_results.txt).

## Still to do

I still need to compare contract changes, write the data quality policy, calculate the KPIs and fill in the maturity assessment.

The GitHub workflow in `ci_example` is only an example for now. Marking the contract as `active` does not make the checks run automatically.
