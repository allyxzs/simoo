"""Gera banner, prints e GIFs do README a partir de dados reais do motor SIMOO.

Uso: python tools/make_assets.py   (requer Pillow; logo.png em docs/assets)
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
from simoo.analysis import compare, monte_carlo  # noqa: E402
from simoo.analyst import analyze  # noqa: E402
from simoo.engine import normalize, simulate  # noqa: E402
from simoo.templates import TEMPLATES  # noqa: E402

OUT = os.path.join(ROOT, "docs", "assets")
S = 2
W, H = 1600, 900
NIGHT, PANEL, LINE, MILK, MUTED = "#0f1b2d", "#162640", "#26395a", "#f2f5f7", "#8fa3c0"
GRASS, BELL, UDDER = "#7ddb8a", "#ffc857", "#ff8fa3"
FD = "/usr/share/fonts/opentype/inter/"
_f = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _f:
        _f[k] = ImageFont.truetype(FD + ("Inter-Bold.otf" if bold else "Inter-Regular.otf"), int(size * S))
    return _f[k]


LOGO = Image.open(os.path.join(OUT, "logo.png")).convert("RGBA")


class Cv:
    def __init__(self, w=W, h=H, bg=NIGHT):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w * S, h * S), bg)
        self.d = ImageDraw.Draw(self.im)

    def rr(self, b, r=14, fill=PANEL, line=LINE, wd=1):
        self.d.rounded_rectangle([v * S for v in b], r * S, fill=fill, outline=line, width=wd * S if line else 0)

    def t(self, xy, s, size=16, fill=MILK, bold=False, anchor="la"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, bold), fill=fill, anchor=anchor)

    def ln(self, pts, fill=LINE, wd=2):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(wd * S), joint="curve")

    def circ(self, c, r, fill, line=None, wd=2):
        x, y = c
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill, outline=line, width=wd * S)

    def poly(self, pts, fill):
        ov = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).polygon([(x * S, y * S) for x, y in pts], fill=fill)
        self.im.paste(ov, (0, 0), ov)
        self.d = ImageDraw.Draw(self.im)

    def logo(self, x, y, h):
        lg = LOGO.resize((int(h * LOGO.width / LOGO.height * S), int(h * S)), Image.LANCZOS)
        self.im.paste(lg, (int(x * S), int(y * S)), lg)

    def out(self, w=None):
        w = w or self.w
        return self.im.resize((w, int(self.h * w / self.w)), Image.LANCZOS)


def pct(x):
    return f"{x * 100:.1f}".replace(".", ",") + "%"


def bez(p0, p3, n=24):
    dx = max(60, abs(p3[0] - p0[0]) * 0.5)
    p1, p2 = (p0[0] + dx, p0[1]), (p3[0] - dx, p3[1])
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append(tuple((1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b + 3 * (1 - u) * u ** 2 * c + u ** 3 * e for a, b, c, e in zip(p0, p1, p2, p3)))
    return pts


# ---------- dados reais ----------
SC = TEMPLATES[0]["scenario"]
MC = monte_carlo(SC, 1024, 42)
NSC = normalize(SC)
SCORES = [simulate(NSC, 42 + i)["score"] for i in range(1024)]
AN = analyze(MC)

NODES = {  # id: (label, kind, x, y)  — coordenadas dentro do canvas
    "soc": ("Time de SOC", "agent", 30, 40), "cto": ("CTO", "agent", 30, 170), "att": ("Atacante externo", "agent", 30, 300),
    "phishing": ("Campanha de phishing", "event", 290, 60), "zeroday": ("Zero-day", "event", 290, 230),
    "ransom": ("Ransomware em produção", "event", 540, 110), "leak": ("Vazamento de dados", "event", 540, 280),
    "opt": ("Cenário otimista", "out", 800, 60), "real": ("Cenário realista", "out", 800, 200), "pess": ("Cenário pessimista", "out", 800, 340),
}
EDGES = [("att", "phishing", ""), ("soc", "zeroday", ""), ("phishing", "ransom", "12%"), ("ransom", "leak", "20%"),
         ("cto", "phishing", ""), ("zeroday", "ransom", ""), ("ransom", "pess", ""), ("leak", "pess", ""), ("soc", "opt", ""), ("cto", "real", "")]
KC = {"agent": GRASS, "event": UDDER, "out": BELL}
NW, NH = 172, 46


def canvas_graph(c, box, t, pulse=True, sel=None):
    x0, y0, x1, y1 = box
    c.rr(box, 18)
    for gx in range(int(x0) + 20, int(x1), 26):
        for gy in range(int(y0) + 20, int(y1), 26):
            c.circ((gx, gy), 1, LINE)
    pos = {k: (x0 + 20 + v[2], y0 + 26 + v[3]) for k, v in NODES.items()}
    for i, (a, b, lab) in enumerate(EDGES):
        p0, p3 = (pos[a][0] + NW, pos[a][1] + NH / 2), (pos[b][0], pos[b][1] + NH / 2)
        pts = bez(p0, p3)
        c.ln(pts, "#4a3a58" if NODES[b][1] != "out" else "#3d4d3f", 2)
        if lab:
            m = pts[len(pts) // 2]
            c.rr((m[0] - 22, m[1] - 11, m[0] + 22, m[1] + 11), 8, NIGHT, UDDER)
            c.t(m, lab, 12, MILK, anchor="mm")
        if pulse:
            q = pts[int(((t * 2 + i * 0.17) % 1) * (len(pts) - 1))]
            c.circ(q, 5, BELL)
    for k, (lab, kind, _, _) in NODES.items():
        x, y = pos[k]
        glow = 3 if k == sel else 2
        c.rr((x, y, x + NW, y + NH), 12, NIGHT, KC[kind], glow)
        c.circ((x + 16, y + NH / 2), 5, KC[kind])
        c.t((x + 30, y + NH / 2), lab, 13, MILK, anchor="lm")


def header(c, running=True, t=0):
    c.logo(40, 20, 56)
    c.t((108, 28), "SIMOO.", 26, MILK, True)
    c.t((108, 62), "SIMULATION STUDIO", 12, MUTED)
    on = (math.sin(t * 6.28 * 3) > -0.3) if running else True
    c.circ((1470, 52), 6, GRASS if on else "#3f6b48")
    c.t((1488, 52), "Running" if running else "Pronto", 15, GRASS, anchor="lm")


def stats(c, y, t):
    k = min(1, t * 1.4)
    items = [(f"{int(1024 * k):,}".replace(",", "."), "Simulações"), (str(int(32 * k)), "Agentes"), (pct(0.184 * k), "Risco estimado")]
    for i, (v, l) in enumerate(items):
        x = 40 + i * 513.5
        c.rr((x, y, x + 493, y + 82), 14)
        c.t((x + 20, y + 14), v, 30, MILK, True)
        c.t((x + 20, y + 54), l, 13, MUTED)


def probs(c, box, t):
    x0, y0, x1, y1 = box
    c.rr(box)
    c.t((x0 + 18, y0 + 16), "Probabilidade dos cenários", 15, MILK, True)
    k = 1 - (1 - min(1, t * 1.5)) ** 3
    for i, (lab, v, col) in enumerate([("Cenário otimista", .32, GRASS), ("Cenário realista", .496, BELL), ("Cenário pessimista", .184, UDDER)]):
        y = y0 + 58 + i * 44
        c.t((x0 + 18, y), lab, 13, MILK)
        c.t((x1 - 18, y), pct(v * k), 13, MILK, True, "ra")
        c.rr((x0 + 18, y + 20, x1 - 18, y + 28), 4, NIGHT, None)
        c.rr((x0 + 18, y + 20, x0 + 18 + max(8, (x1 - x0 - 36) * v * k * 1.6), y + 28), 4, col, None)


def timeline(c, box, t):
    x0, y0, x1, y1 = box
    c.rr(box)
    c.t((x0 + 18, y0 + 16), "Timeline · evolução esperada", 15, MILK, True)
    tl = MC["timeline"]
    lo, hi = min(d["p10"] for d in tl), max(d["p90"] for d in tl)
    n = max(2, int(len(tl) * min(1, t * 1.3 + .05)))
    tl = tl[:n]
    gx0, gx1, gy0, gy1 = x0 + 18, x1 - 18, y0 + 52, y1 - 34
    X = lambda i: gx0 + i / (len(MC["timeline"]) - 1) * (gx1 - gx0)
    Y = lambda v: gy1 - (v - lo) / (hi - lo or 1) * (gy1 - gy0)
    c.poly([(X(i), Y(d["p90"])) for i, d in enumerate(tl)] + [(X(i), Y(d["p10"])) for i, d in reversed(list(enumerate(tl)))], (125, 219, 138, 60))
    c.ln([(X(i), Y(d["mean"])) for i, d in enumerate(tl)], GRASS, 3)
    c.t((x0 + 18, y1 - 24), "Faixa: percentis 10–90 · linha: média", 11, MUTED)


def risks(c, box):
    x0, y0, x1, y1 = box
    c.rr(box)
    c.t((x0 + 18, y0 + 16), "Risk Intelligence", 15, MILK, True)
    col = {"high": UDDER, "medium": BELL, "low": GRASS}
    for i, r in enumerate(MC["risks"][:4]):
        y = y0 + 52 + i * 38
        c.t((x0 + 18, y), r["name"], 13, MILK)
        c.t((x1 - 18, y), f"{pct(r['frequency'])} · {r['level']}", 13, col[r["level"]], anchor="ra")
        c.ln([(x0 + 18, y + 27), (x1 - 18, y + 27)], LINE, 1)


def studio(t, running=True):
    c = Cv()
    header(c, running, t)
    stats(c, 104, t)
    c.t((60, 214), "Scenario Network", 13, MUTED)
    c.rr((920, 210, 1040, 232), 10, "#1d3a2c", GRASS)
    c.t((980, 221), "LIVE ENGINE", 11, GRASS, True, "mm")
    canvas_graph(c, (40, 240, 1060, 860), t, running)
    probs(c, (1080, 208, 1560, 400), t)
    timeline(c, (1080, 416, 1560, 628), t)
    risks(c, (1080, 644, 1560, 860))
    c.t((800, 884), "SIMOO ENGINE v1.0 · Interface conceitual com dados fictícios", 12, MUTED, anchor="mm")
    return c


def save(c, name, w=1600):
    c.out(w).save(os.path.join(OUT, name), optimize=True)


# ---------- banner ----------
b = Cv(1600, 460)
b.logo(110, 50, 340)
b.t((520, 120), "SIMOO.", 120, MILK, True)
b.t((526, 270), "Simulate. Predict. Decide.", 44, GRASS, True)
b.t((526, 340), "Simulation Intelligence & Multi-Agent Outcome Orchestration", 24, MUTED)
for i, col in enumerate([GRASS, UDDER, BELL]):
    b.circ((1420 + i * 46, 110), 10, col)
b.ln([(1420, 110), (1466, 110), (1512, 110)], MUTED, 2)
for i, col in enumerate([GRASS, UDDER, BELL]):
    b.circ((1420 + i * 46, 110), 10, col, NIGHT, 3)
save(b, "banner.png")

# ---------- screenshots ----------
save(studio(1.0, False), "studio.png")

c = Cv(); header(c, False)
c.t((40, 112), "Scenario Builder", 20, MILK, True)
c.t((40, 142), "Arraste agentes, eventos e decisões; conecte nós para criar cascatas de causa e efeito.", 13, MUTED)
canvas_graph(c, (40, 180, 1180, 860), 0.2, True, "ransom")
c.rr((1200, 180, 1560, 440))
c.t((1220, 196), "Nós", 15, MILK, True)
for i, (lab, k) in enumerate([("Agente", "agent"), ("Evento", "event"), ("Decisão", "out"), ("Resultado", "out")]):
    y = 236 + i * 48
    c.rr((1220, y, 1540, y + 38), 10, NIGHT, KC[k], 2); c.circ((1238, y + 19), 5, KC[k]); c.t((1256, y + 19), lab, 13, MILK, anchor="lm")
c.rr((1200, 456, 1560, 860))
c.t((1220, 472), "Ransomware em produção", 15, MILK, True)
for i, (l, v) in enumerate([("Probabilidade por passo", "2,0%"), ("Impacto · estabilidade", "−28"), ("Impacto · receita", "−18"), ("Mitigação por defesa", "60%"), ("Dispara · Vazamento de dados", "20%")]):
    y = 516 + i * 56
    c.t((1220, y), l, 12, MUTED); c.rr((1220, y + 20, 1540, y + 46), 8, NIGHT, LINE); c.t((1232, y + 33), v, 13, MILK, anchor="lm")
save(c, "scenario-builder.png")

c = Cv(); header(c, False)
c.t((40, 112), "Monte Carlo · 1.024 simulações", 20, MILK, True)
c.t((40, 142), "Distribuição da pontuação final do cenário “Incidente de ransomware”.", 13, MUTED)
c.rr((40, 180, 1060, 860))
hist = MC["histogram"]["bins"]; mx = max(hist)
bw = (1020 - 80) / len(hist)
for i, v in enumerate(hist):
    hgt = v / mx * 540
    x = 70 + i * bw
    col = UDDER if i < 3 else GRASS if i > 12 else BELL
    c.rr((x + 2, 820 - hgt, x + bw - 2, 820), 4, col, None)
c.ln([(60, 822), (1040, 822)], LINE, 2)
c.t((70, 836), f"{MC['histogram']['min']:.0f}", 12, MUTED); c.t((1040, 836), f"{MC['histogram']['max']:.0f}", 12, MUTED, anchor="ra")
probs(c, (1080, 180, 1560, 372), 1)
P = MC["percentiles"]
c.rr((1080, 388, 1560, 640)); c.t((1098, 404), "Percentis da pontuação", 15, MILK, True)
for i, (k, v) in enumerate(P.items()):
    c.t((1098, 446 + i * 36), k.upper(), 13, MUTED); c.t((1542, 446 + i * 36), f"{v:.1f}", 15, MILK, True, "ra")
c.rr((1080, 656, 1560, 860)); c.t((1098, 672), "Risco estimado de falha", 15, MILK, True)
c.t((1098, 716), pct(MC["failure_rate"]), 54, UDDER, True)
c.t((1098, 800), f"IC95% da média: {MC['ci95'][0]:.1f} – {MC['ci95'][1]:.1f}", 13, MUTED)
save(c, "monte-carlo.png")

opts = []
for name, f in [("Status quo", 1.0), ("Reforçar SOC", 0.5), ("Cortar orçamento", 1.7)]:
    sc = {**SC, "events": [{**e, "probability": min(1, e["probability"] * f)} for e in SC["events"]]}
    opts.append({"name": name, "scenario": sc})
CMP = compare(opts, 600, 42)
c = Cv(); header(c, False)
c.t((40, 112), "Scenario Comparison", 20, MILK, True)
c.t((40, 142), "Três decisões, mesma semente: a utilidade penaliza risco de falha e variabilidade.", 13, MUTED)
for i, r in enumerate(CMP["ranking"]):
    x = 40 + i * 510
    best = i == 0
    c.rr((x, 180, x + 490, 560), 16, PANEL, GRASS if best else LINE, 2 if best else 1)
    c.t((x + 24, 200), r["name"], 22, MILK, True)
    if best:
        c.rr((x + 340, 200, x + 466, 228), 12, "#1d3a2c", GRASS); c.t((x + 403, 214), "Recomendado", 12, GRASS, True, "mm")
    c.t((x + 24, 256), "Utilidade ajustada ao risco", 12, MUTED); c.t((x + 24, 276), f"{r['utility']:.1f}", 40, MILK, True)
    for j, (lab, v, col) in enumerate([("Otimista", r["probabilities"]["optimistic"], GRASS), ("Realista", r["probabilities"]["realistic"], BELL), ("Pessimista", r["probabilities"]["pessimistic"], UDDER)]):
        y = 350 + j * 52
        c.t((x + 24, y), lab, 13, MILK); c.t((x + 466, y), pct(v), 13, MILK, True, "ra")
        c.rr((x + 24, y + 22, x + 466, y + 30), 4, NIGHT, None); c.rr((x + 24, y + 22, x + 24 + max(8, 442 * v), y + 30), 4, col, None)
    c.t((x + 24, 520), f"Risco de falha {pct(r['failure_rate'])}", 14, UDDER, True)
c.rr((40, 580, 1550, 720)); c.t((64, 600), "Como ler", 15, MILK, True)
c.t((64, 636), "utilidade = pontuação média − 40 × risco de falha − 0,25 × desvio-padrão", 14, MUTED)
c.t((64, 672), f"Melhor opção em {CMP['runs']} simulações por alternativa: {CMP['best']}.", 14, MILK)
save(c, "scenario-comparison.png")

c = Cv(); header(c, False)
c.t((40, 112), "AI Analyst", 20, MILK, True)
c.rr((40, 160, 1040, 860)); c.t((72, 184), AN["verdict"], 30, GRASS if "monitoramento" in AN["verdict"] else BELL, True)
c.t((72, 232), f"Confiança {AN['confidence']}", 14, MUTED)
y = 280
c.t((72, y), "Achados", 16, MILK, True); y += 36
for f in AN["findings"]:
    words, line = f.split(), ""
    for w in words:
        if len(line + w) > 98:
            c.t((72, y), line, 14, MILK); y += 24; line = ""
        line += w + " "
    c.t((72, y), line, 14, MILK); y += 34
y += 10; c.t((72, y), "Recomendações", 16, MILK, True); y += 36
for f in AN["recommendations"]:
    words, line = f.split(), ""
    for w in words:
        if len(line + w) > 98:
            c.t((72, y), line, 14, MILK); y += 24; line = ""
        line += w + " "
    c.t((72, y), line, 14, MILK); y += 34
c.rr((1060, 160, 1560, 420)); c.t((1084, 180), "Export Center", 16, MILK, True)
for i, (f, d) in enumerate([("PDF", "Relatório para diretoria"), ("CSV", "Dados para planilhas"), ("JSON", "Integração e automação")]):
    yy = 224 + i * 62
    c.rr((1084, yy, 1536, yy + 50), 12, NIGHT, LINE); c.rr((1096, yy + 10, 1148, yy + 40), 8, GRASS, None)
    c.t((1122, yy + 25), f, 13, "#0b2515", True, "mm"); c.t((1166, yy + 25), d, 13, MILK, anchor="lm")
save(c, "ai-analyst.png")

# ---------- GIFs ----------
def gif(frames, name, ms):
    q = [f.out(960).quantize(128, dither=Image.NONE) for f in frames]
    q[0].save(os.path.join(OUT, name), save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True, disposal=2)

gif([studio(i / 29) for i in range(30)], "studio-live.gif", 90)

frames = []
lo, hi = MC["histogram"]["min"], MC["histogram"]["max"]
for k in range(28):
    n = max(8, int(1024 * ((k + 1) / 28) ** 1.6))
    bins = [0] * 20
    for s in SCORES[:n]:
        bins[min(19, int((s - lo) / ((hi - lo) / 20 or 1)))] += 1
    c = Cv(1600, 700); c.logo(40, 16, 48); c.t((104, 26), "Monte Carlo", 24, MILK, True)
    c.t((1560, 36), f"{n:,}".replace(",", ".") + " simulações", 22, GRASS, True, "ra")
    c.rr((40, 110, 1560, 660)); mxb = max(hist)
    for i, v in enumerate(bins):
        h_ = v / mxb * 470; x = 70 + i * (1460 / 20)
        c.rr((x + 3, 630 - h_, x + 1460 / 20 - 3, 630), 5, UDDER if i < 3 else GRASS if i > 12 else BELL, None)
    c.ln([(60, 632), (1540, 632)], LINE, 2)
    frames.append(c)
gif(frames, "monte-carlo.gif", 110)
print("ok", os.listdir(OUT))
