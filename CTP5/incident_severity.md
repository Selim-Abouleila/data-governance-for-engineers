# Proposed data quality incident rules

These are proposed rules for the CTP5 exercise. The [CTP2 scorecard](../CTP2/quality_scorecard.csv) uses High, Medium and Low labels, but it does not give response times. The targets below are new proposals, not measured results or approved company rules.

| Level | Example | Who to alert | First-response target |
| --- | --- | --- | --- |
| High | Wrong payment units, duplicate primary keys or a missing payments delivery affecting Finance reports | Owner, Steward and Custodian; Owner informs affected report users | Custodian acknowledges and starts checking within 1 elapsed hour of detection |
| Medium | A limited data issue with no known effect on financial totals or critical reports | Owner, Steward and Custodian | Steward acknowledges and starts checking within 1 working day of detection |
| Low | A description typo with no effect on values or reports | Steward; keep Owner informed | Steward acknowledges and starts checking within 5 working days of detection |

A first response means someone has accepted the problem and started checking its impact. It does not mean the problem is already fixed. For this proposal, working days are Monday to Friday, excluding French public holidays, with working hours from 09:00 to 17:00 Europe/Paris. High incidents use elapsed time, including outside these hours.

The Custodian holds any delivery that fails a required rule. A High incident must be reported immediately, without waiting for the response deadline. Keep the last approved data available with its date clearly shown, rather than silently replacing it with failed data.

The Steward checks the cause, and the Custodian fixes the data or pipeline. Save the failed result, affected files/reports, assigned people and actions. Rerun the current checks before release. The Owner approves release only when checks pass or a valid Council exception covers every remaining failure, and tells affected users what happened. If the fix will take longer, the Owner records the next update time and keeps users informed.

For payments and revenue, the Owner is Paul Girard and the Steward is Karim Benali. Include Sara Martin when Sales reports are affected, as described in the [CTP3 impact note](../CTP3/impact_payments_cents.md). That note uses older CTP2 limits; the [CTP5 contract](contracts/payments.yaml) is the reference for the current payment checks.

A low-impact documentation issue does not by itself stop otherwise passing data. Any exception to a required rule needs the Data Council's written decision under the [policy](data_quality_policy.md#8-exceptions-and-review). Wrong payment units and duplicate primary keys are not eligible for an exception.
