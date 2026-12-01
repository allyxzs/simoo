"""Simulation Engine + Multi-Agent System.

Um cenário é um dicionário JSON com variáveis, agentes, eventos, decisões e
condições de falha. O motor avança passo a passo: cada agente age conforme sua
estratégia, eventos de risco disparam (e podem disparar outros eventos) e o
estado do mundo evolui. Tudo é determinístico dado um `seed`.
"""
from __future__ import annotations

import copy
import math
import random
from typing import Any

# estratégia -> probabilidades de ação e exposição a risco gerada
STRATEGIES: dict[str, dict[str, float]] = {
    "aggressive": {"invest": 0.55, "defend": 0.15, "exposure": 0.25},
    "balanced": {"invest": 0.35, "defend": 0.35, "exposure": 0.08},
    "defensive": {"invest": 0.15, "defend": 0.60, "exposure": -0.05},
}
VAR_MAX = 200.0


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def normalize(scenario: dict[str, Any]) -> dict[str, Any]:
    """Valida e preenche padrões. Levanta ValueError para cenários inválidos."""
    s = copy.deepcopy(scenario)
    s.setdefault("name", "Cenário sem nome")
    s.setdefault("horizon", 24)
    for key in ("agents", "events", "decisions", "failure_conditions"):
        s.setdefault(key, [])
    s.setdefault("variables", {})
    s.setdefault("drift", {})
    s.setdefault("thresholds", {"optimistic": 5.0, "pessimistic": -10.0})
    if not isinstance(s["horizon"], int) or not 1 <= s["horizon"] <= 1000:
        raise ValueError("horizon deve ser um inteiro entre 1 e 1000")
    if not s["variables"]:
        raise ValueError("o cenário precisa de ao menos uma variável")
    s.setdefault("objective", {k: 1.0 for k in s["variables"] if k != "budget"} or {k: 1.0 for k in s["variables"]})
    for i, e in enumerate(s["events"]):
        e.setdefault("id", f"event_{i}")
        e.setdefault("name", e["id"])
        e.setdefault("impact", {})
        e.setdefault("triggers", {})
        if not 0 <= e.get("probability", 0) <= 1:
            raise ValueError(f"evento {e['id']}: probability deve estar entre 0 e 1")
    for i, a in enumerate(s["agents"]):
        a.setdefault("id", f"agent_{i}")
        a.setdefault("name", a["id"])
        a.setdefault("strategy", "balanced")
        a.setdefault("risk_appetite", 0.5)
        a.setdefault("count", 1)
        if a["strategy"] not in STRATEGIES:
            raise ValueError(f"agente {a['id']}: estratégia desconhecida '{a['strategy']}'")
    return s


def score(variables: dict[str, float], objective: dict[str, float]) -> float:
    total = sum(objective.values()) or 1.0
    return sum(variables.get(k, 0.0) * w for k, w in objective.items()) / total


def _failed(variables: dict[str, float], conditions: list[dict[str, Any]]) -> bool:
    for c in conditions:
        val = variables.get(c["variable"])
        if val is None:
            continue
        if c.get("op", "<") == "<" and val < c["value"]:
            return True
        if c.get("op") == ">" and val > c["value"]:
            return True
    return False


def classify(delta: float, failed: bool, thresholds: dict[str, float]) -> str:
    if failed or delta <= thresholds["pessimistic"]:
        return "pessimistic"
    if delta >= thresholds["optimistic"]:
        return "optimistic"
    return "realistic"


def simulate(scenario: dict[str, Any], seed: int = 0, record: bool = False) -> dict[str, Any]:
    """Executa uma única simulação. `scenario` deve ter passado por `normalize`."""
    rng = random.Random(seed)
    sc = scenario
    v = {k: float(x) for k, x in sc["variables"].items()}
    obj = sc["objective"]
    start = score(v, obj)
    defence = {a["id"]: 0.0 for a in sc["agents"]}
    boost: dict[str, float] = {}
    fired: list[tuple[int, str]] = []
    traj: list[float] = []
    log: list[dict[str, Any]] = []
    failed_step = None

    def emit(step: int, kind: str, who: str, text: str) -> None:
        if record:
            log.append({"step": step, "kind": kind, "actor": who, "text": text, "state": {k: round(x, 2) for k, x in v.items()}})

    def apply(effects: dict[str, float], scale: float = 1.0) -> None:
        for k, d in effects.items():
            if k in v:
                v[k] = _clamp(v[k] + d * scale, 0.0, VAR_MAX)

    for t in range(sc["horizon"]):
        for d in sc["decisions"]:
            if d.get("at_step", 0) == t:
                apply(d.get("effects", {}))
                emit(t, "decision", "decisão", d.get("name", d.get("id", "decisão")))
        apply(sc["drift"])

        exposure = 0.0
        for a in sc["agents"]:
            st = STRATEGIES[a["strategy"]]
            n = math.sqrt(max(1, a["count"]))
            appetite = a["risk_appetite"]
            defence[a["id"]] *= 0.92
            p_inv = _clamp(st["invest"] * (0.6 + 0.8 * appetite))
            r = rng.random()
            if r < p_inv:
                goal = a.get("goal")
                if goal in v:
                    apply({goal: (1.0 + 2.0 * appetite) * n})
                apply({"budget": -0.8 * (1 + appetite) * n})
                emit(t, "agent", a["name"], f"investe em {goal or 'crescimento'}")
            elif r < p_inv + st["defend"]:
                defence[a["id"]] = min(0.6, defence[a["id"]] + 0.08 * n)
                emit(t, "agent", a["name"], "reforça defesas")
            exposure += st["exposure"] / max(1, len(sc["agents"]))

        protection = 1.0
        for dv in defence.values():
            protection *= 1.0 - dv
        protection = 1.0 - protection

        next_boost: dict[str, float] = {}
        for e in sc["events"]:
            p = e.get("probability", 0.0) * (1.0 + max(exposure, -0.5)) + boost.get(e["id"], 0.0)
            p = _clamp(p * (1.0 - e.get("mitigation", 0.6) * protection))
            if rng.random() < p:
                apply(e["impact"], rng.lognormvariate(0.0, 0.25))
                fired.append((t, e["id"]))
                emit(t, "event", e["name"], "evento disparado")
                for target, tp in e["triggers"].items():
                    next_boost[target] = max(next_boost.get(target, 0.0), tp)
        boost = next_boost

        traj.append(score(v, obj))
        if failed_step is None and _failed(v, sc["failure_conditions"]):
            failed_step = t
            emit(t, "failure", "sistema", "condição de falha atingida")

    final = score(v, obj)
    failed = failed_step is not None
    out = {
        "seed": seed,
        "final": {k: round(x, 2) for k, x in v.items()},
        "score": final,
        "delta": final - start,
        "failed": failed,
        "failed_step": failed_step,
        "outcome": classify(final - start, failed, sc["thresholds"]),
        "events": fired,
        "trajectory": traj,
    }
    if record:
        out["log"] = log
    return out
