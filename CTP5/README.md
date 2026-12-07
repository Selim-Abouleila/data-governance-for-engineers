# CTP5

In this CTP, I use a data contract to check the payments files. A data contract is a list of rules that the data must follow.

Steps 1 to 6 were done on 7 December 2026.

## Final deliverables

| Required item | File |
| --- | --- |
| Payments contract | [contracts/payments.yaml](contracts/payments.yaml) |
| Five-line reply with versions and dates | [reply_to_payments_team.md](reply_to_payments_team.md) |
| One-page data quality policy | [data_quality_policy.md](data_quality_policy.md), with a [one-page PDF](output/pdf/data_quality_policy.pdf) |
| Seven KPIs with targets, owners and actions | [governance_kpis.csv](governance_kpis.csv) |
| Maturity scores with evidence | [maturity_assessment.csv](maturity_assessment.csv) and [evidence notes](maturity_evidence.md) |

The final check output is in [final_checks.txt](final_checks.txt). The policy, KPI assignments and migration dates are proposals for the exercise. The maturity file clearly states its date assumptions.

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

## Step 3 - Check changes to the contract

A breaking change is a change that can stop an existing report or program from working correctly.

I compared my contract with the two files from the course. The current contract goes first in the command, then the proposed one. These commands run from `CTP5`:

```powershell
.\.venv\Scripts\datacontract.exe breaking contracts/payments.yaml payments_contract_v2_PROPOSED.yaml
$LASTEXITCODE
.\.venv\Scripts\datacontract.exe breaking contracts/payments.yaml payments_contract_v1_1_nonbreaking.yaml
$LASTEXITCODE
```

`$LASTEXITCODE` shows the result of the command just before it.

| Proposed file | What changes | Result |
| --- | --- | --- |
| `payments_contract_v2_PROPOSED.yaml` | Removes `amount` and adds `amount_cents` | Exit code 1: a breaking change was found |
| `payments_contract_v1_1_nonbreaking.yaml` | Adds optional `payment_channel` | Exit code 0: no breaking error, but warnings need a review |

### Why the cents change fails

The tool reports an error because `amount` is removed. An old report that asks for `amount` would no longer find it.

The new field also uses a different unit and type. For example, EUR 12.50 becomes 1250 cents. A report that reads 1250 as euros would show an amount 100 times too large. The old type is `number`; the new type is `integer`.

I also found three problems by reading the proposed file:

- Its filename says v2, but the version inside is still `1.1.0`. Removing the old field needs a major version such as `2.0.0` and an agreed plan.
- The general description still says amounts are in euros.
- Both SQL checks still use `amount`, even though that field was removed. Their limits are also still in euros.

I kept this supplied file as it was because it is the proposal being reviewed.

### Why the optional field passes

The v1.1 file keeps `amount` in euros and adds `payment_channel` with `required: false`. Existing reports can keep using the old fields. This is a minor change, so version `1.1.0` fits.

The tool prints two warning rows in its summary. They point to the changed amount SQL. My rule says `amount <= 0 OR amount > 2000`; the supplied rule says `amount > 2000 OR amount <= 0`. I checked them: they have the same meaning. The order of these two conditions does not change which amounts fail.

This command checks changes between contracts. It does not test the CSV data. As seen in Step 2, an optional value can be empty, but the CSV tester still expects the column to exist.

I also ran `changelog` to list the differences:

```powershell
.\.venv\Scripts\datacontract.exe changelog contracts/payments.yaml payments_contract_v2_PROPOSED.yaml
.\.venv\Scripts\datacontract.exe changelog contracts/payments.yaml payments_contract_v1_1_nonbreaking.yaml
```

Both `changelog` commands finished with exit code 0. That only means they listed the changes successfully. The `breaking` command is the one used to check for breaking errors. The full output is in [step3_results.txt](step3_results.txt).

### Read the example GitHub checks

I reviewed [data-contracts.yml](ci_example/.github/workflows/data-contracts.yml). It has three steps in one job:

1. `lint` checks the contract format.
2. `test` checks the old payments data against the contract.
3. `breaking` compares the contract from the branch being merged into with the proposed contract. For a pull request into `main`, it compares against `main`.

