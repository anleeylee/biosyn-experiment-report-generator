"""
Statistical layer — descriptive statistics and basic tests.

All methods are explicitly labeled. The software never auto-selects a method
and claims "scientific validity" without user confirmation.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np


@dataclass
class StatsResult:
    """Descriptive statistics for a numeric column/group."""
    label: str = ""
    n: int = 0
    mean: float = 0.0
    median: float = 0.0
    std: float = 0.0
    sem: float = 0.0
    cv: float = 0.0           # %
    ci_95: Tuple[float, float] = (0.0, 0.0)
    min_val: float = 0.0
    max_val: float = 0.0
    method: str = "descriptive"


@dataclass
class TestResult:
    """Result of a statistical test."""
    test_name: str
    statistic: float = 0.0
    p_value: float = 1.0
    n_group1: int = 0
    n_group2: int = 0
    interpretation: str = ""
    caveat: str = ""


def descriptive_stats(values: List[float], label: str = "") -> StatsResult:
    """Compute descriptive statistics for a list of numeric values."""
    n = len(values)
    if n == 0:
        return StatsResult(label=label, n=0)

    arr = list(values)
    mean = statistics.mean(arr)
    median = statistics.median(arr)
    std = statistics.stdev(arr) if n > 1 else 0.0
    sem = std / math.sqrt(n) if n > 0 else 0.0
    cv = (std / mean * 100) if mean != 0 else 0.0

    # 95% CI (approximate using t-distribution for small n, z for large n)
    if n > 1:
        # Simple approximation: 1.96 * SEM for large n, ~2.0 for small n
        t_crit = 1.96 if n > 30 else 2.045
        ci_low = mean - t_crit * sem
        ci_high = mean + t_crit * sem
    else:
        ci_low = ci_high = mean

    return StatsResult(
        label=label, n=n, mean=round(mean, 6), median=round(median, 6),
        std=round(std, 6), sem=round(sem, 6), cv=round(cv, 4),
        ci_95=(round(ci_low, 6), round(ci_high, 6)),
        min_val=min(arr), max_val=max(arr),
    )


def t_test_independent(
    group1: List[float], group2: List[float],
    equal_var: bool = True,
) -> TestResult:
    """
    Independent two-sample t-test.
    Returns TestResult with statistic and p-value.
    """
    n1, n2 = len(group1), len(group2)
    if n1 < 2 or n2 < 2:
        return TestResult(
            test_name="t-test",
            caveat="Too few samples (n<2 in one group)",
        )

    m1, m2 = statistics.mean(group1), statistics.mean(group2)
    v1 = statistics.variance(group1)
    v2 = statistics.variance(group2)

    if equal_var:
        # Pooled variance
        df = n1 + n2 - 2
        pooled_var = ((n1 - 1) * v1 + (n2 - 1) * v2) / df
        se = math.sqrt(pooled_var * (1.0 / n1 + 1.0 / n2))
    else:
        # Welch's t-test
        se = math.sqrt(v1 / n1 + v2 / n2)
        df = (v1/n1 + v2/n2)**2 / ((v1/n1)**2/(n1-1) + (v2/n2)**2/(n2-1))

    t_stat = (m1 - m2) / se if se > 0 else 0.0

    # Approximate p-value using normal approximation (for reporting)
    # Note: full scipy.stats would give exact p; here we approximate
    p_approx = 2 * (1 - _normal_cdf(abs(t_stat)))

    return TestResult(
        test_name="t-test (independent)" if equal_var else "Welch's t-test",
        statistic=round(t_stat, 4),
        p_value=round(p_approx, 6),
        n_group1=n1, n_group2=n2,
        interpretation=f"t = {t_stat:.4f}, p ≈ {p_approx:.4f}",
        caveat="Approximate p-value. Use scipy.stats for exact values.",
    )


def _normal_cdf(x: float) -> float:
    """Approximate standard normal CDF."""
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def one_way_anova(groups: List[List[float]]) -> TestResult:
    """One-way ANOVA across multiple groups."""
    valid = [g for g in groups if len(g) >= 2]
    if len(valid) < 2:
        return TestResult(test_name="ANOVA", caveat="Need at least 2 groups with n>=2")

    all_vals = [v for g in valid for v in g]
    grand_mean = statistics.mean(all_vals)
    n_total = len(all_vals)
    k = len(valid)

    # Between-group sum of squares
    ssb = sum(len(g) * (statistics.mean(g) - grand_mean)**2 for g in valid)
    # Within-group sum of squares
    ssw = sum(sum((x - statistics.mean(g))**2 for x in g) for g in valid)

    df_between = k - 1
    df_within = n_total - k
    msb = ssb / df_between if df_between > 0 else 0
    msw = ssw / df_within if df_within > 0 else 0
    f_stat = msb / msw if msw > 0 else 0

    return TestResult(
        test_name="one-way ANOVA",
        statistic=round(f_stat, 4),
        interpretation=f"F = {f_stat:.4f}, df = ({df_between}, {df_within})",
        caveat="p-value not computed in MVP. Use scipy.stats.f for exact p.",
    )


def correlation(x: List[float], y: List[float]) -> Dict[str, float]:
    """Pearson correlation coefficient."""
    n = min(len(x), len(y))
    if n < 3:
        return {"r": 0.0, "n": n}
    x, y = x[:n], y[:n]
    mx, my = statistics.mean(x), statistics.mean(y)
    num = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y))
    dx = math.sqrt(sum((xi - mx)**2 for xi in x))
    dy = math.sqrt(sum((yi - my)**2 for yi in y))
    r = num / (dx * dy) if dx * dy > 0 else 0.0
    return {"r": round(r, 6), "n": n}
