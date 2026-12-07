"""Verificações digitais do RF27 V3. Correr depois de gerar_rf27.py.

Não substitui imprimir e montar: só garante que o modelo é coerente com as medidas
que estão em parametros_rf27.json (muitas delas PROVISORIAS).
Escreve ../Exportacoes/verificacao.json e imprime um resumo.
"""
from pathlib import Path
import json
import math
import itertools
import gerar_rf27 as G

G.construir()
TODOS = {}
for grupo, d in (("IMPRIMIR_ESTRUTURA", G.IMPRIMIR), ("IMPRIMIR_RODAS", G.RODAS), ("REFERENCIAS_NAO_IMPRIMIR", G.REFS)):
    for n, s in d.items():
        TODOS[n] = (grupo, s.val())

# contactos intencionais (sobreposição permitida)
PERMITIDO = {
    frozenset({"Microswitch_Esq", "PISTA_Caixa"}),     # rolete comprime 1 mm ao tocar na caixa
    frozenset({"Microswitch_Dir", "PISTA_Caixa"}),
}
# as rodas impressas são alternativa às amarelas: ocupam o mesmo lugar
ALTERNATIVAS = set()

res = {"colisoes": [], "avisos": []}


def bb(s):
    b = s.BoundingBox()
    return b


def sobrepoe(b1, b2):
    return not (b1.xmax <= b2.xmin or b2.xmax <= b1.xmin or b1.ymax <= b2.ymin or
                b2.ymax <= b1.ymin or b1.zmax <= b2.zmin or b2.zmax <= b1.zmin)


nomes = list(TODOS)
caixas = {n: bb(TODOS[n][1]) for n in nomes}
for a, b in itertools.combinations(nomes, 2):
    if (a, b) in ALTERNATIVAS or (b, a) in ALTERNATIVAS:
        continue
    alt = ("Roda_Amarela", "Pneu")
    if a.startswith("20_Roda") and b.startswith(alt) or b.startswith("20_Roda") and a.startswith(alt):
        continue
    if not sobrepoe(caixas[a], caixas[b]):
        continue
    v = TODOS[a][1].intersect(TODOS[b][1]).Volume()
    if v > 0.5:
        if frozenset({a, b}) in PERMITIDO:
            continue
        res["colisoes"].append({"a": a, "b": b, "volume_mm3": round(v, 2)})

# envelope do robô (sem pista)
rob = [s for n, (g, s) in TODOS.items() if not n.startswith("PISTA") and not n.startswith("20_Roda")]
xs = [bb(s) for s in rob]
env = [min(b.xmin for b in xs), min(b.ymin for b in xs), min(b.zmin for b in xs),
       max(b.xmax for b in xs), max(b.ymax for b in xs), max(b.zmax for b in xs)]
res["envelope_mm"] = {"comprimento": round(env[3] - env[0], 1), "largura": round(env[4] - env[1], 1),
                      "altura": round(env[5] - env[2], 1), "limite_regulamento": 300}

# altura mínima ao chão (sem rodas e esferas)
alt = min(bb(s).zmin for n, (g, s) in TODOS.items()
          if not n.startswith(("PISTA", "Roda", "Pneu", "20_Roda", "Esfera")))
res["altura_minima_ao_chao_mm"] = round(alt, 2)

# rotação no cruzamento com a caixa presa
P = G.P
dx = P["iman"]["face_x"] + P["caixa"]["dim"][0]
raio_caixa = math.hypot(dx, P["caixa"]["dim"][1] / 2)
# pilar mais próximo: frente dos pilares a (226 - 70) mm do cruzamento, a 65 mm do eixo da ranhura
dist_pilar = math.hypot(226 - P["ranhura"]["pilar"][0], P["ranhura"]["largura"] / 2)
raio_robo = max(math.hypot(x, y) for b in xs for x in (b.xmin, b.xmax) for y in (b.ymin, b.ymax))
res["rotacao_com_caixa"] = {"raio_caixa_mm": round(raio_caixa, 1), "pilar_mais_proximo_mm": round(dist_pilar, 1),
                            "folga_mm": round(dist_pilar - raio_caixa, 1), "raio_robo_sem_caixa_mm": round(raio_robo, 1)}
if dist_pilar - raio_caixa < 10:
    res["avisos"].append("folga da caixa aos pilares < 10 mm ao rodar")

# cabe na mesa da impressora (256 x 256 x 256, Bambu A1) em alguma orientação de eixos
mesa = 256 - 10
for n, (g, s) in TODOS.items():
    if g == "REFERENCIAS_NAO_IMPRIMIR":
        continue
    b = bb(s)
    d = sorted([b.xlen, b.ylen, b.zlen])
    if d[1] > mesa or d[2] > mesa:
        res["avisos"].append("%s não cabe na mesa" % n)

# distância do eixo à face do íman e aos sensores
res["geometria"] = {"eixo_a_face_iman_mm": P["iman"]["face_x"],
                    "sensor_frente_x_mm": P["linha"]["x_frente"], "sensor_tras_x_mm": P["linha"]["x_tras"],
                    "centro_iman_z_mm": P["iman"]["z_centro"],
                    "chapa_caixa_z_mm": [P["caixa"]["pes"], P["caixa"]["pes"] + P["caixa"]["chapa"][1]]}
res["pecas"] = {"imprimir": len(G.IMPRIMIR), "rodas": len(G.RODAS), "referencias": len(G.REFS)}
massa = sum(s.Volume() for n, (g, s) in TODOS.items() if g == "IMPRIMIR_ESTRUTURA") / 1000 * 1.27 * 0.6
res["plastico_estimado_g"] = round(massa)   # PETG, ~60 % do volume sólido (enchimento + paredes)

out = G.RAIZ / "Exportacoes" / "verificacao.json"
out.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=1, ensure_ascii=False))
