"""Модуль базовых статистических показателей (без statistics/numpy/pandas).

Включает базовые показатели (среднее, медиана, размах) и дополнительный
показатель варианта 10 — коэффициент вариации CV = sigma / mean.
"""

from __future__ import annotations

import math
from typing import Dict, Optional, Sequence


def _ensure_not_empty(data: Sequence[float]) -> None:
    """Проверяет, что числовой ряд не пуст."""
    if not data:
        raise ValueError("Ряд пуст: расчёт статистики невозможен")


def mean(data: Sequence[float]) -> float:
    """Среднее арифметическое ряда."""
    _ensure_not_empty(data)
    return float(sum(data) / len(data))


def median(data: Sequence[float]) -> float:
    """Медиана ряда (устойчива к выбросам)."""
    _ensure_not_empty(data)
    s = sorted(data)
    k = len(s) // 2
    if len(s) % 2:
        return float(s[k])
    return float((s[k - 1] + s[k]) / 2.0)


def spread(data: Sequence[float]) -> float:
    """Размах ряда: max - min."""
    _ensure_not_empty(data)
    return float(max(data) - min(data))


def variance(data: Sequence[float], ddof: int = 0) -> float:
    """Дисперсия ряда.

    Args:
        data: непустая последовательность чисел.
        ddof: поправка степеней свободы (0 — генеральная дисперсия,
              1 — выборочная несмещённая дисперсия).
    """
    _ensure_not_empty(data)
    n = len(data)
    if ddof < 0 or n - ddof <= 0:
        raise ValueError(
            f"Недостаточно точек ({n}) для расчёта дисперсии с ddof={ddof}"
        )
    avg = mean(data)
    return float(sum((x - avg) ** 2 for x in data) / (n - ddof))


def stdev(data: Sequence[float], ddof: int = 0) -> float:
    """Среднеквадратическое отклонение (СКО) ряда."""
    return math.sqrt(variance(data, ddof=ddof))


def coefficient_of_variation(
    data: Sequence[float],
    ddof: int = 0,
    zero_mean_as_inf: bool = False,
) -> Optional[float]:
    """Коэффициент вариации (вариант 10): CV = sigma / mean.

    Args:
        data: непустая последовательность чисел.
        ddof: поправка степеней свободы для СКО (по умолчанию 0 — sigma).
        zero_mean_as_inf: если True, при mean == 0 возвращает float('inf'),
                          иначе возвращает None.

    Returns:
        Значение CV (float), None или math.inf при mean == 0.
    """
    _ensure_not_empty(data)
    avg = mean(data)
    if avg == 0.0:
        return math.inf if zero_mean_as_inf else None
    sigma = stdev(data, ddof=ddof)
    return float(sigma / avg)


def summarize(data: Sequence[float]) -> Dict[str, Optional[float]]:
    """Сводный статистический отчёт по ряду."""
    _ensure_not_empty(data)
    return {
        "count": len(data),
        "mean": mean(data),
        "median": median(data),
        "spread": spread(data),
        "stdev": stdev(data, ddof=0),
        "cv": coefficient_of_variation(data, ddof=0),
        "min": float(min(data)),
        "max": float(max(data)),
    }
