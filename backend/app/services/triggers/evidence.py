"""Plain-language evidence. Describes what happened in the logs; never claims cause."""

from app.services.triggers.types import Finding

_WHEN = {1: "the day after", 2: "2 days after", 3: "3 days after", 0: "within 3 days after"}
MAX_ALSO = 8


def _action(finding: Finding) -> str:
    factor = finding.factor
    if factor.type in ("product", "ingredient"):
        return f"using {factor.label}"
    if factor.type == "class":
        return f"using products with {factor.label}"
    if factor.key.startswith("cycle:"):
        return f"a day of {factor.label}"
    return factor.label


def sentence(finding: Finding, flare_days: int = 0) -> str:
    """`flare_days` is the person's total; some may be missing this factor's data."""
    after = round(100 * finding.exposed_flares / finding.exposed_days)
    otherwise = round(100 * finding.unexposed_flares / finding.unexposed_days)
    when = f"{_WHEN[finding.lag_days]} {_action(finding)}"
    if finding.kind == "helper":
        return f"Flares were rarer {when}: {after}% of those days, compared with {otherwise}% otherwise."
    checked = " that can be checked" if finding.total_flares < flare_days else ""
    return (f"{finding.exposed_flares} of your {finding.total_flares} flare days{checked} came {when} "
            f"(flare rate {after}% then, {otherwise}% otherwise).")


def to_dict(finding: Finding, flare_days: int = 0) -> dict:
    """Everything the UI needs, stored with the finding."""
    also = [f.label for f in finding.aliases][:MAX_ALSO]
    return {
        "label": finding.factor.label,
        "sentence": sentence(finding, flare_days),
        "also": also,
        "also_more": max(0, len(finding.aliases) - len(also)),
        "similar": finding.similar[:MAX_ALSO],
        "exposed_days": finding.exposed_days,
        "exposed_flares": finding.exposed_flares,
        "unexposed_days": finding.unexposed_days,
        "unexposed_flares": finding.unexposed_flares,
        "risk_ratio_low": round(finding.risk_ratio_low, 2),
        "risk_ratio_high": round(finding.risk_ratio_high, 2),
        "probability": round(finding.probability, 3),
        "adjusted_odds_ratio": None if finding.adjusted_odds_ratio is None
        else round(finding.adjusted_odds_ratio, 2),
        "timeline": finding.timeline,
    }
