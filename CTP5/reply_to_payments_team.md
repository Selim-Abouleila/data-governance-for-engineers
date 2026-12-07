Please do not replace amount yet: existing reports still need amounts in euros.
Proposed for 14 December 2026: publish v1.1.0 with optional integer amount_cents alongside amount; EUR 12.50 becomes 1250 cents.
Use exact decimal arithmetic: amount_cents must be an integer equal to amount * 100; update the descriptions and SQL to cents (0 < amount_cents <= 200000; average 5000-50000).
Ask Payments, the data team and Finance to agree a migration deadline of 15 January 2027, test their updated reports, and mark amount as deprecated while keeping it available.
Proposed for 1 February 2027: remove amount only in v2.0.0 after every consumer has migrated and approved; otherwise keep both fields and move the date.
