"""AI Analyst — interpreta resultados e recomenda estratégias.

Por padrão usa heurísticas determinísticas (sem dependências externas).
Se `ANTHROPIC_API_KEY` estiver definida e o pacote `anthropic` instalado,
o texto final pode ser refinado por um LLM (`SIMOO_LLM_MODEL`).
"""
from __future__ import annotations

import os
from typing import Any


def analyze(mc: dict[str, Any], comparison: dict[str, Any] | None = None) -> dict[str, Any]:
    fr, p = mc["failure_rate"], mc["probabilities"]
    risks = [r for r in mc["risks"] if r["frequency"] > 0]
    width = mc["ci95"][1] - mc["ci95"][0]
    confidence = "alta" if mc["runs"] >= 1000 and width < 1.5 else "média" if mc["runs"] >= 200 else "baixa"

    if fr >= 0.30:
        verdict = "Reavaliar antes de executar"
    elif fr >= 0.12:
        verdict = "Executar com plano de mitigação"
    else:
        verdict = "Executar com monitoramento"

    findings = [
        f"Em {mc['runs']:,} simulações, {p['optimistic']:.1%} terminaram otimistas, {p['realistic']:.1%} realistas e {p['pessimistic']:.1%} pessimistas.".replace(",", "."),
        f"Risco estimado de falha: {fr:.1%}. Pontuação média {mc['mean_score']:.1f} (IC95% {mc['ci95'][0]:.1f}–{mc['ci95'][1]:.1f}).",
    ]
    recs: list[str] = []
    for r in risks[:2]:
        findings.append(f"'{r['name']}' ocorre em {r['frequency']:.0%} das simulações e custa em média {abs(r['score_delta']):.1f} pontos quando acontece.")
        recs.append(f"Priorize a mitigação de '{r['name']}' (risco {r['level']}); teste o efeito com What If reduzindo sua probabilidade.")
    if fr >= 0.12:
        recs.append("Adicione agentes defensivos ou uma decisão antecipada de reforço; compare as alternativas em Scenario Comparison.")
    if comparison and comparison.get("best"):
        recs.append(f"Entre as alternativas comparadas, '{comparison['best']}' tem a melhor utilidade ajustada ao risco.")
    if not recs:
        recs.append("Nenhum risco dominante identificado; mantenha monitoramento e reexecute quando as premissas mudarem.")

    out = {"verdict": verdict, "confidence": confidence, "findings": findings, "recommendations": recs}
    out["markdown"] = _markdown(mc["scenario"], out)
    return _llm_refine(out)


def _markdown(name: str, a: dict[str, Any]) -> str:
    lines = [f"# Análise: {name}", "", f"**Veredito:** {a['verdict']} (confiança {a['confidence']})", "", "## Achados"]
    lines += [f"- {f}" for f in a["findings"]] + ["", "## Recomendações"] + [f"- {r}" for r in a["recommendations"]]
    return "\n".join(lines)


def _llm_refine(out: dict[str, Any]) -> dict[str, Any]:
    if not os.getenv("ANTHROPIC_API_KEY"):
        return out
    try:
        import anthropic

        client = anthropic.Anthropic()
        msg = client.messages.create(
            model=os.getenv("SIMOO_LLM_MODEL", "claude-sonnet-5-5"),
            max_tokens=700,
            messages=[{"role": "user", "content": "Reescreva esta análise de simulação em português claro para um gestor, sem inventar números:\n\n" + out["markdown"]}],
        )
        out["narrative"] = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    except Exception as exc:  # noqa: BLE001 - o analista nunca deve derrubar a API
        out["narrative_error"] = str(exc)
    return out
