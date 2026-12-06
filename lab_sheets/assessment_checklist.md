# Assessment checklist

Use items 1–6 from Session 1. Use all items from Session 3. Apply them to Codex output, to the flawed outputs in the lab sheets, and to your own project work.

For each item, mark: met / not met / not relevant. Write one line of evidence.

## Data quality (from Session 1)

1. **Row meaning.** The output states what one row means in each table.
2. **Counts.** Rows and distinct IDs are reported. Duplicates are found and explained.
3. **Missing values.** Missing values are counted for each column used. The treatment is stated.
4. **Ranges and units.** Each numeric column is checked against a plausible range, and impossible values are counted. Units are checked against the data dictionary: per cent or decimal, £ or £ thousands or £ million.
5. **Joins.** The expected number of rows is stated before the join. The actual number is compared with it. Unmatched records are counted.
6. **Time.** Each value is known at the point of prediction (see `data_dictionary.csv`). In a time series, every period appears once.

## Modelling and claims (from Session 3)

7. **Outcome.** The outcome is defined in one sentence, with its time window.
8. **Baseline.** A simple comparison method is reported on the same rows.
9. **Splits.** Model and threshold choices use validation data only. The holdout is used once, after the choices are frozen.
10. **Leakage.** No input is recorded after the point of prediction.
11. **Errors.** False positives and false negatives are reported, with the threshold used. Accuracy alone is not enough.
12. **Claims.** Each claim matches the evidence. Associations are not described as causes. Limits are stated.
13. **Reproducibility.** The saved script reruns from the beginning after a restart and gives the same results.
14. **Label.** FBS project outputs say "Proof of concept; not validated for decision use".
