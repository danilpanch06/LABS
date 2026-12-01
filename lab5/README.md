# Алгоритмическая обработка числовых рядов (ЛР 5 + 5.1 + 5.2, Вариант 10)

Модульное консольное приложение на Python с полным комплектом модульных, дифференциальных и интеграционных тестов (`pytest` + автономный `run_self_tests.py`).

## Особенности варианта 10

* **Источник ряда:** пользовательский файл `--input file.txt` (по одному числу на строку; пустые строки и `#`-комментарии пропускаются), а также чтение из стандартного потока ввода `--input -` (`stdin`).
* **Дополнительный статистический показатель:** коэффициент вариации $CV = \sigma / \text{mean}$. При $\text{mean} = 0$ функция `coefficient_of_variation` корректно возвращает `None` (или `inf` при `zero_mean_as_inf=True`).
* **Скользящие средние:** `SMA` на списке и на `collections.deque` за $O(n)$, `EMA`, центрированное `MA`, а также бенчмарк `list` vs `deque` (`--benchmark`).
* **Краевой кейс:** при наличии нечисловой строки во входном файле или `stdin` выбрасывается `ValueError` с указанием номера строки (`:<lineno>:` / `строка <lineno>`), а CLI завершается с кодом `1`.
* **Параметры по умолчанию:** `n = 1000`, `window (k) = 10`.

## Структура проекта

```text
num_series_app/
├── num_series/
│   ├── __init__.py          # экспорт публичного API пакета
│   ├── generator.py         # генераторы: random_series, sine_series, trend_series
│   ├── stats.py             # mean, median, spread, variance, stdev, coefficient_of_variation, summarize
│   ├── moving_average.py    # SMA (list и deque), CMA, EMA, benchmark_moving_average
│   ├── deque_average.py     # отдельный модуль SMA/CMA/EMA на collections.deque (ЛР 5.1)
│   ├── io_json.py           # сохранение и чтение JSON
│   └── io_file.py           # чтение TXT, stdin, CSV и автовыбор парсера
├── tests/                   # модуль автоматизированного тестирования (ЛР 5.2)
│   ├── __init__.py
│   ├── test_generator.py    # валидация n, границы, seed
│   ├── test_stats.py        # mean, median, spread, summarize, CV и краевой кейс mean=0
│   ├── test_moving_average.py # SMA/CMA/EMA, сравнение с наивной формулой, benchmark
│   ├── test_deque_average.py  # дифференциальные тесты deque vs list
│   ├── test_io_json.py      # JSON round-trip и обработка ошибок (tmp_path)
│   ├── test_io_file.py      # TXT, stdin, CSV, auto-парсер и ошибки с номером строки
│   └── test_cli.py          # интеграционные тесты main.py через subprocess
├── data/
│   ├── sample_valid.txt     # пример корректного файла (вариант 10)
│   └── sample_invalid.txt   # пример файла с нечисловой строкой (краевой кейс)
├── conftest.py              # настройка sys.path для pytest
├── pytest.ini               # конфигурация pytest (-v --tb=short)
├── run_self_tests.py        # автономный запуск проверок без pytest
├── main.py                  # точка входа CLI
└── README.md                # документация
```

## Примеры запуска приложения

```bash
# Чтение пользовательского файла (вариант 10)
python main.py --input data/sample_valid.txt --window 5 --alpha 0.3

# Чтение из stdin (Linux / macOS)
python main.py --input - --window 3 < data/sample_valid.txt

# Чтение из stdin (Windows PowerShell)
Get-Content data/sample_valid.txt | python main.py --input - --window 3

# Проверка краевого кейса (нечисловая строка с номером строки)
python main.py --input data/sample_invalid.txt --window 3

# Замер производительности SMA: list vs deque (ЛР 5.1)
python main.py --kind random --n 5000 --window 20 --benchmark

# Сохранение в JSON и экспорт в CSV
python main.py --input data/sample_valid.txt --window 5 --save data/out.json --export data/out.csv
```

## Запуск тестов (ЛР 5.2)

```bash
# Установка pytest (один раз)
pip install pytest

# Запуск всех 7 тестовых модулей (с флагами -v --tb=short из pytest.ini)
pytest

# Точечный запуск одного файла тестов
pytest tests/test_io_json.py

# Запуск тестов по фильтру имени
pytest -k median

# Остановка на первом упавшем тесте
pytest -x

# Автономные проверки без установки pytest
python run_self_tests.py
```
