"""Cenários prontos para começar rápido."""
from __future__ import annotations

TEMPLATES = [
    {
        "key": "ransomware", "area": "Cibersegurança", "name": "Incidente de ransomware",
        "scenario": {
            "name": "Incidente de ransomware", "horizon": 24,
            "variables": {"budget": 100, "stability": 80, "reputation": 70, "revenue": 60},
            "objective": {"stability": 1.5, "reputation": 1, "revenue": 1},
            "drift": {"revenue": 0.15},
            "agents": [
                {"id": "soc", "name": "Time de SOC", "goal": "stability", "strategy": "defensive", "risk_appetite": 0.3, "count": 4},
                {"id": "cto", "name": "CTO", "goal": "revenue", "strategy": "balanced", "risk_appetite": 0.5, "count": 1},
                {"id": "attacker", "name": "Atacante externo", "goal": "revenue", "strategy": "aggressive", "risk_appetite": 0.9, "count": 2},
            ],
            "events": [
                {"id": "phishing", "name": "Campanha de phishing", "probability": 0.10, "impact": {"stability": -6, "reputation": -2}, "triggers": {"ransomware": 0.12}},
                {"id": "ransomware", "name": "Ransomware em produção", "probability": 0.02, "impact": {"stability": -28, "revenue": -18, "reputation": -15}, "triggers": {"leak": 0.2}},
                {"id": "leak", "name": "Vazamento de dados", "probability": 0.01, "impact": {"reputation": -30, "revenue": -8}},
                {"id": "zeroday", "name": "Vulnerabilidade zero-day", "probability": 0.04, "impact": {"stability": -12}, "mitigation": 0.3},
            ],
            "failure_conditions": [{"variable": "stability", "op": "<", "value": 15}],
        },
    },
    {
        "key": "supply-chain", "area": "Logística", "name": "Falha na cadeia de suprimentos",
        "scenario": {
            "name": "Falha na cadeia de suprimentos", "horizon": 36,
            "variables": {"budget": 120, "stock": 75, "service_level": 85, "cost_efficiency": 60},
            "objective": {"stock": 1, "service_level": 1.5, "cost_efficiency": 1},
            "agents": [
                {"id": "buyer", "name": "Compras", "goal": "stock", "strategy": "balanced", "risk_appetite": 0.4, "count": 3},
                {"id": "ops", "name": "Operações", "goal": "service_level", "strategy": "defensive", "risk_appetite": 0.3, "count": 5},
            ],
            "events": [
                {"id": "port_strike", "name": "Greve portuária", "probability": 0.05, "impact": {"stock": -18, "service_level": -12}, "triggers": {"delays": 0.3}},
                {"id": "delays", "name": "Atrasos em cascata", "probability": 0.04, "impact": {"service_level": -10, "cost_efficiency": -8}},
                {"id": "supplier_down", "name": "Fornecedor-chave indisponível", "probability": 0.03, "impact": {"stock": -25, "cost_efficiency": -10}},
            ],
            "failure_conditions": [{"variable": "service_level", "op": "<", "value": 30}],
        },
    },
    {
        "key": "scaling", "area": "Tecnologia", "name": "Escalabilidade de sistema",
        "scenario": {
            "name": "Escalabilidade de sistema", "horizon": 30,
            "variables": {"budget": 150, "capacity": 70, "latency_health": 85, "team_morale": 75},
            "objective": {"capacity": 1, "latency_health": 1.5, "team_morale": 1},
            "drift": {"capacity": -0.8},
            "decisions": [{"id": "migrate", "name": "Migrar para microsserviços", "at_step": 4, "effects": {"capacity": 12, "team_morale": -10, "budget": -30}}],
            "agents": [
                {"id": "sre", "name": "SRE", "goal": "latency_health", "strategy": "defensive", "risk_appetite": 0.3, "count": 3},
                {"id": "product", "name": "Produto", "goal": "capacity", "strategy": "aggressive", "risk_appetite": 0.8, "count": 2},
            ],
            "events": [
                {"id": "traffic_spike", "name": "Pico de tráfego", "probability": 0.08, "impact": {"latency_health": -15, "capacity": -10}, "triggers": {"outage": 0.15}},
                {"id": "outage", "name": "Indisponibilidade parcial", "probability": 0.015, "impact": {"latency_health": -30, "team_morale": -10}},
            ],
            "failure_conditions": [{"variable": "latency_health", "op": "<", "value": 20}],
        },
    },
]


def get(key: str) -> dict:
    for t in TEMPLATES:
        if t["key"] == key:
            return t
    raise KeyError(key)
