"""Cost and margin model for pricing a new AI evaluation project from scratch.
Builds cost from expert hours, review hours, QA, project management and tooling,
then stress-tests margin against expert-rate and hours overruns and solves for
the quote needed to hold a target gross margin.
"""
import json
import pandas as pd

# Base project: 600 evaluation tasks, pilot-to-scale customer project
ASSUMPTIONS = dict(
    tasks=600,
    expert_hours_per_task=0.9,
    expert_rate_inr=950,
    review_ratio=0.35,          # reviewer hours per expert hour
    reviewer_rate_inr=1400,
    qa_hours=60, qa_rate_inr=800,
    pm_hours=45, pm_rate_inr=1600,
    tooling_inr=85000,
    contingency_pct=0.05,
)

def project_cost(a):
    expert_h = a["tasks"] * a["expert_hours_per_task"]
    review_h = expert_h * a["review_ratio"]
    lines = {
        "expert_cost": expert_h * a["expert_rate_inr"],
        "review_cost": review_h * a["reviewer_rate_inr"],
        "qa_cost": a["qa_hours"] * a["qa_rate_inr"],
        "pm_cost": a["pm_hours"] * a["pm_rate_inr"],
        "tooling": a["tooling_inr"],
    }
    subtotal = sum(lines.values())
    lines["contingency"] = subtotal * a["contingency_pct"]
    lines["total_cost"] = subtotal + lines["contingency"]
    lines["expert_hours"] = expert_h
    lines["review_hours"] = review_h
    return lines

base = project_cost(ASSUMPTIONS)
TARGET_MARGIN = 0.35
quote_for_target = base["total_cost"] / (1 - TARGET_MARGIN)
price_per_task = quote_for_target / ASSUMPTIONS["tasks"]

# Sensitivity: what happens to margin at that quote if rates/hours move
scenarios = []
for label, rate_mult, hours_mult in [
    ("base", 1.00, 1.00), ("expert rate +10%", 1.10, 1.00),
    ("hours per task +15%", 1.00, 1.15), ("rate +10% and hours +15%", 1.10, 1.15),
    ("review ratio 0.35 to 0.50", 1.00, 1.00), ("rate -5% via panel mix", 0.95, 1.00),
]:
    a = dict(ASSUMPTIONS)
    a["expert_rate_inr"] *= rate_mult
    a["expert_hours_per_task"] *= hours_mult
    if "review ratio" in label:
        a["review_ratio"] = 0.50
    c = project_cost(a)["total_cost"]
    scenarios.append(dict(scenario=label, total_cost_inr=round(c),
                          margin_at_quote_pct=round(100 * (quote_for_target - c) / quote_for_target, 1),
                          quote_needed_for_35pct_inr=round(c / (1 - TARGET_MARGIN))))
sens = pd.DataFrame(scenarios)
sens.to_csv("margin_sensitivity.csv", index=False)

# Break-even: expert rate at which margin hits 20% floor at the base quote
lo, hi = 500, 3000
for _ in range(60):
    mid = (lo + hi) / 2
    a = dict(ASSUMPTIONS); a["expert_rate_inr"] = mid
    margin = (quote_for_target - project_cost(a)["total_cost"]) / quote_for_target
    if margin > 0.20: lo = mid
    else: hi = mid

summary = {
    "tasks": ASSUMPTIONS["tasks"],
    "expert_hours": base["expert_hours"], "review_hours": round(base["review_hours"], 1),
    "total_cost_inr": round(base["total_cost"]),
    "expert_cost_share_pct": round(100 * base["expert_cost"] / base["total_cost"], 1),
    "quote_for_35pct_margin_inr": round(quote_for_target),
    "price_per_task_inr": round(price_per_task),
    "cost_per_task_inr": round(base["total_cost"] / ASSUMPTIONS["tasks"]),
    "margin_if_rate_up_10pct": float(sens.loc[sens.scenario == "expert rate +10%", "margin_at_quote_pct"].iloc[0]),
    "margin_if_hours_up_15pct": float(sens.loc[sens.scenario == "hours per task +15%", "margin_at_quote_pct"].iloc[0]),
    "margin_if_both": float(sens.loc[sens.scenario == "rate +10% and hours +15%", "margin_at_quote_pct"].iloc[0]),
    "margin_if_review_ratio_050": float(sens.loc[sens.scenario == "review ratio 0.35 to 0.50", "margin_at_quote_pct"].iloc[0]),
    "breakeven_expert_rate_for_20pct_floor_inr": round((lo + hi) / 2),
    "quote_buffer_recommended_pct": 8,
    "buffered_quote_inr": round(quote_for_target * 1.08),
}
json.dump(summary, open("summary.json", "w"), indent=2)
print(json.dumps(summary, indent=2))
print(sens)
