# ShopFast - Data Quality Policy

**Version:** 0.1 draft | **Date:** 7 December 2026 | **Proposed owner:** Paul Girard (Finance)
**Approval:** Data Council pending. This is a policy proposal for the CTP5 exercise.

## 1. Purpose

The cents incident made payment amounts look 100 times too large. This policy sets common rules so wrong data does not reach Finance and Sales reports.

## 2. Scope

Year 1 covers the payments feed, gold tables `fct_orders` and `dim_customers`, and their customer, order and payment inputs. Other raw data and test datasets are outside this first scope.

## 3. Five principles

1. Each covered table has a named Owner and Steward.
2. Data used in reports must meet agreed quality rules.
3. Failed data stays on hold until corrected or covered by an approved exception.
4. Changes to names, types or units need consumer agreement.
5. Problems and exceptions must have a written record and a deadline.

## 4. Standards

| Dimension | Rule and threshold |
| --- | --- |
| Completeness | Required fields: 100% filled. Optional fields, such as `card_last4`, are excluded. |
| Uniqueness | Primary keys: 100% unique. No duplicate `payment_id`. |
| Validity | Zero invalid codes or units. Payments: EUR, allowed methods/statuses, each amount > 0 and <= 2,000; file average 50-500 EUR. |
| Timeliness | Payments delivered daily before 06:00 Europe/Paris; latency <= 24 hours, measured from source export to receipt. |

## 5. Roles (RACI)

A = final responsibility; R = does the work; C = gives advice; I = kept informed.

| Activity | Owner | Steward | Custodian | Council |
| --- | --- | --- | --- | --- |
| Set quality rules | A | R | C | C |
| Run checks and save results | I | C | A/R | I |
| Investigate and fix problems | A | R | R | I |
| Approve temporary exceptions | R | C | C | A |
| Review and approve this policy | R | C | C | A |

Owner = business owner; Steward = data expert; Custodian = data platform team. These assignments are proposed.

## 6. Incident handling

Hold failed data and alert the Owner, Steward and Custodian. First-response targets: High within 1 elapsed hour, Medium within 1 working day, Low within 5 working days of detection. Rerun checks before release. The Owner approves release only when checks pass or a valid Council exception covers every remaining failure. See the [proposed severity table](incident_severity.md), based on the labels in the [CTP2 scorecard](../CTP2/quality_scorecard.csv).

## 7. Procedures

Use the [current payment contract](contracts/payments.yaml), [payment check commands](README.md#step-2---add-the-missing-rules) and [CTP2 order checks](../CTP2/gx_orders.py). Payment delivery times need a separate delivery log; the current CSV tests do not check them.

## 8. Exceptions and review

The Data Council may approve a written exception for at most 30 days, with an Owner, reason, affected users, temporary protection and expiry date. Wrong payment units or duplicate primary keys cannot be waived. The policy owner reviews this policy every 12 months and after a major incident.
