"""Limites do Monte Carlo/percentis e tetos declarados na API."""
from pathlib import Path

import pytest

from simoo.analysis import monte_carlo, percentile

SCENARIO = {"variables": {"caixa": 50.0}, "horizon": 4}
API_SOURCE = (Path(__file__).resolve().parents[1] / "simoo" / "api.py").read_text(encoding="utf-8")


def test_percentile_empty_and_edges():
    assert percentile([], 0.5) == 0.0
    vals = [0.0, 10.0, 20.0, 30.0, 40.0]
    assert percentile(vals, 0.0) == 0.0
    assert percentile(vals, 1.0) == 40.0
    assert percentile(vals, 0.5) == 20.0


def test_percentile_interpolates():
    assert percentile([0.0, 10.0], 0.25) == 2.5
    assert percentile([5.0], 0.95) == 5.0


def test_monte_carlo_runs_bounds():
    for bad in (0, -1, 200_001):
        with pytest.raises(ValueError):
            monte_carlo(SCENARIO, runs=bad)


def test_monte_carlo_single_run_is_consistent():
    result = monte_carlo(SCENARIO, runs=1, seed=1)
    assert result["runs"] == 1
    assert abs(sum(result["probabilities"].values()) - 1) < 1e-9
    assert len(result["timeline"]) == SCENARIO["horizon"]
    assert sum(result["histogram"]["bins"]) == 1


def test_monte_carlo_is_deterministic_by_seed():
    a = monte_carlo(SCENARIO, runs=50, seed=7)
    b = monte_carlo(SCENARIO, runs=50, seed=7)
    assert a["mean_score"] == b["mean_score"]
    assert a["percentiles"] == b["percentiles"]


def test_api_run_caps_declared():
    assert "Field(1000, ge=1, le=200_000)" in API_SOURCE   # RunRequest.runs
    assert "Field(500, ge=1, le=50_000)" in API_SOURCE     # CompareRequest.runs
