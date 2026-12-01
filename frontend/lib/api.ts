export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type Risk = { id: string; name: string; frequency: number; expected_loss: number; level: "high" | "medium" | "low" };
export type Report = {
  monte_carlo: {
    runs: number; failure_rate: number; mean_score: number;
    probabilities: { optimistic: number; realistic: number; pessimistic: number };
    histogram: { min: number; max: number; bins: number[] };
    timeline: { step: number; mean: number; p10: number; p90: number }[];
    risks: Risk[];
  };
  analysis: { verdict: string; confidence: string; findings: string[]; recommendations: string[] };
};
export type Template = { key: string; area: string; name: string; scenario: Record<string, any> };

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API}${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail ?? res.statusText);
  return res.json();
}

export const getTemplates = async (): Promise<Template[]> => (await fetch(`${API}/api/templates`)).json();
export const analyze = (scenario: unknown, runs = 1024) => post<Report & { report_id: string }>("/api/analyze", { scenario, runs });
export const exportUrl = (id: string, fmt: "pdf" | "csv" | "json") => `${API}/api/export/${id}.${fmt}`;
