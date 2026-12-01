"""Интеграционные тесты CLI через subprocess (ЛР 5.2 + Вариант 10)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "main.py"


def run_cli(*args: str, stdin_text: str | None = None) -> subprocess.CompletedProcess:
    """Запустить main.py в отдельном процессе и вернуть CompletedProcess."""
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, str(MAIN), *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=ROOT,
        env=env,
        timeout=30,
    )


class TestCLI:
    def test_runs_successfully(self):
        r = run_cli("--kind", "sine", "--n", "20", "--window", "3", "--seed", "1")
        assert r.returncode == 0, r.stderr
        assert "Среднее" in r.stdout
        assert "SMA" in r.stdout

    def test_all_kinds_work(self):
        for kind in ("random", "sine", "trend"):
            r = run_cli("--kind", kind, "--n", "10")
            assert r.returncode == 0, f"{kind}: {r.stderr}"

    def test_defaults_work(self):
        r = run_cli()
        assert r.returncode == 0, r.stderr

    def test_invalid_kind_fails(self):
        r = run_cli("--kind", "foo")
        assert r.returncode != 0

    def test_invalid_n_fails_gracefully(self):
        r = run_cli("--n", "-5")
        assert r.returncode == 1
        assert "Ошибка" in r.stderr

    def test_benchmark_flag(self):
        r = run_cli("--kind", "random", "--n", "50", "--window", "5", "--benchmark")
        assert r.returncode == 0, r.stderr
        assert "list" in r.stdout and "deque" in r.stdout


class TestCLIIO:
    """Тесты расширения --save / --load."""

    def test_save_then_load(self, tmp_path: Path):
        pytest.importorskip("num_series.io_json")
        path = tmp_path / "series.json"
        r1 = run_cli("--kind", "sine", "--n", "10", "--save", str(path))
        assert r1.returncode == 0, r1.stderr
        assert path.exists()

        r2 = run_cli("--load", str(path), "--window", "3")
        assert r2.returncode == 0, r2.stderr

    def test_load_missing_file_fails(self, tmp_path: Path):
        pytest.importorskip("num_series.io_json")
        r = run_cli("--load", str(tmp_path / "nope.json"))
        assert r.returncode == 1


class TestCLIVariant10:
    """Интеграционные тесты сценариев варианта 10 (--input, stdin, CV, краевой кейс)."""

    def test_input_file_shows_cv_sma_ema(self, tmp_path: Path):
        f = tmp_path / "series.txt"
        f.write_text("10\n20\n30\n40\n50\n", encoding="utf-8")
        r = run_cli("--input", str(f), "--window", "3", "--alpha", "0.5")
        assert r.returncode == 0, r.stderr
        assert "Коэффициент вариации (CV)" in r.stdout
        assert "SMA (window=3)" in r.stdout
        assert "EMA (alpha=0.5)" in r.stdout

    def test_input_stdin_dash(self):
        r = run_cli("--input", "-", "--window", "2", stdin_text="2\n4\n6\n8\n")
        assert r.returncode == 0, r.stderr
        assert "stdin (-)" in r.stdout
        assert "5.0000" in r.stdout
        assert "3.000" in r.stdout and "7.000" in r.stdout

    def test_input_non_numeric_line_fails_with_lineno(self, tmp_path: Path):
        f = tmp_path / "broken.txt"
        f.write_text("1.0\n2.0\nBAD_VALUE\n4.0\n", encoding="utf-8")
        r = run_cli("--input", str(f), "--window", "2")
        assert r.returncode == 1
        assert ":3:" in r.stderr
        assert "строка 3" in r.stderr
        assert "BAD_VALUE" in r.stderr

    def test_zero_mean_cv_handled_gracefully(self, tmp_path: Path):
        f = tmp_path / "zero_mean.txt"
        f.write_text("-5\n-1\n1\n5\n", encoding="utf-8")
        r = run_cli("--input", str(f), "--window", "2")
        assert r.returncode == 0, r.stderr
        assert "None (mean = 0)" in r.stdout

    def test_window_larger_than_series_fails(self, tmp_path: Path):
        f = tmp_path / "short.txt"
        f.write_text("1\n2\n", encoding="utf-8")
        r = run_cli("--input", str(f), "--window", "5")
        assert r.returncode == 1
        assert "Ошибка" in r.stderr
