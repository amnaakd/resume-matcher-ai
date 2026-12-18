def evaluate_fairness(records, threshold):
    """Calculate group selection rates and the four-fifths impact ratio."""

    if not isinstance(records, list):
        raise TypeError("Records must be a list.")

    if not isinstance(threshold, (int, float)):
        raise TypeError("Threshold must be a number.")

    if not 0 <= threshold <= 100:
        raise ValueError("Threshold must be between 0 and 100.")

    totals = {}
    passed = {}

    for record in records:
        group = record["group"]
        score = record["score"]

        totals[group] = totals.get(group, 0) + 1

        if score >= threshold:
            passed[group] = passed.get(group, 0) + 1
    selection_rates = {}

    for group, total in totals.items():
        selected = passed.get(group, 0)
        selection_rates[group] = round(selected / total, 3)

    if not selection_rates:
        impact_ratio = 1.0
    else:
        highest_rate = max(selection_rates.values())
        lowest_rate = min(selection_rates.values())

        if highest_rate == 0:
            impact_ratio = 1.0
        else:
            impact_ratio = round(lowest_rate / highest_rate, 3)
    return {
        "total_records": len(records),
        "selection_rates": selection_rates,
        "impact_ratio": impact_ratio,
        "passes_four_fifths": impact_ratio >= 0.8,
    }