The workflow is still an example. GitHub looks for workflows in `.github/workflows` at the main project folder, not inside `CTP5/ci_example`. See the [GitHub workflow guide](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

To use it here later, the file filter would need `CTP5/contracts/**`, and the `git show` path would need `CTP5/contracts/payments.yaml`. The CLI commands would still use `contracts/payments.yaml`, run from `CTP5`. The job would also need to be a required check in the branch rules to block a merge when it fails. See the [branch protection guide](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches).

### Who should approve the change?

The example [CODEOWNERS](ci_example/CODEOWNERS) lists `@shopfast/payments-team` as the producer and `@shopfast/finance-data` as the main consumer. The course expects both sides to agree on a breaking change.

The comment in that file says both must approve. However, GitHub accepts approval from either listed owner when code-owner review is required. Listing two teams alone does not force both to approve. The example would need real teams with access and a separate way to enforce approval from each team. See [GitHub's CODEOWNERS guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).

This CODEOWNERS file is also only an example. GitHub reads it from `.github`, `docs` or the main project folder. I have not enabled these example files or changed the branch rules.

### My reply to the payments team

My five-line reply is in [reply_to_payments_team.md](reply_to_payments_team.md). It proposes keeping `amount` in euros while adding optional `amount_cents`. Both fields stay available while the reports are updated.

The reply gives proposed dates for adding the new field, moving the reports and removing the old field in version `2.0.0`. The teams still need to agree to those dates. This is a written exercise reply; it has not been sent to anyone.

## Step 4 - Write the data quality policy

I wrote [data_quality_policy.md](data_quality_policy.md) in simple English. It covers the payments feed, the gold reporting tables and the inputs they use. Gold means the tables prepared for business reports.

A [PDF copy](output/pdf/data_quality_policy.pdf) is also included. I checked that it fits on one A4 page and that the text and tables are readable.

This is a draft for the exercise. The Data Council has not approved it. The Owner and response times in it are proposals.

There are three different things to understand:

| Term | Simple meaning | Example |
| --- | --- | --- |
| Policy | What we expect and why | Data used in reports must meet agreed quality rules |
| Standard | The exact rule we can measure | Payment IDs must be 100% unique |
| Procedure | How we do the work | Run the payment checks and save the output |

The policy has five principles, four quality standards and a RACI table with five activities. RACI explains who does the work and who has final responsibility.

- The **Owner** has final responsibility for a data problem and approves release when checks pass or a valid Council exception covers the remaining failures.
- The **Steward** understands the data and helps find the cause.
- The **Custodian** runs the checks and fixes technical problems.
- The **Data Council** approves the policy and any allowed temporary exceptions.

For example, if the cents batch fails, we hold it, alert the responsible people, fix it and rerun the checks. We do not put it into reports just because someone needs the report quickly.

I also wrote [incident_severity.md](incident_severity.md). CTP2 had High, Medium and Low labels, but no response-time table or quality RACI table was in this checkout. I kept those labels and proposed response targets of 1 hour, 1 working day and 5 working days. These are times to start dealing with the issue, not promises that every issue will be fixed by then.

The payment limits and daily delivery deadline come from the current CTP5 contract. Some older CTP2 payment limits were different. I propose measuring latency from source export to receipt; the contract does not define those measurement points. The CSV checks we ran do not prove that deliveries arrive on time.

## Step 5 - Calculate the governance KPIs

I filled in [governance_kpis.csv](governance_kpis.csv) using the supplied [weekly snapshots](governance_metrics_snapshots.csv). I kept the original template and snapshots unchanged.

A KPI is a number that helps us see how we are doing. A target is the result we want to reach. For these KPIs, I divide the number that meets the rule by the total, then multiply by 100.

For example, 6 of 8 open access grants were reviewed in W48:

```text
6 / 8 * 100 = 75%
```

### Results

| KPI | W43 | W48 | Target | W48 status |
| --- | --- | --- | --- | --- |
| Ownership coverage | 28.57% | 100.00% | 95% | GREEN |
| Documentation coverage | 12.90% | 87.10% | 95% | AMBER |
| PII protection | 0.00% | 100.00% | 100% | GREEN |
| Quality test pass rate | 75.00% | 86.36% | 100% | RED |
| Timeliness | 60.00% | 80.00% | 100% | RED |
| Access review | 14.29% | 75.00% | 100% | RED |
| DSAR on time | 0.00% | 100.00% | 100% | GREEN |

The CSV includes a definition and a formula for each KPI. Its `status_RAG` column means the status for W48, the latest supplied week. W43 is the earlier comparison.

### What the colours mean

- **GREEN:** the value meets or beats the target.
- **AMBER:** the value is below the target, but no more than 10 percentage points below it.
- **RED:** the value is more than 10 percentage points below the target.

For a 95% target, GREEN starts at 95%, AMBER starts at 85%, and anything below 85% is RED. For a 100% target, AMBER starts at 90%. I choose the status using the full value before rounding the displayed percentage to two decimals.

### Definitions and targets

Documentation coverage means documented columns: `27 / 31 * 100 = 87.10%` in W48. Four columns still need documentation. Model descriptions are a separate measure in the source file.

The test pass rate means passing checks, not correct records. The supplied W48 snapshot has 19 passing checks out of 22. These historical snapshot numbers are separate from the contract tests we ran in Step 2.

DSAR means data subject access request. Here, I use the supplied count closed within 30 days divided by the count received. This assumes the two counts refer to the same group of requests; the summary file does not prove that. The result is a classroom measure, not proof of legal compliance. If no requests were received, the rate would be `N/A`, not 0% or 100%. W43 and W48 both have one request, so their rates can be calculated.

I kept the template's 95% ownership target and chose 95% for column documentation. I chose 100% for the other five KPIs. These targets, KPI owner assignments and action dates are proposals for the exercise, with a review date of 14 December 2026. A programme target does not change the policy: every covered reporting table still needs an owner, and failed data still needs to be handled properly.

### Actions for the RED KPIs

| KPI | Proposed action | Proposed owner | Due date |
| --- | --- | --- | --- |
| Quality test pass rate | Investigate the 3 failing tests, fix the causes and rerun them | Karim Benali (Data Steward) | 14 December 2026 |
| Timeliness | Find why 1 of 5 gold loads was late, fix the cause and check the next week of deliveries | Data Platform Team (Custodian) | 14 December 2026 |
| Access review | Review the 2 outstanding grants, record the decisions and remove unapproved access | Data Platform Team (Custodian) | 14 December 2026 |

These are planned actions, not completed fixes. I added action, owner and date columns to the CSV. They are filled for W48 RED rows and left empty for the other rows.

I checked all 14 percentages against the source counts, the RAG boundaries and the zero-denominator case. W48 has 3 GREEN, 1 AMBER and 3 RED KPIs.

## Step 6 - Fill in the maturity assessment

I completed [maturity_assessment.csv](maturity_assessment.csv) for the seven areas in the template. The scale goes from 1, Initial, to 5, Optimised.

| Area | 18 November start estimate | 2 December end checkpoint |
| --- | --- | --- |
| Ownership and roles | 2 | 3 |
| Data quality | 2 | 3 |
| Metadata and catalog | 2 | 3 |
| Privacy and security | 2 | 3 |
| Data lifecycle | 1 | 3 |
| Contracts and change | 1 | 3 |
| Metrics and reporting | 2 | 3 |

These are retrospective classroom scores recorded on 7 December. The starting scores are assumptions, and the end scores include later lab work. I cannot prove the exact state on both requested dates. The [evidence notes](maturity_evidence.md) explain the files used and these limits. The same warning is included in every CSV row.

Level 3 means the rules, roles and documents are defined. Level 4 would need proof that controls such as alerts, CI checks and purge jobs run regularly. I did not give level 4 just because there is an example script.

The privacy and lifecycle scores also use local CTP4 files. Those files were not part of this CTP5 commit; the evidence notes identify them and describe what I checked.

## Final check

All five requested deliverables are present. I reran the contract checks and checked the reply length, policy page count, KPI calculations, RED actions and maturity rows. The exact results are saved in [final_checks.txt](final_checks.txt).

There is no unfinished CTP5 deliverable in this plan. The optional live GitHub CI demo and six-week chart were not part of the required submission. We can return to the learning questions later.
