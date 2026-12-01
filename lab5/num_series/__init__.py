"""Пакет алгоритмической обработки числовых рядов (ЛР 5 + 5.1, вариант 10).

Публичный API пакета:
- Генерация ряда: random_series, sine_series, trend_series
- Статистика: mean, median, spread, variance, stdev, coefficient_of_variation, summarize
- Скользящие средние: simple_moving_average, simple_moving_average_deque,
  centered_moving_average, exponential_moving_average, benchmark_moving_average
- Ввод-вывод: save_series_json, load_series_json,
  load_series_stream, load_series_txt, load_series_csv, load_series_auto
"""

from .generator import random_series, sine_series, trend_series
from .stats import (
    mean,
    median,
    spread,
    variance,
    stdev,
    coefficient_of_variation,
    summarize,
)
from .moving_average import (
    simple_moving_average,
    simple_moving_average_deque,
    centered_moving_average,
    exponential_moving_average,
    benchmark_moving_average,
)
from .io_json import save_series_json, load_series_json
from .io_file import (
    load_series_stream,
    load_series_txt,
    load_series_csv,
    load_series_auto,
)

__all__ = [
    # генерация
    "random_series",
    "sine_series",
    "trend_series",
    # статистика
    "mean",
    "median",
    "spread",
    "variance",
    "stdev",
    "coefficient_of_variation",
    "summarize",
    # скользящие средние и бенчмарк
    "simple_moving_average",
    "simple_moving_average_deque",
    "centered_moving_average",
    "exponential_moving_average",
    "benchmark_moving_average",
    # ввод-вывод
    "save_series_json",
    "load_series_json",
    "load_series_stream",
    "load_series_txt",
    "load_series_csv",
    "load_series_auto",
]

__version__ = "1.2.0"
