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

Only Step 1 is complete. The contract TODOs, policy, KPIs and maturity assessment are still starter material. The workflow inside `ci_example` is an example, not an active GitHub workflow.
