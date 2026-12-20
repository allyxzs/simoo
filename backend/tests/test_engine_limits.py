"""Limites de validação do motor de simulação (normalize/classify/score)."""
import pytest

from simoo.engine import VAR_MAX, classify, normalize, score

BASE = {"variables": {"caixa": 50.0, "risco": 20.0}}


def test_horizon_bounds():
    for bad in (0, 1001, -1, 2.5, "24"):
        with pytest.raises(ValueError):
            normalize({**BASE, "horizon": bad})
    assert normalize({**BASE, "horizon": 1})["horizon"] == 1
    assert normalize({**BASE, "horizon": 1000})["horizon"] == 1000


def test_variables_required():
    with pytest.raises(ValueError):
        normalize({"variables": {}})
    with pytest.raises(ValueError):
        normalize({})


def test_event_probability_bounds():
    for bad in (-0.1, 1.1):
        with pytest.raises(ValueError):
            normalize({**BASE, "events": [{"id": "e", "probability": bad}]})
    ok = normalize({**BASE, "events": [{"probability": 1.0}, {"probability": 0.0}]})
    assert [e["id"] for e in ok["events"]] == ["event_0", "event_1"]


def test_unknown_strategy_rejected():
    with pytest.raises(ValueError):
        normalize({**BASE, "agents": [{"strategy": "yolo"}]})
    for strategy in ("aggressive", "balanced", "defensive"):
        assert normalize({**BASE, "agents": [{"strategy": strategy}]})["agents"][0]["strategy"] == strategy


def test_defaults_filled_without_mutating_input():
    scenario = {"variables": {"caixa": 10.0}}
    normalized = normalize(scenario)
    assert normalized["horizon"] == 24
    assert normalized["agents"] == [] and normalized["events"] == []
    assert "horizon" not in scenario  # entrada original intacta


def test_classify_thresholds_and_failure():
    thresholds = {"optimistic": 5.0, "pessimistic": -10.0}
    assert classify(5.0, False, thresholds) == "optimistic"
    assert classify(-10.0, False, thresholds) == "pessimistic"
    assert classify(0.0, False, thresholds) == "realistic"
    assert classify(99.0, True, thresholds) == "pessimistic"  # falha domina


def test_score_is_weighted_average():
    assert score({"a": 100.0, "b": 0.0}, {"a": 3.0, "b": 1.0}) == 75.0
    assert score({}, {"a": 1.0}) == 0.0


def test_var_max_declared():
    assert VAR_MAX == 200.0
