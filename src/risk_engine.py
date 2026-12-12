"""Transparent heuristic risk assessment; not a validated safety prediction model."""

def assess_risk(count, previous_count=None, capacity=100):
    count = max(0, int(count))
    capacity = max(1, int(capacity))
    occupancy = count / capacity
    growth = 0.0
    if previous_count is not None:
        previous_count = max(0, int(previous_count))
        growth = (count - previous_count) / max(previous_count, 1)

    if occupancy >= 1.00:
        density, base_score = "Critical", 85
    elif occupancy >= 0.75:
        density, base_score = "High", 65
    elif occupancy >= 0.40:
        density, base_score = "Medium", 35
    else:
        density, base_score = "Low", 10

    growth_bonus = min(15, max(0, growth) * 30)
    score = min(100, round(base_score + growth_bonus))
    if score >= 85:
        level = "Critical"
        recommendation = "Critical threshold reached. Alert the responsible safety team and follow the venue emergency plan."
    elif score >= 65:
        level = "High"
        recommendation = "High crowd risk indicator. Consider controlled entry and immediate on-site assessment."
    elif score >= 35:
        level = "Medium"
        recommendation = "Monitor crowd movement and compare against the venue's approved occupancy limit."
    else:
        level = "Low"
        recommendation = "No elevated crowd indicator from the current frame. Continue routine monitoring."

    return {
        "density": density,
        "risk_level": level,
        "risk_score": int(score),
        "occupancy_ratio": round(occupancy, 3),
        "growth_rate": round(growth, 3),
        "recommendation": recommendation,
    }
