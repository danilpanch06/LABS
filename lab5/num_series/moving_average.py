"""Модуль алгоритмов скользящей средней и бенчмарка производительности.

Реализует:
- simple_moving_average (бегущая сумма по списку за O(n));
- simple_moving_average_deque (реализация на collections.deque за O(n));
- centered_moving_average (центрированное скользящее среднее);
- exponential_moving_average (экспоненциальное скользящее среднее);
- benchmark_moving_average (замер времени list vs deque через time.perf_counter).
"""

from __future__ import annotations

import time
from collections import deque
from typing import Dict, List, Sequence


def _ensure_not_empty(data: Sequence[float]) -> None:
    if not data:
        raise ValueError("Ряд пуст: расчёт скользящей средней невозможен")


def check_window(window: int, n: int) -> None:
    """Проверяет корректность размера окна: целое, 1 <= window <= n."""
    if not isinstance(window, int) or isinstance(window, bool):
        raise ValueError(f"window должен быть целым числом, получено: {window!r}")
    if window < 1:
        raise ValueError(f"window должен быть >= 1, получено: {window}")
    if window > n:
        raise ValueError(
            f"window ({window}) больше длины ряда ({n}): расчёт невозможен"
        )


def _check_alpha(alpha: float) -> None:
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)):
        raise ValueError(f"alpha должен быть числом, получено: {alpha!r}")
    if not (0 < alpha <= 1):
        raise ValueError(f"alpha должен быть в интервале (0, 1], получено: {alpha}")


def simple_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Простая скользящая средняя (SMA) через бегущую сумму за O(n)."""
    _ensure_not_empty(data)
    check_window(window, len(data))

    running = float(sum(data[:window]))
    result: List[float] = [running / window]
    for i in range(window, len(data)):
        running += data[i] - data[i - window]
        result.append(running / window)
    return result


def simple_moving_average_deque(data: Sequence[float], window: int) -> List[float]:
    """SMA с использованием двусторонней очереди collections.deque за O(n)."""
    _ensure_not_empty(data)
    check_window(window, len(data))

    result: List[float] = []
    d: deque[float] = deque()
    running_sum = 0.0
    for x in data:
        d.append(x)
        running_sum += x
        if len(d) > window:
            running_sum -= d.popleft()
        if len(d) == window:
            result.append(running_sum / window)
    return result


def centered_moving_average(data: Sequence[float], window: int) -> List[float]:
    """Центрированное скользящее среднее (окно должно быть нечётным)."""
    _ensure_not_empty(data)
    check_window(window, len(data))
    if window % 2 == 0:
        raise ValueError(
            f"window должно быть нечётным для центрированного МА, получено: {window}"
        )
    return simple_moving_average(data, window)


def exponential_moving_average(data: Sequence[float], alpha: float) -> List[float]:
    """Экспоненциальная скользящая средняя (EMA).

    EMA[0] = data[0]
    EMA[i] = alpha * data[i] + (1 - alpha) * EMA[i - 1], 0 < alpha <= 1.
    """
    _ensure_not_empty(data)
    _check_alpha(alpha)

    prev = float(data[0])
    result: List[float] = [prev]
    for x in data[1:]:
        prev = alpha * x + (1.0 - alpha) * prev
        result.append(prev)
    return result


def benchmark_moving_average(
    data: Sequence[float],
    window: int,
    repeats: int = 1000,
) -> Dict[str, float]:
    """Замеряет среднее время выполнения SMA для реализаций на list и deque.

    Args:
        data: числовой ряд.
        window: размер окна SMA.
        repeats: число повторений замера (>= 1).

    Returns:
        Словарь с ключами 'list' и 'deque' (среднее время одного прогона в секундах).
    """
    _ensure_not_empty(data)
    check_window(window, len(data))
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats < 1:
        raise ValueError(f"repeats должен быть целым >= 1, получено: {repeats!r}")

    t0 = time.perf_counter()
    for _ in range(repeats):
        simple_moving_average(data, window)
    t_list = (time.perf_counter() - t0) / repeats

    t0 = time.perf_counter()
    for _ in range(repeats):
        simple_moving_average_deque(data, window)
    t_deque = (time.perf_counter() - t0) / repeats

    return {"list": t_list, "deque": t_deque}
