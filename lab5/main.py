"""Точка входа CLI: обработка числовых рядов (ЛР 5 + 5.1, Вариант 10).

Примеры:
    python main.py --input data/sample_valid.txt --window 5 --alpha 0.3
    python main.py --input - --window 3 < data/sample_valid.txt
    python main.py --kind sine --n 1000 --window 10 --benchmark
"""

from __future__ import annotations

import argparse
import csv
import sys
from typing import Dict, List, Optional, TextIO, Tuple

from num_series import (
    benchmark_moving_average,
    centered_moving_average,
    exponential_moving_average,
    load_series_auto,
    load_series_stream,
    load_series_txt,
    random_series,
    save_series_json,
    simple_moving_average,
    sine_series,
    summarize,
    trend_series,
)


def build_series(kind: str, n: int, seed: int) -> List[float]:
    """Генерирует ряд заданного типа."""
    if kind == "random":
        return random_series(n, low=-50.0, high=50.0, seed=seed)
    if kind == "sine":
        return sine_series(n, amplitude=10.0, frequency=2.0, noise=1.5, seed=seed)
    if kind == "trend":
        return trend_series(n, start=0.0, step=1.0, noise=0.5, seed=seed)
    raise ValueError(f"Неизвестный тип ряда: {kind!r}")


def obtain_series(
    args: argparse.Namespace,
    stdin: Optional[TextIO] = None,
) -> Tuple[List[float], str]:
    """Возвращает (ряд, описание источника). Приоритет: --input -> --load -> генератор."""
    if args.input is not None:
        if args.input == "-":
            stream = stdin if stdin is not None else sys.stdin
            return load_series_stream(stream, "<stdin>"), "stdin (-)"
        return load_series_txt(args.input), f"файл (--input): {args.input}"
    if args.load:
        return load_series_auto(args.load), f"файл (--load): {args.load}"
    data = build_series(args.kind, args.n, args.seed)
    return data, f"сгенерирован ({args.kind}, n={args.n}, seed={args.seed})"


def export_series_csv(path: str, data: List[float]) -> None:
    """Экспорт ряда в CSV: столбцы i, value."""
    try:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["i", "value"])
            writer.writerows(enumerate(data))
    except OSError as err:
        raise ValueError(f"Не удалось записать CSV {path}: {err}") from err


def print_series(title: str, values: List[float], fmt: str = "{:>10.3f}") -> None:
    """Печатает числовой ряд (длинные ряды > 25 точек сокращаются)."""
    print(f"\n{title} (n={len(values)}):")
    if len(values) <= 25:
        print(" " + " ".join(fmt.format(v) for v in values))
    else:
        head = " ".join(fmt.format(v) for v in values[:10])
        tail = " ".join(fmt.format(v) for v in values[-5:])
        print(f" {head}  ...  {tail}")


def print_stats(stats: Dict[str, Optional[float]]) -> None:
    """Печатает блок статистических показателей (включая CV для варианта 10)."""
    print(f"Количество точек (n)     : {int(stats['count'] or 0):>10d}")
    print(f"Среднее арифметическое   : {stats['mean']:>10.4f}")
    print(f"Медиана                  : {stats['median']:>10.4f}")
    print(f"Размах (max - min)       : {stats['spread']:>10.4f}")
    print(f"СКО (sigma)              : {stats['stdev']:>10.4f}")
    cv = stats["cv"]
    cv_str = "None (mean = 0)" if cv is None else f"{cv:>10.4f}"
    print(f"Коэффициент вариации (CV): {cv_str}")
    print(f"min / max                : {stats['min']:>10.4f} / {stats['max']:.4f}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Алгоритмическая обработка числовых рядов (Вариант 10)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--input", metavar="FILE", help="файл с числами (1 в строке) или '-' для stdin")
    parser.add_argument("--load", metavar="PATH", help="загрузить ряд из .json/.txt/.csv")
    parser.add_argument("--kind", choices=["random", "sine", "trend"], default="sine", help="тип ряда")
    parser.add_argument("--n", type=int, default=1000, help="количество точек в ряде")
    parser.add_argument("--seed", type=int, default=42, help="зерно ГПСЧ")
    parser.add_argument("--window", type=int, default=10, help="размер окна k для SMA")
    parser.add_argument("--alpha", type=float, default=0.3, help="коэффициент сглаживания EMA, 0 < alpha <= 1")
    parser.add_argument("--save", metavar="PATH", help="сохранить ряд в JSON")
    parser.add_argument("--export", metavar="FILE", help="экспортировать ряд в CSV")
    parser.add_argument("--benchmark", action="store_true", help="замерить время SMA для list и deque")
    return parser


def main(argv: Optional[List[str]] = None, stdin: Optional[TextIO] = None) -> int:
    """Точка входа CLI. Возвращает код выхода (0 — успех, 1 — ошибка)."""
    args = build_parser().parse_args(argv)

    try:
        data, source = obtain_series(args, stdin=stdin)
        if args.save:
            meta = {"source": source}
            if args.input is None and not args.load:
                meta.update({"kind": args.kind, "seed": args.seed})
            save_series_json(data, args.save, meta=meta)
            print(f"[сохранено] {args.save} ({len(data)} точек)")
        if args.export:
            export_series_csv(args.export, data)
            print(f"[экспортировано] {args.export} ({len(data)} точек)")

        stats = summarize(data)
        sma = simple_moving_average(data, args.window)
        ema = exponential_moving_average(data, args.alpha)
        cma = centered_moving_average(data, args.window) if args.window % 2 == 1 else None
    except ValueError as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1

    print("=" * 60)
    print(f"Источник данных: {source}")
    print("-" * 60)
    print_stats(stats)
    print_series("Исходный ряд", data)
    print_series(f"SMA (window={args.window})", sma)
    print_series(f"EMA (alpha={args.alpha})", ema)
    if cma is not None:
        print_series(f"Центрированное MA (window={args.window})", cma)

    if args.benchmark:
        print("-" * 60)
        print("Замер времени выполнения SMA (среднее за 1000 повторов):")
        timings = benchmark_moving_average(data, args.window, repeats=1000)
        print(f"  list : {timings['list']:.8f} с")
        print(f"  deque: {timings['deque']:.8f} с")
        ratio = timings["list"] / timings["deque"] if timings["deque"] > 0 else 0.0
        print(f"  отношение (list / deque): {ratio:.2f}")

    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
