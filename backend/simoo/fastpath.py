"""Ponte opcional para o kernel Rust (`core-rs`) de alto desempenho.

O kernel estima a distribuição de score para o modelo simplificado de eventos
independentes (sem agentes). Se o binário `simoo-core` não estiver no PATH,
usa a implementação Python equivalente.
"""
from __future__ import annotations

import random
import shutil
import subprocess
from typing import Any


def kernel_available() -> bool:
    return shutil.which("simoo-core") is not None


def quick_estimate(events: list[dict[str, Any]], horizon: int, runs: int = 100_000, seed: int = 1) -> dict[str, float]:
    """Retorna {mean_loss, p95_loss, ruin_rate} para perdas por eventos independentes."""
    if kernel_available():
        payload = f"{runs} {seed} {horizon} {len(events)}\n" + "".join(f"{e['probability']} {e['loss']}\n" for e in events)
        out = subprocess.run(["simoo-core"], input=payload, capture_output=True, text=True, check=True, timeout=120).stdout.split()
        return {"mean_loss": float(out[0]), "p95_loss": float(out[1]), "ruin_rate": float(out[2]), "engine": "rust"}
    rng = random.Random(seed)
    losses = []
    for _ in range(runs):
        total = 0.0
        for _ in range(horizon):
            for e in events:
                if rng.random() < e["probability"]:
                    total += e["loss"]
        losses.append(total)
    losses.sort()
    return {"mean_loss": sum(losses) / runs, "p95_loss": losses[int(0.95 * (runs - 1))], "ruin_rate": sum(l >= 100 for l in losses) / runs, "engine": "python"}
