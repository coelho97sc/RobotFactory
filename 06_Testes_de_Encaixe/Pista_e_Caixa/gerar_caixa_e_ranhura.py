"""Caixa de teste e gabarito de ranhura da Robot@Factory Lite (CadQuery).

Medidas tiradas do regulamento oficial RaF_Lite_2027_Rules.pdf
(https://github.com/P33a/RobotAtFactoryLite), secções 4 e 5:
  - caixa 90 x 60 mm, 60 mm de corpo + 5 mm de pés;
  - chapa metálica 80 x 20 mm na parte de baixo da face da frente;
  - ranhuras de 130 mm entre pilares de 20 mm, pilares com 70 mm de fundo e 65 mm de altura.
Tudo com tolerância de +-5 % segundo o regulamento.

O diâmetro dos pés e a posição exata da chapa NÃO vêm cotados no regulamento:
estão marcados como PROVISORIO e devem ser corrigidos quando houver uma caixa real.

Uso:  python gerar_caixa_e_ranhura.py      (gera os STL nesta pasta)
"""
from pathlib import Path
import cadquery as cq

AQUI = Path(__file__).resolve().parent

# ---- Caixa (regulamento) ----
CAIXA_L = 90.0        # largura (face da frente)
CAIXA_P = 60.0        # profundidade
CAIXA_H = 60.0        # altura do corpo, sem pés
PES_H = 5.0           # altura dos pés
PAREDE = 2.0          # parede impressa (a caixa real pode ser diferente)
FUNDO = 2.0
# ---- Chapa (regulamento: 80 x 20, em baixo na face da frente) ----
CHAPA_L = 80.0
CHAPA_H = 20.0
CHAPA_Z0 = 0.0        # PROVISORIO: distância do fundo do corpo à aresta de baixo da chapa
CHAPA_REBAIXO = 1.2   # rebaixo para colar uma tira de chapa de aço de ~1 mm
# ---- Pés ----
PE_D = 16.0           # PROVISORIO: diâmetro dos pés (não cotado no regulamento)
PE_MARGEM = 12.0      # PROVISORIO: centro do pé à aresta

# ---- Ranhura (regulamento, figuras 4.2 e 4.3) ----
RANHURA_L = 130.0
PILAR_E = 20.0
PILAR_P = 70.0
PILAR_H = 65.0
PAREDE_FUNDO_E = 10.0   # só para unir os pilares; a parede real tem 130 mm de altura
PAREDE_FUNDO_H = 40.0


def caixa():
    corpo = (cq.Workplane("XY").box(CAIXA_L, CAIXA_P, CAIXA_H, centered=(True, True, False))
             .translate((0, 0, PES_H)))
    oco = (cq.Workplane("XY").box(CAIXA_L - 2 * PAREDE, CAIXA_P - 2 * PAREDE, CAIXA_H,
                                  centered=(True, True, False))
           .translate((0, 0, PES_H + FUNDO)))
    corpo = corpo.cut(oco)
    # rebaixo da chapa na face da frente (face em y = -CAIXA_P/2)
    rebaixo = (cq.Workplane("XY").box(CHAPA_L, CHAPA_REBAIXO * 2, CHAPA_H, centered=(True, True, False))
               .translate((0, -CAIXA_P / 2, PES_H + CHAPA_Z0)))
    corpo = corpo.cut(rebaixo)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pe = (cq.Workplane("XY").circle(PE_D / 2).extrude(PES_H)
                  .translate((sx * (CAIXA_L / 2 - PE_MARGEM), sy * (CAIXA_P / 2 - PE_MARGEM), 0)))
            corpo = corpo.union(pe)
    return corpo


def ranhura():
    total = RANHURA_L + 2 * PILAR_E
    fundo = cq.Workplane("XY").box(total, PAREDE_FUNDO_E, PAREDE_FUNDO_H, centered=(True, False, False))
    g = fundo
    for sx in (-1, 1):
        pilar = (cq.Workplane("XY").box(PILAR_E, PILAR_P, PILAR_H, centered=(True, False, False))
                 .translate((sx * (RANHURA_L / 2 + PILAR_E / 2), -PILAR_P + PAREDE_FUNDO_E, 0)))
        g = g.union(pilar)
    return g


if __name__ == "__main__":
    cq.exporters.export(caixa(), str(AQUI / "Caixa_Teste_RaF.stl"), tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(ranhura(), str(AQUI / "Gabarito_Ranhura_130.stl"), tolerance=0.05, angularTolerance=0.1)
    print("STL gerados em", AQUI)
