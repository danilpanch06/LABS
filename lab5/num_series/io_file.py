"""Чтение числовых рядов из текстовых файлов, CSV и стандартного ввода (stdin).

Для варианта 10 реализована строгая проверка каждой строки (одно число на строку):
при обнаружении нечисловой строки выбрасывается ValueError с указанием номера строки.
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Iterable, List, Union

PathLike = Union[str, Path]
_SEPARATORS = re.compile(r"[,;\s]+")


def load_series_stream(
    lines: Iterable[str],
    source_name: str = "<stdin>",
) -> List[float]:
    """Читает числа из потока строк (по одному числу в строке).

    Пустые строки и комментарии, начинающиеся с '#', пропускаются.
    При наличии нечисловой строки выбрасывает ValueError с указанием номера строки.
    """
    result: List[float] = []
    for lineno, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            value = float(line)
        except ValueError as err:
            raise ValueError(
                f"{source_name}:{lineno}: (строка {lineno}) '{line}' не является числом"
            ) from err
        if math.isnan(value) or math.isinf(value):
            raise ValueError(
                f"{source_name}:{lineno}: (строка {lineno}) '{line}' не является конечным числом"
            )
        result.append(value)

    if not result:
        raise ValueError(f"Источник {source_name} не содержит чисел")
    return result


def load_series_txt(path: PathLike) -> List[float]:
    """Читает числа из текстового файла (.txt) — по одному числу на строку.

    Краевой кейс (вариант 10): при нечисловой строке выбрасывает ValueError
    с точным номером строки.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")

    try:
        with file_path.open("r", encoding="utf-8") as f:
            return load_series_stream(f, source_name=str(file_path))
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err


def load_series_csv(path: PathLike) -> List[float]:
    """Читает числа из .csv через разделитель (возможно, с заголовком в 1-й строке)."""
    file_path = Path(path)
    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")

    result: List[float] = []
    try:
        with file_path.open("r", encoding="utf-8") as f:
            for lineno, raw in enumerate(f, start=1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                tokens = [t for t in _SEPARATORS.split(line) if t]
                if not tokens:
                    continue
                try:
                    values = [float(t) for t in tokens]
                except ValueError as err:
                    if lineno == 1:
                        continue  # считаем первую нечисловую строку заголовком
                    raise ValueError(
                        f"{file_path}:{lineno}: (строка {lineno}) строка '{line}' содержит "
                        "нечисловые значения"
                    ) from err
                if any(math.isnan(v) or math.isinf(v) for v in values):
                    raise ValueError(
                        f"{file_path}:{lineno}: (строка {lineno}) строка '{line}' содержит "
                        "неконечные значения (NaN/inf)"
                    )
                result.extend(values)
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err

    if not result:
        raise ValueError(f"Файл {file_path} не содержит чисел")
    return result


def load_series_auto(path: PathLike) -> List[float]:
    """Автоматически выбирает парсер по расширению файла."""
    from .io_json import load_series_json

    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return load_series_json(path)
    if suffix in {".txt", ".dat"}:
        return load_series_txt(path)
    if suffix in {".csv", ".tsv"}:
        return load_series_csv(path)
    try:
        return load_series_txt(path)
    except ValueError:
        return load_series_csv(path)
