from simoo import export
from simoo.analysis import compare, monte_carlo, what_if
from simoo.analyst import analyze
from simoo.engine import normalize, simulate
from simoo.fastpath import quick_estimate
from simoo.graph import run_pipeline
from simoo.templates import TEMPLATES

SC = TEMPLATES[0]["scenario"]


def test_deterministic():
    sc = normalize(SC)
    assert simulate(sc, 7)["score"] == simulate(sc, 7)["score"]


def test_probabilities_sum_to_one():
    r = monte_carlo(SC, runs=300)
    assert abs(sum(r["probabilities"].values()) - 1) < 1e-9
    assert 0 <= r["failure_rate"] <= 1 and len(r["timeline"]) == SC["horizon"]


def test_whatif_lower_risk_event_helps():
    r = what_if(SC, {"events.ransomware.probability": 0.0, "events.phishing.probability": 0.0}, runs=300)
    assert r["delta"]["mean_score"] > 0


def test_compare_ranks():
    safe = {**SC, "events": [{**e, "probability": e["probability"] / 4} for e in SC["events"]]}
    r = compare([{"name": "atual", "scenario": SC}, {"name": "reforçado", "scenario": safe}], runs=200)
    assert r["best"] == "reforçado"


def test_invalid():
    for bad in ({"variables": {}}, {"variables": {"a": 1}, "horizon": 0}):
        try:
            normalize(bad)
        except ValueError:
            continue
        raise AssertionError("deveria falhar")


def test_pipeline_and_export():
    st = run_pipeline(SC, runs=200)
    rep = {"monte_carlo": st["monte_carlo"], "analysis": analyze(st["monte_carlo"])}
    assert export.to_pdf(rep).startswith(b"%PDF") and b"secao" in export.to_csv(rep)
    assert export.to_json(rep).startswith(b"{")


def test_fastpath():
    assert quick_estimate([{"probability": 0.1, "loss": 5}], 10, runs=500)["mean_loss"] > 0
