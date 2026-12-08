"""Rebuild the Session 01 data-quality report from the lab CSVs."""

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "outputs" / "session_01" / "data_quality_report.csv"
TABLES = {"customers": "customer_id", "savings_accounts": "account_id"}


def main():
    dictionary = pd.read_csv(ROOT / "data_dictionary.csv", dtype=str)
    tables = {
        name: pd.read_csv(
            ROOT / "data" / f"{name}.csv", dtype="string", keep_default_na=False
        )
        for name in TABLES
    }
    results = []

    def count(table, check, field, rows_checked, count_value, rule):
        results.append(
            {
                "table": table,
                "check": check,
                "field": field,
                "rows_checked": rows_checked,
                "count": int(count_value),
                "rule": rule,
            }
        )

    for name, frame in tables.items():
        row_count = len(frame)
        spec = dictionary[dictionary["table"].eq(name)].set_index("column")
        count(name, "input_rows", "", row_count, row_count, "Rows in the source CSV")
        missing_columns = spec.index.difference(frame.columns)
        extra_columns = frame.columns.difference(spec.index)
        count(name, "missing_columns", ", ".join(missing_columns), None,
              len(missing_columns), "Columns in the dictionary absent from the CSV")
        count(name, "unexpected_columns", ", ".join(extra_columns), None,
              len(extra_columns), "CSV columns absent from the dictionary")
        count(name, "duplicate_rows", "", row_count, frame.duplicated().sum(),
              "Exact duplicate copies after the first occurrence")

        key = TABLES[name]
        if key in frame:
            ids = frame[key][frame[key].str.strip().ne("")]
            count(name, "duplicate_id_rows", key, len(ids), ids.duplicated().sum(),
                  "Extra rows for a repeated nonblank identifier, expected unique")

        for column in frame:
            values = frame[column]
            blanks = values.str.strip().eq("")
            count(name, "missing_values", column, row_count, blanks.sum(),
                  "Blank or whitespace-only values")
            if column not in spec.index:
                continue

            present = values[~blanks]
            unit = spec.at[column, "unit_or_values"]
            if " / " in unit:
                count(name, "invalid_category", column, len(present),
                      (~present.isin(unit.split(" / "))).sum(), f"Allowed values are {unit}")
            elif unit == "date":
                dates = pd.to_datetime(present, format="%Y-%m-%d", errors="coerce")
                invalid = ~present.str.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}") | dates.isna()
                count(name, "invalid_date", column, len(present), invalid.sum(),
                      "Valid calendar date in YYYY-MM-DD form")
                known = spec.at[column, "when_the_value_is_known"]
                cutoff = pd.to_datetime(known.removeprefix("At "), format="%d %b %Y")
                valid_dates = dates[~invalid]
                count(name, "date_after_snapshot", column, len(valid_dates),
                      valid_dates.gt(cutoff).sum(), f"Date must be on or before {cutoff.date()}")
            elif unit in {"years", "£", "% per year"}:
                numeric = pd.to_numeric(present, errors="coerce")
                count(name, "invalid_number", column, len(present),
                      (~numeric.abs().lt(float("inf")).fillna(False)).sum(),
                      f"Finite numeric value in {unit}")

    accounts = tables["savings_accounts"]
    name = "savings_accounts"
    if {"closed_in_2025", "balance_2025_12_31_gbp"}.issubset(accounts):
        closed = accounts["closed_in_2025"].eq("True")
        balances = pd.to_numeric(accounts.loc[closed, "balance_2025_12_31_gbp"], errors="coerce")
        zero = balances.eq(0).fillna(False)
        count(name, "closed_without_zero_balance", "balance_2025_12_31_gbp",
              len(balances), (~zero).sum(), "Account closed in 2025 must have a zero 2025 balance")

    if {"product_type", "best_market_rate_pct"}.issubset(accounts):
        rates = pd.to_numeric(accounts["best_market_rate_pct"], errors="coerce")
        comparable = accounts["product_type"].str.strip().ne("") & rates.abs().lt(float("inf")).fillna(False)
        rate_counts = rates[comparable].groupby(accounts.loc[comparable, "product_type"]).nunique()
        count(name, "product_types_with_multiple_market_rates", "best_market_rate_pct",
              int(comparable.sum()), rate_counts.gt(1).sum(),
              "Count of product types with more than one numeric best market rate")

    customers = tables["customers"]
    if "customer_id" in accounts and "customer_id" in customers:
        ids = accounts["customer_id"]
        missing = ids.str.strip().eq("")
        customer_ids = customers["customer_id"]
        customer_ids = customer_ids[customer_ids.str.strip().ne("")]
        match_counts = ids.map(customer_ids.value_counts()).fillna(0)
        matched = ~missing & match_counts.gt(0)
        unmatched = ~missing & match_counts.eq(0)
        assert int(matched.sum() + unmatched.sum() + missing.sum()) == len(accounts)
        count(name, "matched_customer_id", "customer_id", len(accounts), matched.sum(),
              "Account has a nonblank customer ID present in customers.csv")
        count(name, "unmatched_customer_id", "customer_id", len(accounts), unmatched.sum(),
              "Account has a nonblank customer ID absent from customers.csv")
        count(name, "missing_customer_id", "customer_id", len(accounts), missing.sum(),
              "Account has a blank or whitespace-only customer ID")
        count(name, "multiple_customer_matches", "customer_id", len(accounts),
              match_counts.gt(1).sum(), "Account matches more than one customer row")
        count(name, "left_join_output_rows", "customer_id", len(accounts),
              match_counts.clip(lower=1).sum(), "Projected rows after a left join on nonblank IDs")

    report = pd.DataFrame(results)
    report["rows_checked"] = report["rows_checked"].astype("Int64")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(REPORT, index=False)


if __name__ == "__main__":
    main()
