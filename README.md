<div align="center">

<img src="docs/assets/banner.png" alt="SIMOO — Simulate. Predict. Decide." width="100%">

**Plataforma open-source de simulação de cenários com agentes de IA.**
Teste decisões no mundo virtual antes de executá-las no mundo real.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-14-000000?logo=nextdotjs&logoColor=white)
![Rust](https://img.shields.io/badge/Rust-core-DEA584?logo=rust&logoColor=black)
![LangGraph](https://img.shields.io/badge/LangGraph-multi--agent-7DDB8A)
![License](https://img.shields.io/badge/license-MIT-FFC857)

</div>

---

## O que é o SIMOO?

**SIMOO** significa **S**imulation **I**ntelligence & **M**ulti-Agent **O**utcome **O**rchestration — e sim, o trocadilho com o mugido é proposital 🐮.

Empresas, desenvolvedores e gestores tomam decisões sem conhecer impactos, riscos e consequências de longo prazo. O SIMOO cria ambientes virtuais onde agentes independentes interagem, eventos de risco disparam em cascata e o resultado é projetado milhares de vezes, com base nos dados e nas condições que você define.

<div align="center">
<img src="docs/assets/studio-live.gif" alt="Simulation Studio em execução" width="92%">
</div>

## Funcionalidades

| Módulo | O que faz |
|---|---|
| **Simulation Engine** | Motor passo a passo, determinístico por semente, para cenários personalizáveis em JSON. |
| **Multi-Agent System** | Agentes com objetivo, apetite a risco e estratégia (`aggressive`, `balanced`, `defensive`). |
| **What If** | Altere qualquer parâmetro (`events.ransomware.probability`) e veja o delta contra o cenário-base. |
| **Risk Intelligence** | Frequência, aumento de falhas e perda esperada de cada evento, classificados em alto/médio/baixo. |
| **Scenario Builder** | Editor visual com nós e conexões (React Flow); conexões definem cascatas de eventos. |
| **Timeline** | Log completo de decisões, ações dos agentes e eventos, mais a faixa de evolução esperada. |
| **Monte Carlo** | Milhares de execuções com percentis, histograma, intervalo de confiança e probabilidades. |
| **Scenario Comparison** | Ranking de decisões por utilidade ajustada ao risco. |
| **AI Analyst** | Interpreta os resultados e recomenda estratégias; pode usar um LLM para o texto final. |
| **Export Center** | Relatórios em **PDF**, **CSV** e **JSON**. |

## Veja em ação

### Scenario Builder
Conecte agentes, eventos e resultados. Cada seta entre eventos é uma probabilidade de cascata.

<img src="docs/assets/scenario-builder.png" alt="Scenario Builder" width="100%">

### Monte Carlo
<div align="center"><img src="docs/assets/monte-carlo.gif" alt="Monte Carlo em execução" width="92%"></div>

<img src="docs/assets/monte-carlo.png" alt="Distribuição Monte Carlo" width="100%">

### Scenario Comparison
Mesma semente, três decisões. Quem vence? A utilidade penaliza risco de falha e variabilidade.

<img src="docs/assets/scenario-comparison.png" alt="Comparação de cenários" width="100%">

### AI Analyst + Export Center
<img src="docs/assets/ai-analyst.png" alt="AI Analyst e exportação" width="100%">

> Os prints e GIFs são gerados por `tools/make_assets.py` com resultados reais do motor sobre o template de ransomware. Os números do cabeçalho do Studio (32 agentes, 18,4% de risco) são conceituais.

## Aplicações práticas

| Área | Simulação |
|---|---|
| Cibersegurança | Incidentes e estratégias de defesa |
| Economia | Crises e mudanças de mercado |
| Logística | Falhas em cadeias de suprimentos |
| Tecnologia | Escalabilidade de sistemas |
| Urbanismo | Mobilidade e crescimento urbano |
| Empresas | Decisões operacionais e estratégicas |
| Jogos | Comportamento de sociedades virtuais |

Templates prontos em `backend/simoo/templates.py`: **ransomware**, **cadeia de suprimentos** e **escalabilidade de sistema**.

## Arquitetura

```mermaid
flowchart LR
    UI["Next.js + React Flow<br/>Simulation Studio"] -->|REST| API["FastAPI"]
    API --> G["LangGraph<br/>simulate → analyst"]
    G --> E["Simulation Engine<br/>(Python)"]
    E --> A["Multi-Agent System"]
    E --> MC["Monte Carlo · Risk · What If"]
    MC -. kernel opcional .-> R["simoo-core<br/>(Rust)"]
    G --> AN["AI Analyst"]
    API --> Q[("Redis<br/>jobs e relatórios")]
    API --> X["Export Center<br/>PDF · CSV · JSON"]
    DB[("PostgreSQL<br/>esquema em db/")]
```

| Tecnologia | Finalidade |
|---|---|
| Python | Motor de simulação |
| Rust | Kernel Monte Carlo de alto desempenho |
| FastAPI | Backend |
| Next.js | Interface |
| React Flow | Editor visual de cenários |
| PostgreSQL | Persistência de dados |
| Redis | Filas e armazenamento de jobs |
| LangGraph | Orquestração multiagentes |
| Docker | Infraestrutura |

## Como um cenário funciona

```json
{
  "name": "Incidente de ransomware",
  "horizon": 24,
  "variables": {"budget": 100, "stability": 80, "reputation": 70},
  "agents": [
    {"id": "soc", "name": "Time de SOC", "goal": "stability", "strategy": "defensive", "count": 4}
  ],
  "events": [
    {"id": "phishing", "name": "Phishing", "probability": 0.10,
     "impact": {"stability": -6}, "triggers": {"ransomware": 0.12}},
    {"id": "ransomware", "name": "Ransomware", "probability": 0.02,
     "impact": {"stability": -28}}
  ],
  "failure_conditions": [{"variable": "stability", "op": "<", "value": 15}]
}
```

A cada passo os agentes investem ou reforçam defesas, os eventos disparam (reduzidos pela proteção acumulada) e podem acionar outros eventos no passo seguinte. Cada execução termina como **otimista**, **realista** ou **pessimista**; o Monte Carlo agrega milhares delas.

## Começando

```bash
docker compose up --build
```

- Studio: <http://localhost:3000>
- API e documentação interativa: <http://localhost:8000/docs>

Só o motor, sem Docker:

```bash
cd backend
pip install -r requirements.txt
python -m uvicorn simoo.api:app --reload
```

```bash
curl -X POST localhost:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d @examples/ransomware.json
```

### Endpoints

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/api/simulate` | Uma execução com Timeline completa |
| `POST` | `/api/montecarlo` | Simulação probabilística em larga escala |
| `POST` | `/api/whatif` | Hipótese alternativa vs. cenário-base |
| `POST` | `/api/compare` | Comparação de decisões |
| `POST` | `/api/analyze` | Pipeline: Monte Carlo + Risk + AI Analyst |
| `POST` / `GET` | `/api/jobs` | Simulações grandes em segundo plano |
| `GET` | `/api/export/{id}.{pdf,csv,json}` | Export Center |
| `GET` | `/api/templates` | Cenários prontos |

### AI Analyst com LLM (opcional)

Defina `ANTHROPIC_API_KEY` (e, se quiser, `SIMOO_LLM_MODEL`) para que o analista reescreva o relatório em linguagem de gestão. Sem a chave, as heurísticas determinísticas continuam funcionando.

### Kernel Rust (opcional)

```bash
cd core-rs && cargo build --release
```

Com `simoo-core` no `PATH`, `simoo.fastpath.quick_estimate` usa o kernel; caso contrário, cai para a implementação Python equivalente.

## Estrutura

```
simoo/
├── backend/         # FastAPI + motor (engine, analysis, analyst, export, graph)
├── frontend/        # Next.js + React Flow
├── core-rs/         # kernel Monte Carlo em Rust
├── db/              # esquema PostgreSQL
├── examples/        # cenários de exemplo
├── docs/assets/     # logo, banner, prints e GIFs
└── tools/           # gerador dos assets do README
```

## Roadmap

- [x] Simulation Engine, Multi-Agent System, Monte Carlo, Risk Intelligence, What If, Comparison
- [x] AI Analyst (heurístico + LLM opcional) e Export Center
- [x] Scenario Builder (visualização do grafo)
- [ ] Edição do grafo no Studio (arrastar, criar e conectar nós)
- [ ] Persistência de cenários e execuções no PostgreSQL
- [ ] Agentes com LLM dentro do laço de simulação (via LangGraph)
- [ ] Integração do kernel Rust ao motor completo
- [ ] Filas distribuídas de workers com Redis

## Contribuindo

Issues e pull requests são bem-vindos. Rode os testes com `cd backend && python -m pytest`.

## Licença

[MIT](LICENSE) · *Simulate. Predict. Decide.* 🐮
