import type { Report } from "@/lib/api";

const pct = (x: number) => `${(x * 100).toFixed(1).replace(".", ",")}%`;

export function Probabilities({ p }: { p: Report["monte_carlo"]["probabilities"] }) {
  const rows = [["Cenário otimista", p.optimistic, "var(--grass)"], ["Cenário realista", p.realistic, "var(--bell)"], ["Cenário pessimista", p.pessimistic, "var(--udder)"]] as const;
  return (
    <div className="card">
      <h2>Probabilidade dos cenários</h2>
      {rows.map(([label, v, color]) => (
        <div className="bar" key={label}>
          <span>{label}</span>
          <i style={{ width: `${Math.max(2, v * 100)}%`, background: color }} />
          <b>{pct(v)}</b>
        </div>
      ))}
    </div>
  );
}

export function Timeline({ data }: { data: Report["monte_carlo"]["timeline"] }) {
  const W = 300, H = 110;
  const lo = Math.min(...data.map((d) => d.p10)), hi = Math.max(...data.map((d) => d.p90));
  const x = (i: number) => (i / (data.length - 1)) * W;
  const y = (v: number) => H - ((v - lo) / (hi - lo || 1)) * (H - 8) - 4;
  const band = data.map((d, i) => `${x(i)},${y(d.p90)}`).concat([...data].reverse().map((d, i) => `${x(data.length - 1 - i)},${y(d.p10)}`)).join(" ");
  const line = data.map((d, i) => `${x(i)},${y(d.mean)}`).join(" ");
  return (
    <div className="card">
      <h2>Timeline · evolução esperada</h2>
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="Evolução da pontuação ao longo dos passos">
        <polygon points={band} fill="#7ddb8a" opacity=".18" />
        <polyline points={line} fill="none" stroke="#7ddb8a" strokeWidth="2" />
      </svg>
      <span className="muted">Faixa: percentis 10–90 das simulações</span>
    </div>
  );
}

export function Risks({ risks }: { risks: Report["monte_carlo"]["risks"] }) {
  return (
    <div className="card">
      <h2>Risk Intelligence</h2>
      {risks.map((r) => (
        <div className="risk" key={r.id}>
          <span>{r.name}</span>
          <span className={`lvl-${r.level}`}>{pct(r.frequency)} · {r.level}</span>
        </div>
      ))}
    </div>
  );
}

export function Analyst({ a }: { a: Report["analysis"] }) {
  return (
    <div className="card">
      <h2>AI Analyst</h2>
      <p style={{ margin: "0 0 8px" }}><b>{a.verdict}</b> <span className="muted">· confiança {a.confidence}</span></p>
      {a.recommendations.map((r) => <p className="muted" key={r} style={{ margin: "6px 0" }}>{r}</p>)}
    </div>
  );
}
