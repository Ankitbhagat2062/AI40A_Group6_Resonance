"""
Canine health calculation engine.

College constraints: inheritance + encapsulation. Metabolic math (RER/MER),
epigenetic dog-to-human age, and sigmoidal growth curves (SciPy curve_fit)
live in dedicated classes — not in route handlers.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from math import log
from typing import Sequence

import numpy as np
from scipy.optimize import curve_fit


class CalculationError(ValueError):
    pass


class HealthMetricEngine(ABC):
    """
    Shared, encapsulated state for any canine metric that depends on mass.
    Subclasses never mutate `_weight_kg` from the outside.
    """

    def __init__(self, weight_kg: float):
        if weight_kg <= 0:
            raise CalculationError("Body mass must be a positive kilogram value.")
        self._weight_kg = float(weight_kg)

    @property
    def weight_kg(self) -> float:
        return self._weight_kg

    def resting_energy_requirement(self) -> float:
        """NRC linear RER: 70 * W^0.75 kcal/day."""
        return 70.0 * (self._weight_kg**0.75)

    @abstractmethod
    def summarize(self) -> dict:
        raise NotImplementedError


class CaloricMapper(HealthMetricEngine):
    """
    Maintenance energy (MER) from RER × life-stage / activity factor.
    Factors follow AAHA/WSAVA clinical nutrition ranges.
    """

    _ACTIVITY_FACTORS = {
        "weight_loss": 1.0,
        "sedentary": 1.2,
        "typical": 1.6,
        "intact": 1.8,
        "active": 2.0,
        "working": 3.0,
        "puppy": 2.5,
    }

    def __init__(
        self,
        weight_kg: float,
        activity_level: str = "typical",
        reproductive_status: str = "neutered",
        age_years: float | None = None,
        target_weight_kg: float | None = None,
    ):
        super().__init__(weight_kg)
        self._activity_level = activity_level.lower()
        self._reproductive_status = reproductive_status.lower()
        self._age_years = age_years
        self._target_weight_kg = target_weight_kg

    def _factor(self) -> float:
        if self._age_years is not None and self._age_years < 1.0:
            return self._ACTIVITY_FACTORS["puppy"]
        if self._activity_level == "typical" and self._reproductive_status == "intact":
            return self._ACTIVITY_FACTORS["intact"]
        return self._ACTIVITY_FACTORS.get(
            self._activity_level, self._ACTIVITY_FACTORS["typical"]
        )

    def maintenance_energy_requirement(self) -> float:
        return self.resting_energy_requirement() * self._factor()

    def target_rer(self) -> float | None:
        if self._target_weight_kg is None or self._target_weight_kg <= 0:
            return None
        return 70.0 * (self._target_weight_kg**0.75)

    def summarize(self) -> dict:
        rer = self.resting_energy_requirement()
        mer = self.maintenance_energy_requirement()
        return {
            "weight_kg": round(self._weight_kg, 2),
            "rer_kcal": round(rer, 1),
            "mer_kcal": round(mer, 1),
            "factor": self._factor(),
            "activity_level": self._activity_level,
            "target_rer_kcal": (
                round(self.target_rer(), 1) if self.target_rer() else None
            ),
        }


class EpigeneticAgeModel(HealthMetricEngine):
    """
    Wang, Tedford, et al. (Cell Systems, 2020) epigenetic translation:
    human_years = 16 * ln(dog_years) + 31
    Valid for dogs older than ~0.1 year; puppies are linearly bridged.
    """

    def __init__(self, weight_kg: float, age_years: float):
        super().__init__(weight_kg)
        if age_years < 0:
            raise CalculationError("Chronological age cannot be negative.")
        self._age_years = float(age_years)

    def human_equivalent_years(self) -> float:
        if self._age_years < 0.13:
            return max(self._age_years * 31.0 / 0.13, 0.0)
        return 16.0 * log(self._age_years) + 31.0

    def summarize(self) -> dict:
        human = self.human_equivalent_years()
        return {
            "dog_years": round(self._age_years, 2),
            "human_equivalent_years": round(human, 1),
            "life_stage": self._life_stage(),
        }

    def _life_stage(self) -> str:
        age = self._age_years
        if age < 0.5:
            return "neonate / young puppy"
        if age < 1.0:
            return "juvenile"
        if age < 7.0:
            return "adult"
        if age < 11.0:
            return "senior"
        return "geriatric"


class GrowthCurveModel(HealthMetricEngine):
    """Abstract non-linear growth curve. Subclasses supply the sigmoid shape."""

    def __init__(self, weight_kg: float):
        super().__init__(max(weight_kg, 0.01))
        self._params: np.ndarray | None = None
        self._pcov: np.ndarray | None = None
        self._t: np.ndarray | None = None
        self._y: np.ndarray | None = None

    @property
    def params(self) -> np.ndarray | None:
        return None if self._params is None else self._params.copy()

    @abstractmethod
    def _curve(self, t: np.ndarray, *params: float) -> np.ndarray:
        raise NotImplementedError

    @abstractmethod
    def _initial_guess(self, t: np.ndarray, y: np.ndarray) -> Sequence[float]:
        raise NotImplementedError

    @abstractmethod
    def model_name(self) -> str:
        raise NotImplementedError

    def fit(self, ages_years: Sequence[float], weights_kg: Sequence[float]) -> None:
        t = np.asarray(ages_years, dtype=float)
        y = np.asarray(weights_kg, dtype=float)
        if t.size < 4:
            raise CalculationError("Need at least four weight points to fit a curve.")
        if np.any(t < 0) or np.any(y <= 0):
            raise CalculationError("Ages must be ≥ 0 and weights must be positive.")
        guess = self._initial_guess(t, y)
        fitted, pcov = curve_fit(self._curve, t, y, p0=guess, maxfev=20000)
        self._params = fitted
        self._pcov = pcov
        self._t = t
        self._y = y

    def predict(self, ages_years: Sequence[float]) -> np.ndarray:
        if self._params is None:
            raise CalculationError("Fit the curve before predicting.")
        t = np.asarray(ages_years, dtype=float)
        return self._curve(t, *self._params)

    def adult_asymptote_kg(self) -> float | None:
        if self._params is None:
            return None
        return float(self._params[0])

    def r_squared(self) -> float | None:
        if self._params is None or self._t is None or self._y is None:
            return None
        predicted = self._curve(self._t, *self._params)
        ss_res = float(np.sum((self._y - predicted) ** 2))
        ss_tot = float(np.sum((self._y - np.mean(self._y)) ** 2))
        if ss_tot == 0:
            return None
        return 1.0 - ss_res / ss_tot

    def summarize(self) -> dict:
        return {
            "model": self.model_name(),
            "fitted": self._params is not None,
            "adult_asymptote_kg": (
                round(self.adult_asymptote_kg(), 2)
                if self.adult_asymptote_kg()
                else None
            ),
            "r_squared": (
                round(self.r_squared(), 3) if self.r_squared() is not None else None
            ),
            "param_count": 0 if self._params is None else int(self._params.size),
        }


class LogisticGrowthModel(GrowthCurveModel):
    """Classic sigmoid: W(t) = A / (1 + exp(-k (t - t0)))."""

    def model_name(self) -> str:
        return "logistic"

    def _curve(self, t: np.ndarray, a: float, k: float, t0: float) -> np.ndarray:
        return a / (1.0 + np.exp(-k * (t - t0)))

    def _initial_guess(self, t: np.ndarray, y: np.ndarray) -> Sequence[float]:
        return (float(np.max(y) * 1.05), 1.2, float(np.median(t)))


class GompertzGrowthModel(GrowthCurveModel):
    """Asymmetric sigmoid used in mammalian growth: W(t) = A * exp(-b * exp(-c t))."""

    def model_name(self) -> str:
        return "gompertz"

    def _curve(self, t: np.ndarray, a: float, b: float, c: float) -> np.ndarray:
        return a * np.exp(-b * np.exp(-c * t))

    def _initial_guess(self, t: np.ndarray, y: np.ndarray) -> Sequence[float]:
        return (float(np.max(y) * 1.08), 2.0, 1.5)


@dataclass
class AnalyticsBundle:
    calories: dict
    age: dict | None
    growth: dict
    series: dict
    chart_svg: str


class CanineAnalyticsFacade:
    """
    Orchestrates the specialized engines for a single pet snapshot.
    Routes stay free of math.
    """

    def __init__(
        self,
        weight_kg: float,
        activity_level: str,
        reproductive_status: str,
        age_years: float | None,
        target_weight_kg: float | None,
        ages_years: Sequence[float],
        weights_kg: Sequence[float],
        chart_svg_builder,
    ):
        self._calories = CaloricMapper(
            weight_kg,
            activity_level=activity_level,
            reproductive_status=reproductive_status,
            age_years=age_years,
            target_weight_kg=target_weight_kg,
        )
        self._age = (
            EpigeneticAgeModel(weight_kg, age_years)
            if age_years is not None
            else None
        )
        self._ages = list(ages_years)
        self._weights = list(weights_kg)
        self._chart_svg_builder = chart_svg_builder

    def _best_growth(self) -> GrowthCurveModel | None:
        if len(self._ages) < 4:
            return None
        candidates: list[GrowthCurveModel] = [
            LogisticGrowthModel(self._calories.weight_kg),
            GompertzGrowthModel(self._calories.weight_kg),
        ]
        fitted: list[GrowthCurveModel] = []
        for model in candidates:
            try:
                model.fit(self._ages, self._weights)
                fitted.append(model)
            except Exception:
                continue
        if not fitted:
            return None
        return max(fitted, key=lambda m: m.r_squared() or -1.0)

    def build(self) -> AnalyticsBundle:
        growth_model = self._best_growth()
        growth = (
            growth_model.summarize()
            if growth_model
            else {
                "model": None,
                "fitted": False,
                "adult_asymptote_kg": None,
                "r_squared": None,
                "param_count": 0,
                "message": "Log four or more weigh-ins to fit a sigmoidal growth curve.",
            }
        )

        predicted: list[float] = []
        grid_x: list[float] = []
        if growth_model is not None:
            lo = min(self._ages)
            hi = max(self._ages) * 1.15
            grid_x = list(np.linspace(lo, hi, 40))
            predicted = [float(v) for v in growth_model.predict(grid_x)]

        chart_svg = self._chart_svg_builder(
            self._ages,
            self._weights,
            grid_x,
            predicted,
        )
        return AnalyticsBundle(
            calories=self._calories.summarize(),
            age=self._age.summarize() if self._age else None,
            growth=growth,
            series={"ages": self._ages, "weights": self._weights},
            chart_svg=chart_svg,
        )
