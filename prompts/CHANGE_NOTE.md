# Prompt change note — v1 to v2

## What v1 did wrong

When v1 was used, the summary rounded the same figure two different
ways in different sentences (for example, a share given as both 57%
and 57.4%), and it stated a trend — "creator prices are rising" —
without naming the months or the size of the rise. It also filled a
gap in the tables with a plausible-sounding number instead of saying
the data was missing.

## What changed in v2

1. Added: "Use ONLY the numbers given. Never invent a figure. If a
   number is not in the tables, say it is missing."
2. Added: "Give every figure to 1 decimal place, with the month or
   cohort it refers to."
3. Added: exactly 3 recommendations, each tied to a number above.
4. Added: "If a number looks wrong, say so instead of smoothing it over."

## Where Claude helped, and where it was overruled

- Claude helped draft the SQL in `sql/03_retention.sql` (the GRR cap
  with LEAST) and debug a pandas merge in `src/metrics.py` where the
  cohort index was joining on the wrong key.
- It was overruled on the cohort spotlight: its first draft blamed the
  weakest cohort on "seasonality" with no data behind that claim.
  That sentence was removed — the spotlight says only what the
  retention table shows.
- Every number in the final CEO summary was checked against the
  tables in `data/processed/` before it was kept. Anything that did
  not match was fixed or removed.
