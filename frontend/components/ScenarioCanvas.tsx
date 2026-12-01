"use client";
import { useMemo } from "react";
import ReactFlow, { Background, Controls, MarkerType, type Edge, type Node } from "reactflow";

const COLORS: Record<string, string> = { agent: "#7ddb8a", event: "#ff8fa3", decision: "#ffc857" };

/** Converte um cenário SIMOO em nós (agentes, decisões, eventos) e conexões (`triggers`). */
export function toGraph(sc: Record<string, any>): { nodes: Node[]; edges: Edge[] } {
  const nodes: Node[] = [];
  const edges: Edge[] = [];
  const mk = (id: string, label: string, kind: string, x: number, y: number) =>
    nodes.push({
      id, position: { x, y }, data: { label },
      style: { background: "#0f1b2d", color: "#f2f5f7", border: `2px solid ${COLORS[kind]}`, borderRadius: 12, padding: 8, fontSize: 12, width: 170 },
    });
  (sc.agents ?? []).forEach((a: any, i: number) => mk(`a:${a.id}`, `🐮 ${a.name}`, "agent", 20, 30 + i * 90));
  (sc.decisions ?? []).forEach((d: any, i: number) => mk(`d:${d.id}`, `◆ ${d.name}`, "decision", 300, 330 + i * 80));
  (sc.events ?? []).forEach((e: any, i: number) => {
    mk(`e:${e.id}`, `⚡ ${e.name}`, "event", 300 + (i % 2) * 230, 30 + Math.floor(i / 2) * 110);
    (sc.agents ?? []).slice(0, 1).forEach((a: any) => i === 0 && edges.push({ id: `x${a.id}${e.id}`, source: `a:${a.id}`, target: `e:${e.id}`, animated: true }));
    Object.entries(e.triggers ?? {}).forEach(([t, p]) =>
      edges.push({ id: `${e.id}>${t}`, source: `e:${e.id}`, target: `e:${t}`, label: `${Math.round(Number(p) * 100)}%`, animated: true,
        markerEnd: { type: MarkerType.ArrowClosed }, style: { stroke: "#ff8fa3" }, labelStyle: { fill: "#f2f5f7", fontSize: 11 } }));
  });
  return { nodes, edges };
}

export default function ScenarioCanvas({ scenario }: { scenario: Record<string, any> }) {
  const { nodes, edges } = useMemo(() => toGraph(scenario), [scenario]);
  return (
    <ReactFlow nodes={nodes} edges={edges} fitView proOptions={{ hideAttribution: true }}>
      <Background color="#26395a" gap={22} />
      <Controls showInteractive={false} />
    </ReactFlow>
  );
}
