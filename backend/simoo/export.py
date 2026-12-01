"""Export Center — JSON, CSV e PDF (gerador de PDF mínimo, sem dependências)."""
from __future__ import annotations

import csv
import io
import json
from typing import Any


def to_json(report: dict[str, Any]) -> bytes:
    return json.dumps(report, ensure_ascii=False, indent=2).encode()


def to_csv(report: dict[str, Any]) -> bytes:
    mc = report["monte_carlo"]
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["secao", "chave", "valor"])
    for k in ("runs", "mean_score", "std", "failure_rate"):
        w.writerow(["resumo", k, mc[k]])
    for k, v in mc["probabilities"].items():
        w.writerow(["probabilidade", k, v])
    for r in mc["risks"]:
        w.writerow(["risco", r["name"], r["expected_loss"]])
    w.writerow([])
    w.writerow(["step", "mean", "p10", "p90"])
    for s in mc["timeline"]:
        w.writerow([s["step"], s["mean"], s["p10"], s["p90"]])
    return buf.getvalue().encode()


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def to_pdf(report: dict[str, Any]) -> bytes:
    mc, an = report["monte_carlo"], report.get("analysis", {})
    lines = [f"SIMOO - Relatorio de simulacao: {mc['scenario']}", "Simulate. Predict. Decide.", ""]
    lines += [f"Simulacoes: {mc['runs']}   Risco de falha: {mc['failure_rate']:.1%}   Score medio: {mc['mean_score']:.1f}", ""]
    for k, v in mc["probabilities"].items():
        lines.append(f"  Cenario {k}: {v:.1%}")
    lines += ["", "Riscos principais:"] + [f"  - {r['name']}: freq {r['frequency']:.0%}, nivel {r['level']}" for r in mc["risks"][:6]]
    if an:
        lines += ["", f"Veredito: {an['verdict']} (confianca {an['confidence']})", "Recomendacoes:"] + [f"  - {r}" for r in an["recommendations"]]
    wrapped: list[str] = []
    for ln in lines:
        while len(ln) > 95:
            wrapped.append(ln[:95]); ln = "    " + ln[95:]
        wrapped.append(ln)
    pages = [wrapped[i:i + 48] for i in range(0, len(wrapped), 48)] or [[]]
    objs: list[bytes] = []
    n_pages = len(pages)
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(n_pages))
    objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objs.append(f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>".encode())
    font_id = 3 + 2 * n_pages
    for i, pg in enumerate(pages):
        body = "BT /F1 10 Tf 50 790 Td 15 TL\n" + "\n".join(f"({_esc(l)}) '" for l in pg) + "\nET"
        data = body.encode("cp1252", "replace")
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {4 + 2 * i} 0 R >>".encode())
        objs.append(b"<< /Length " + str(len(data)).encode() + b" >>\nstream\n" + data + b"\nendstream")
    objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    out = bytearray(b"%PDF-1.4\n")
    offs = []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for o in offs:
        out += f"{o:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
    return bytes(out)
