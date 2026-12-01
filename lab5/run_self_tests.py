"""Самодостаточный запуск проверок без внешних зависимостей (без pytest)."""

from __future__ import annotations

import io
import math
import os
import random
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from num_series import (
    centered_moving_average,
    coefficient_of_variation,
    exponential_moving_average,
    load_series_stream,
    load_series_txt,
    mean,
    median,
    random_series,
    simple_moving_average,
    sine_series,
    spread,
    summarize,
    trend_series,
)
from num_series.deque_average import simple_moving_average_deque

_CHECKS = []


def check(name: str):
    def wrap(fn):
        _CHECKS.append((name, fn))
        return fn

    return wrap


def _approx(a, b, eps: float = 1e-9) -> bool:
    if isinstance(a, list):
        return len(a) == len(b) and all(_approx(x, y, eps) for x, y in zip(a, b))
    return abs(a - b) <= eps


def _raises(fn, exc_type=ValueError) -> bool:
    try:
        fn()
    except exc_type:
        return True
    except Exception:
        return False
    return False


@check("mean: базовые случаи")
def _():
    assert _approx(mean([1, 2, 3]), 2.0)
    assert _approx(mean([1, 2, 3, 4]), 2.5)


@check("mean: пустой ряд -> ValueError")
def _():
    assert _raises(lambda: mean([]))


@check("median: нечётный/чётный и устойчивость к выбросу")
def _():
    assert median([1, 2, 3]) == 2
    assert _approx(median([1, 2, 3, 4]), 2.5)
    assert median([1, 2, 3, 4, 1000]) == 3


@check("spread и summarize")
def _():
    assert _approx(spread([-5, 5]), 10)
    s = summarize([1, 2, 3, 4, 5])
    assert {"count", "mean", "median", "spread", "min", "max", "stdev", "cv"}.issubset(set(s))
    assert s["count"] == 5 and _approx(s["mean"], 3.0)


@check("CV (вариант 10): эталонные значения и краевой кейс mean = 0")
def _():
    assert _approx(coefficient_of_variation([2, 4, 4, 4, 5, 5, 7, 9]), 0.4)
    assert _approx(coefficient_of_variation([10, 10, 10]), 0.0)
    assert coefficient_of_variation([-2, -1, 1, 2]) is None
    assert coefficient_of_variation([-2, -1, 1, 2], zero_mean_as_inf=True) == math.inf


@check("SMA: классика, длина и совпадение с наивной версией")
def _():
    assert _approx(simple_moving_average([1, 2, 3, 4, 5], 3), [2.0, 3.0, 4.0])
    rng = random.Random(0)
    data = [rng.uniform(-10, 10) for _ in range(50)]
    w = 7
    naive = [sum(data[i:i + w]) / w for i in range(len(data) - w + 1)]
    assert _approx(simple_moving_average(data, w), naive)


@check("SMA deque: совпадение с list-реализацией")
def _():
    rng = random.Random(42)
    data = [rng.uniform(-20, 20) for _ in range(60)]
    assert _approx(simple_moving_average_deque(data, 5), simple_moving_average(data, 5))


@check("SMA/CMA/EMA: проверка ошибок")
def _():
    assert _raises(lambda: simple_moving_average([1, 2, 3], 0))
    assert _raises(lambda: simple_moving_average([1, 2], 5))
    assert _raises(lambda: centered_moving_average([1, 2, 3, 4], 2))
    assert _raises(lambda: exponential_moving_average([1, 2], 0))
    assert _raises(lambda: exponential_moving_average([1, 2], 1.5))


@check("generator: воспроизводимость с seed и _validate_n")
def _():
    from num_series.generator import _validate_n

    assert random_series(10, seed=42) == random_series(10, seed=42)
    assert sine_series(10, noise=1.0, seed=1) == sine_series(10, noise=1.0, seed=1)
    assert trend_series(10, noise=0.5, seed=2) == trend_series(10, noise=0.5, seed=2)
    for bad in (-1, 0, 3.5, "abc", None, [5]):
        assert _raises(lambda b=bad: _validate_n(b))


@check("io_file (вариант 10): чтение txt/stdin и номер строки при ошибке")
def _():
    assert load_series_stream(io.StringIO("1\n2.5\n# skip\n3\n"), "<stdin>") == [1.0, 2.5, 3.0]
    try:
        load_series_stream(io.StringIO("1\n2\nfoo\n4\n"), "<stdin>")
        raise AssertionError("Ожидался ValueError")
    except ValueError as err:
        assert ":3:" in str(err) and "строка 3" in str(err)

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "bad.txt"
        p.write_text("10\nxyz\n30\n", encoding="utf-8")
        try:
            load_series_txt(p)
            raise AssertionError("Ожидался ValueError")
        except ValueError as err:
            assert ":2:" in str(err) and "строка 2" in str(err)


@check("CLI (вариант 10): subprocess --input file.txt, --input - и ошибка строки")
def _():
    root = Path(__file__).resolve().parent
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    r_stdin = subprocess.run(
        [sys.executable, str(root / "main.py"), "--input", "-", "--window", "2"],
        input="2\n4\n6\n8\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=root,
        env=env,
        timeout=30,
    )
    assert r_stdin.returncode == 0, r_stdin.stderr
    assert "Коэффициент вариации (CV)" in r_stdin.stdout

    r_bad = subprocess.run(
        [sys.executable, str(root / "main.py"), "--input", "data/sample_invalid.txt", "--window", "3"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=root,
        env=env,
        timeout=30,
    )
    assert r_bad.returncode == 1
    assert ":4:" in r_bad.stderr and "not_a_number" in r_bad.stderr


def main() -> int:
    passed, failed = 0, 0
    print(f"Запуск {len(_CHECKS)} проверок...\n")
    for name, fn in _CHECKS:
        try:
            fn()
        except Exception:
            failed += 1
            print(f"  FAIL  {name}")
            traceback.print_exc()
        else:
            passed += 1
            print(f"  OK    {name}")
    total = passed + failed
    print(f"\nИтог: {passed}/{total} прошло, {failed} упало.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
