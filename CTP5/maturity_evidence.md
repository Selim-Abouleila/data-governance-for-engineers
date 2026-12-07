# Evidence for the maturity scores

I filled in [maturity_assessment.csv](maturity_assessment.csv) on 7 December 2026. I kept the original rubric in [maturity_assessment_template.csv](maturity_assessment_template.csv).

## How I used the dates

18 November and 2 December are the start and end checkpoints named in the exercise. I used them for a classroom before-and-after comparison. The starting scores are assumptions about the case, and the ending scores include work completed after 2 December. They are not verified measurements of ShopFast on those exact dates.

The repository history starts with CTP2 on 24 November. CTP3 was committed on 25 November. The CTP5 contract and KPI work were committed on 7 December. There is no complete audit of the state on 18 November or 2 December.

The weekly snapshots are extra context. W43 covers 19-25 October and W48 covers 23-29 November 2026. I did not treat either week as an exact measurement for the two requested dates.

## Why I chose the scores

| Area | Assumed start | End checkpoint | Evidence and limit |
| --- | --- | --- | --- |
| Ownership and roles | 2 | 3 | The [gold model file](../CTP3/shopfast_dbt/models/marts/_marts.yml) names Paul Girard or Sara Martin as Owner and Karim Benali as Steward. The new RACI is still a proposal, so I cannot say it is used every day. |
| Data quality | 2 | 3 | The [CTP2 scorecard](../CTP2/quality_scorecard.csv) has rules and severities. The [CTP5 test output](step2_results.txt) shows good data passing and the cents batch failing. I found no proof of running alerts or delivery-time monitoring. |
| Metadata and catalog | 2 | 3 | The [CTP3 checker output](../CTP3/governance_check.txt) records 58/58 documented columns. The catalog is generated from code, but no CI job keeps it updated automatically. |
| Privacy and security | 2 | 3 | Local CTP4 files show classification, role-based access and masking. Its saved access-test output has 9 passing checks. W48 still has only 6 of 8 access grants reviewed. See the local-evidence note below. |
| Data lifecycle | 1 | 3 | The local CTP4 retention policy has a written schedule for six data categories and an erasure runbook. A written schedule or manual deletion does not prove that regular purge jobs run. |
| Contracts and change | 1 | 3 | The [payment contract](contracts/payments.yaml) and [change-check output](step3_results.txt) show rules and breaking-change checks. This work was done on 7 December. The example workflow does not block merges because it is inactive. |
| Metrics and reporting | 2 | 3 | The [KPI file](governance_kpis.csv) has seven calculated measures, proposed targets, owners and actions. It was completed on 7 December. There is no history of monthly reviews. |

The low starting scores describe the assumed starting case: some owners, checks, descriptions and counts existed, but there was no shared retention schedule or working change contract. The files do not prove these starting scores on 18 November.

I chose level 3, **Defined**, for the end checkpoint because the rules and responsibilities are written down. I did not give level 4, **Managed**, just because scripts exist. Level 4 needs evidence that the controls run regularly and are used in practice. Level 5 would also need evidence that governance results improve business decisions.

## Local CTP4 evidence

I inspected `CTP4/classification_matrix.csv`, `CTP4/rbac.sql`, `CTP4/test_access_output.txt`, `CTP4/retention_policy.md` and `CTP4/erasure_runbook.md` in the local workspace. They were untracked and are not included in the CTP5 commit. The privacy and lifecycle scores rely partly on these local files; the summaries above say what I observed. I did not rerun their tests or treat their approval text as proof of real company approval.

The CTP3 checker covers 58 columns in the dbt project. The supplied KPI snapshot covers 31 columns. These are different source scopes, so I did not combine the counts.
