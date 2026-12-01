"""Monte Carlo, Risk Intelligence, What-If e Scenario Comparison."""
from __future__ import annotations

import copy
import math
from typing import Any

from .engine import normalize, score, simulate


def percentile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (k - lo)


def monte_carlo(scenario: dict[str, Any], runs: int = 1000, seed: int = 42) -> dict[str, Any]:
    if not 1 <= runs <= 200_000:
        raise ValueError("runs deve estar entre 1 e 200000")
    sc = normalize(scenario)
    res = [simulate(sc, seed + i) for i in range(runs)]
    scores = sorted(r["score"] for r in res)
    mean = sum(scores) / runs
    std = math.sqrt(sum((x - mean) ** 2 for x in scores) / max(1, runs - 1))
    lo, hi = scores[0], scores[-1]
    bins = 20
    width = (hi - lo) / bins or 1.0
    hist = [0] * bins
    for x in scores:
        hist[min(bins - 1, int((x - lo) / width))] += 1
    classes = {"optimistic": 0, "realistic": 0, "pessimistic": 0}
    for r in res:
        classes[r["outcome"]] += 1
    H = sc["horizon"]
    steps = []
    for t in range(H):
        col = sorted(r["trajectory"][t] for r in res)
        steps.append({"step": t, "mean": sum(col) / runs, "p10": percentile(col, 0.1), "p90": percentile(col, 0.9)})
    failures = sum(r["failed"] for r in res)
    return {
        "scenario": sc["name"],
        "runs": runs,
        "seed": seed,
        "mean_score": mean,
        "std": std,
        "ci95": [mean - 1.96 * std / math.sqrt(runs), mean + 1.96 * std / math.sqrt(runs)],
        "percentiles": {f"p{int(q * 100)}": percentile(scores, q) for q in (0.05, 0.25, 0.5, 0.75, 0.95)},
        "failure_rate": failures / runs,
        "probabilities": {k: v / runs for k, v in classes.items()},
        "histogram": {"min": lo, "max": hi, "bins": hist},
        "timeline": steps,
        "risks": risk_intelligence(sc, res),
    }


def risk_intelligence(sc: dict[str, Any], res: list[dict[str, Any]]) -> list[dict[str, Any]]:
    n = len(res)
    out = []
    for e in sc["events"]:
        w = [r for r in res if any(ev == e["id"] for _, ev in r["events"])]
        wo = [r for r in res if r not in w] if len(w) < n else []
        if not w:
            out.append({"id": e["id"], "name": e["name"], "frequency": 0.0, "failure_lift": 0.0, "score_delta": 0.0, "expected_loss": 0.0})
            continue
        f_with = sum(r["failed"] for r in w) / len(w)
        f_wo = (sum(r["failed"] for r in wo) / len(wo)) if wo else f_with
        s_with = sum(r["score"] for r in w) / len(w)
        s_wo = (sum(r["score"] for r in wo) / len(wo)) if wo else s_with
        freq = len(w) / n
        out.append({
            "id": e["id"], "name": e["name"], "frequency": freq,
            "failure_lift": f_with - f_wo, "score_delta": s_with - s_wo,
            "expected_loss": freq * max(0.0, s_wo - s_with),
        })
    top = max((r["expected_loss"] for r in out), default=0.0) or 1.0
    for r in out:
        ratio = r["expected_loss"] / top
        r["level"] = "high" if ratio >= 0.66 else "medium" if ratio >= 0.25 else "low"
    return sorted(out, key=lambda r: -r["expected_loss"])


def _set_path(obj: Any, path: str, value: Any) -> None:
    """`events.ransomware.probability` — listas aceitam índice ou `id`."""
    parts = path.split(".")
    for p in parts[:-1]:
        obj = _step(obj, p)
    last = parts[-1]
    if isinstance(obj, list):
        obj[_index(obj, last)] = value
    else:
        obj[last] = value


def _index(lst: list, key: str) -> int:
    if key.isdigit():
        return int(key)
    for i, item in enumerate(lst):
        if isinstance(item, dict) and item.get("id") == key:
            return i
    raise KeyError(f"item '{key}' não encontrado")


def _step(obj: Any, key: str) -> Any:
    return obj[_index(obj, key)] if isinstance(obj, list) else obj[key]


def what_if(scenario: dict[str, Any], overrides: dict[str, Any], runs: int = 1000, seed: int = 42) -> dict[str, Any]:
    variant = copy.deepcopy(scenario)
    for path, value in overrides.items():
        _set_path(variant, path, value)
    variant["name"] = f"{scenario.get('name', 'Cenário')} (what-if)"
    a, b = monte_carlo(scenario, runs, seed), monte_carlo(variant, runs, seed)
    return {
        "overrides": overrides, "baseline": a, "variant": b,
        "delta": {
            "mean_score": b["mean_score"] - a["mean_score"],
            "failure_rate": b["failure_rate"] - a["failure_rate"],
            "probabilities": {k: b["probabilities"][k] - a["probabilities"][k] for k in a["probabilities"]},
        },
    }


def compare(options: list[dict[str, Any]], runs: int = 1000, seed: int = 42) -> dict[str, Any]:
    rows = []
    for opt in options:
        sc = opt["scenario"]
        sc = {**sc, "name": opt.get("name", sc.get("name", "Opção"))}
        r = monte_carlo(sc, runs, seed)
        rows.append({
            "name": sc["name"], "mean_score": r["mean_score"], "std": r["std"],
            "failure_rate": r["failure_rate"], "probabilities": r["probabilities"],
            "utility": r["mean_score"] - 40.0 * r["failure_rate"] - 0.25 * r["std"],
        })
    rows.sort(key=lambda r: -r["utility"])
    return {"ranking": rows, "best": rows[0]["name"] if rows else None, "runs": runs}
