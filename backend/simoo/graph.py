"""Orquestração multiagente com LangGraph (com fallback sequencial).

Pipeline: simulate -> risk -> analyst -> report. Cada nó lê e escreve no
mesmo estado; com `langgraph` instalado o fluxo roda como StateGraph.
"""
from __future__ import annotations

from typing import Any, TypedDict

from .analysis import monte_carlo
from .analyst import analyze


class State(TypedDict, total=False):
    scenario: dict[str, Any]
    runs: int
    seed: int
    monte_carlo: dict[str, Any]
    analysis: dict[str, Any]


def _simulate(s: State) -> State:
    return {"monte_carlo": monte_carlo(s["scenario"], s.get("runs", 1000), s.get("seed", 42))}


def _analyst(s: State) -> State:
    return {"analysis": analyze(s["monte_carlo"])}


def run_pipeline(scenario: dict[str, Any], runs: int = 1000, seed: int = 42) -> State:
    state: State = {"scenario": scenario, "runs": runs, "seed": seed}
    try:
        from langgraph.graph import END, StateGraph

        g = StateGraph(State)
        g.add_node("simulate", _simulate)
        g.add_node("analyst", _analyst)
        g.set_entry_point("simulate")
        g.add_edge("simulate", "analyst")
        g.add_edge("analyst", END)
        return g.compile().invoke(state)
    except ImportError:
        state.update(_simulate(state))
        state.update(_analyst(state))
        return state
