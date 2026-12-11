"""Plain data passed through the engine."""

from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class IngredientInfo:
    inci_name: str
    display_name: str
    classes: tuple[str, ...] = ()


@dataclass(frozen=True)
class ProductInfo:
    id: int
    name: str
    ingredients: tuple[IngredientInfo, ...] = ()


@dataclass
class DayRecord:
    """One calendar day. `None` always means "not logged", never "no"."""

    date: date
    skin_score: int | None = None
    breakout_count: int | None = None
    irritation: int | None = None
    stress: int | None = None
    sleep_hours: float | None = None
    alcohol: bool | None = None
    cycle_phase: str | None = None
    food_tags: frozenset[str] | None = None
    environment: frozenset[str] | None = None
    weather: dict | None = None
    products: frozenset[int] | None = None  # None when no routine was logged


@dataclass
class History:
    days: list[DayRecord]
    products: dict[int, ProductInfo] = field(default_factory=dict)


@dataclass(frozen=True)
class FactorRef:
    type: str  # product | ingredient | class | lifestyle
    key: str
    label: str


@dataclass(frozen=True)
class Config:
    """Every threshold in one place. Values were chosen on a tuning seed (docs/BENCHMARK.md)."""

    min_days: int = 14  # logged days before anything is reported
    min_exposed: int = 3
    min_unexposed: int = 3
    min_exposed_flares: int = 3
    prior_strength: float = 4.0  # pseudo-days of prior, centred on the user's own flare rate
    candidate_p: float = 0.15  # loose screen (1 - posterior probability) before anything else
    min_risk_ratio: float = 1.5
    min_adjusted_log_odds: float = 0.25
    any_lag_penalty: float = 4.0  # prefer a specific lag unless "any of 3 days" is clearly better
    # Permutation family-wise p: the chance of something this strong appearing by luck.
    show_family_p: float = 0.50  # shown as low confidence
    medium_family_p: float = 0.15
    high_family_p: float = 0.05
    regularisation_alpha: float = 1.0  # L2 strength of the adjustment model
    adjust: bool = True  # False skips the regression layer (ablation)
    fdr_q: float = 0.35  # Benjamini-Hochberg level a finding must also pass
    gate: str = "both"  # "family", "bh" and "posterior" exist for the benchmark's ablations
    show_p: float = 0.03  # used only by gate="posterior"
    max_triggers: int = 5
    max_helpers: int = 3


@dataclass
class Finding:
    kind: str  # trigger | helper
    factor: FactorRef
    aliases: list[FactorRef]  # factors with an identical history: indistinguishable
    similar: list[str]  # labels of factors that mostly overlap with this one
    lag_days: int  # 1-3, or 0 for "any of the last 3 days"
    exposed_days: int
    exposed_flares: int
    unexposed_days: int
    unexposed_flares: int
    total_flares: int
    probability: float  # posterior probability the exposure raises (or lowers) flare risk
    risk_ratio: float
    risk_ratio_low: float
    risk_ratio_high: float
    adjusted_odds_ratio: float | None
    confidence: str  # low | medium | high
    score: float
    timeline: list[dict] = field(default_factory=list)


@dataclass
class Analysis:
    ready: bool
    logged_days: int
    flare_days: int
    triggers: list[Finding] = field(default_factory=list)
    helpers: list[Finding] = field(default_factory=list)
