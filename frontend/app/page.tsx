"use client";
import dynamic from "next/dynamic";
import { useCallback, useEffect, useState } from "react";
import { Analyst, Probabilities, Risks, Timeline } from "@/components/Panels";
import { analyze, exportUrl, getTemplates, type Report, type Template } from "@/lib/api";

const ScenarioCanvas = dynamic(() => import("@/components/ScenarioCanvas"), { ssr: false });

export default function Studio() {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [key, setKey] = useState("");
  const [report, setReport] = useState<(Report & { report_id: string }) | null>(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getTemplates().then((t) => { setTemplates(t); setKey(t[0]?.key ?? ""); })
      .catch(() => setError("Não foi possível conectar à API do SIMOO. Verifique se o backend está em execução."));
  }, []);

  const scenario = templates.find((t) => t.key === key)?.scenario;
  const run = useCallback(async () => {
    if (!scenario) return;
    setRunning(true); setError("");
    try { setReport(await analyze(scenario, 1024)); } catch (e) { setError((e as Error).message); }
    setRunning(false);
  }, [scenario]);

  useEffect(() => { if (scenario) run(); }, [scenario, run]);
  const mc = report?.monte_carlo;

  return (
    <main className="shell">
      <header className="top">
        <h1>SIMOO.</h1>
        <span className="muted">Simulation Studio</span>
        <div className="actions" style={{ marginLeft: 24 }}>
          <select aria-label="Cenário" value={key} onChange={(e) => setKey(e.target.value)}>
            {templates.map((t) => <option key={t.key} value={t.key}>{t.area} — {t.name}</option>)}
          </select>
          <button className="btn" onClick={run} disabled={running || !scenario}>{running ? "Simulando…" : "Rodar simulação"}</button>
        </div>
        <span className="status"><i className="dot" />{running ? "Running" : "Pronto"}</span>
      </header>

      <section className="stats" aria-label="Resumo">
        <div className="stat"><b>{mc ? mc.runs.toLocaleString("pt-BR") : "–"}</b><span>Simulações</span></div>
        <div className="stat"><b>{scenario?.agents?.length ?? "–"}</b><span>Agentes</span></div>
        <div className="stat"><b>{mc ? `${(mc.failure_rate * 100).toFixed(1).replace(".", ",")}%` : "–"}</b><span>Risco estimado</span></div>
      </section>

      <section className="canvas" aria-label="Scenario Network">{scenario && <ScenarioCanvas scenario={scenario} />}</section>

      <aside className="side">
        {error && <div className="card" role="alert">{error}</div>}
        {mc && report && (<>
          <Probabilities p={mc.probabilities} />
          <Timeline data={mc.timeline} />
          <Risks risks={mc.risks} />
          <Analyst a={report.analysis} />
          <div className="card actions">
            {(["pdf", "csv", "json"] as const).map((f) => (
              <a key={f} className="btn ghost" href={exportUrl(report.report_id, f)}>Exportar {f.toUpperCase()}</a>
            ))}
          </div>
        </>)}
      </aside>
    </main>
  );
}
