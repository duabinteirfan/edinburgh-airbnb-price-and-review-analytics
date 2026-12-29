# Part code: 12
"""Fourteen data quality rules (step 6.1).

Twelve are SQL conditions that are true for a row that BREAKS the rule. The other
two count repeated keys, one for each table.
"""
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

SNAPSHOT = "2026-09-19"

LISTING_RULES = {
    "missing_price": "price IS NULL",
    "missing_bedrooms": "bedrooms IS NULL",
    "invalid_price": "price <= 0",
    "extreme_price": "price > 1000",
    "invalid_rating": "review_scores_rating NOT BETWEEN 1 AND 5",
    "invalid_room_type": "room_type IS NULL OR room_type NOT IN ('Entire home/apt', 'Private room', 'Hotel room', 'Shared room')",
    "outside_edinburgh": "latitude NOT BETWEEN 55.8 AND 56.05 OR longitude NOT BETWEEN -3.5 AND -3.0",
    "rating_without_reviews": "review_scores_rating IS NOT NULL AND number_of_reviews = 0",
    "sim_cost_not_40_to_60_pct": "sim_cost_per_night / price NOT BETWEEN 0.399 AND 0.601",
}
REVIEW_RULES = {
    "missing_comment": "comments IS NULL OR trim(comments) = ''",
    "date_out_of_range": f"date IS NULL OR date < '2008-01-01' OR date > '{SNAPSHOT}'",
    "invalid_sim_nights": "sim_nights_stayed NOT BETWEEN 1 AND 7",
}


def count_violations(df: DataFrame, rules: dict, key: str) -> dict:
    """Number of rows that break each rule, plus rows that repeat an earlier key."""
    broken = [F.count(F.when(F.expr(rule), 1)).alias(name) for name, rule in rules.items()]
    counts = df.agg(*broken).first().asDict()
    counts[f"duplicate_{key}"] = df.count() - df.select(key).distinct().count()
    return counts
