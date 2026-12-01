"""Тесты модуля num_series.stats (базовые показатели + коэффициент вариации варианта 10)."""

import math
import pytest

from num_series.stats import (
    coefficient_of_variation,
    mean,
    median,
    spread,
    stdev,
    summarize,
    variance,
)


class TestMean:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([1], 1.0),
            ([1, 2, 3], 2.0),
            ([1, 2, 3, 4], 2.5),
            ([-5, 5], 0.0),
            ([0, 0, 0], 0.0),
        ],
    )
    def test_basic(self, data, expected):
        assert mean(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="пуст"):
            mean([])

    def test_floats(self):
        assert mean([0.1, 0.2, 0.3]) == pytest.approx(0.2)


class TestMedian:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([1], 1),
            ([1, 2, 3], 2),
            ([3, 1, 2], 2),
            ([1, 2, 3, 4], 2.5),
            ([4, 1, 3, 2], 2.5),
            ([-3, -1, -2], -2),
            ([0, 0, 0, 0], 0),
        ],
    )
    def test_basic(self, data, expected):
        assert median(data) == pytest.approx(expected)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            median([])

    def test_resistant_to_outlier(self):
        clean = [1, 2, 3, 4, 5]
        with_outlier = [1, 2, 3, 4, 1000]
        assert median(clean) == 3
        assert median(with_outlier) == 3


class TestSpread:
    @pytest.mark.parametrize(
        "data, expected",
        [
            ([5], 0),
            ([1, 2, 3], 2),
            ([-10, 10], 20),
            ([0, 0, 0], 0),
        ],
    )
    def test_basic(self, data, expected):
        assert spread(data) == expected

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            spread([])


class TestCoefficientOfVariation:
    """Тесты дополнительного показателя варианта 10: CV = sigma / mean."""

    @pytest.mark.parametrize(
        "data, expected_cv",
        [
            # mean = 5.0, sigma = 2.0 -> CV = 0.4
            ([2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0], 0.4),
            # константный ряд: mean = 10.0, sigma = 0.0 -> CV = 0.0
            ([10.0, 10.0, 10.0, 10.0], 0.0),
            # mean = 20.0, sigma = sqrt(((10^2 + 0 + 10^2)/3)) = sqrt(200/3) -> CV = sqrt(200/3) / 20
            ([10.0, 20.0, 30.0], math.sqrt(200.0 / 3.0) / 20.0),
            # отрицательное среднее: mean = -4.0, sigma = 2.0 -> CV = -0.5
            ([-6.0, -2.0], -0.5),
        ],
    )
    def test_cv_reference_values(self, data, expected_cv):
        assert coefficient_of_variation(data) == pytest.approx(expected_cv)

    def test_variance_and_stdev_ddof(self):
        data = [2.0, 4.0, 4.0, 4.0, 5.0, 5.0, 7.0, 9.0]
        assert variance(data, ddof=0) == pytest.approx(4.0)
        assert stdev(data, ddof=0) == pytest.approx(2.0)
        assert variance(data, ddof=1) == pytest.approx(32.0 / 7.0)

    def test_zero_mean_edge_case_returns_none_or_inf(self):
        """Краевой кейс варианта 10: при mean == 0 не падает с ZeroDivisionError."""
        zero_mean_series = [-3.0, -1.0, 1.0, 3.0]
        assert mean(zero_mean_series) == pytest.approx(0.0)
        assert coefficient_of_variation(zero_mean_series) is None
        assert coefficient_of_variation(zero_mean_series, zero_mean_as_inf=True) == math.inf

    def test_empty_raises(self):
        with pytest.raises(ValueError, match="пуст"):
            coefficient_of_variation([])


class TestSummarize:
    def test_keys(self):
        s = summarize([1, 2, 3, 4, 5])
        assert {"count", "mean", "median", "spread", "min", "max"}.issubset(set(s))
        assert "stdev" in s and "cv" in s

    def test_values(self):
        s = summarize([1, 2, 3, 4, 5])
        assert s["count"] == 5
        assert s["mean"] == pytest.approx(3.0)
        assert s["median"] == 3
        assert s["spread"] == 4
        assert s["min"] == 1
        assert s["max"] == 5
        assert s["stdev"] == pytest.approx(math.sqrt(2.0))
        assert s["cv"] == pytest.approx(math.sqrt(2.0) / 3.0)

    def test_empty_raises(self):
        with pytest.raises(ValueError):
            summarize([])
