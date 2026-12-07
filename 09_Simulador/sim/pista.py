"""Geometria da pista oficial (Track2023_24mm.svg, RaF Lite 2027), em mm.
Eixos: x para a direita, y para CIMA (armazém de entrada em cima). Igual a 08_Firmware/lib/mapa.py.
"""
LARGURA_LINHA = 24.0
CAMPO = (0.0, -297.0 - 0.0, 1680.0, 892.0 + 0.0)   # limites aproximados da folha (x0, y0, x1, y1)
CAMPO = (0.0, -298.0, 1680.0, 892.0)

# segmentos de linha preta (centro), retirados do SVG oficial
LINHAS = [
    # retângulo exterior
    ((101.06, -66.9), (1579.9, -66.9)), ((101.06, 661.9), (1579.9, 661.9)),
    ((101.06, -66.9), (101.06, 661.9)), ((1579.9, -66.9), (1579.9, 661.9)),
    # vertical do meio
    ((841.0, -62.3), (841.0, 666.1)),
    # ramais do armazém de entrada
    ((101.07, 666.1), (101.07, 892.0)), ((251.07, 666.1), (251.07, 892.0)),
    ((401.07, 666.1), (401.07, 892.0)), ((551.07, 666.1), (551.07, 892.0)),
    # ramais do armazém de saída
    ((1129.8, -64.2), (1129.8, -297.5)), ((1279.8, -64.2), (1279.8, -297.5)),
    ((1429.8, -64.2), (1429.8, -297.5)), ((1579.8, -64.2), (1579.8, -297.5)),
    # horizontais
    ((840.0, 447.8), (1578.0, 447.8)), ((99.7, 297.5), (1578.0, 297.5)), ((99.7, 147.5), (840.0, 147.5)),
]

# obstáculos físicos: retângulos (x0, y0, x1, y1)
OBSTACULOS = []
# armazém de entrada: parede no fundo (y >= 892) e pilares de 70 x 20 entre ranhuras
OBSTACULOS.append((0.0, 892.0, 680.0, 912.0))
for xc in (26.07, 176.07, 326.07, 476.07, 626.07):
    OBSTACULOS.append((xc - 10, 822.0, xc + 10, 892.0))
# armazém de saída (em baixo)
OBSTACULOS.append((1050.0, -317.5, 1680.0, -297.5))
for xc in (1054.8, 1204.8, 1354.8, 1504.8, 1654.8):
    OBSTACULOS.append((xc - 10, -297.5, xc + 10, -227.5))
# máquina A (do SVG): parede central e 3 paredes horizontais
OBSTACULOS += [(470.1, 63.2, 489.5, 382.2),
               (400.1, 363.0, 559.5, 382.2), (400.1, 213.0, 559.5, 232.2), (400.1, 63.2, 559.5, 82.4)]
# máquina B: parede central do SVG; paredes horizontais por simetria com A (PROVISORIO)
OBSTACULOS += [(1199.3, 213.0, 1218.7, 532.3),
               (1129.3, 513.0, 1288.7, 532.3), (1129.3, 363.0, 1288.7, 382.2), (1129.3, 213.0, 1288.7, 232.2)]

# ranhuras onde se põem caixas: nome -> (centro x, centro y, direção de entrada em graus)
# a caixa encosta ao fundo da ranhura; 'fundo' é a coordenada da parede
RANHURAS = {
    "ENT1": (101.07, 857.0, 90), "ENT2": (251.07, 857.0, 90), "ENT3": (401.07, 857.0, 90), "ENT4": (551.07, 857.0, 90),
    "SAI1": (1129.8, -262.5, -90), "SAI2": (1279.8, -262.5, -90), "SAI3": (1429.8, -262.5, -90), "SAI4": (1579.8, -262.5, -90),
    "A1_ENT": (435.0, 297.5, 0), "A1_SAI": (524.5, 297.5, 180),
    "A2_ENT": (435.0, 147.5, 0), "A2_SAI": (524.5, 147.5, 180),
    "B1_ENT": (1164.0, 447.8, 0), "B1_SAI": (1253.7, 447.8, 180),
    "B2_ENT": (1164.0, 297.5, 0), "B2_SAI": (1253.7, 297.5, 180),
}
PROFUNDIDADE_RANHURA = 70.0
LARGURA_RANHURA = 130.0


def dist_segmento(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    qx, qy = ax + t * dx, ay + t * dy
    return ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5


def dist_linha(px, py):
    return min(dist_segmento(px, py, a, b) for a, b in LINHAS)
