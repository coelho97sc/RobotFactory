# Mapa da pista Robot@Factory Lite como um grafo.
# Coordenadas em mm tiradas do ficheiro oficial Track2023_24mm.svg
# (github.com/P33a/RobotAtFactoryLite), com o eixo y virado para CIMA:
# armazém de entrada em cima, armazém de saída em baixo, como na figura 8.1.
# Linhas com 24 mm, tolerância de +-5 % no regulamento. Sem hardware: corre no PC.
#
# Direções: 0 = Norte (cima), 1 = Este (direita), 2 = Sul, 3 = Oeste.
# Um nó é um cruzamento de linhas OU o fundo de uma ranhura (armazém ou máquina).

N, E, S, O = 0, 1, 2, 3
NOMES_DIR = ("N", "E", "S", "O")

NOS = {
    # linha de cima (y = 662)
    "T1": (101, 662), "T2": (251, 662), "T3": (401, 662), "T4": (551, 662),
    "T5": (841, 662), "T6": (1580, 662),
    # linha horizontal y = 448 (metade direita)
    "R1": (841, 448), "R2": (1580, 448),
    # linha horizontal y = 297,5 (toda a largura)
    "M1": (101, 297.5), "M2": (841, 297.5), "M3": (1580, 297.5),
    # linha horizontal y = 147,5 (metade esquerda)
    "L1": (101, 147.5), "L2": (841, 147.5),
    # linha de baixo (y = -67)
    "B1": (101, -67), "B2": (841, -67), "B3": (1130, -67), "B4": (1280, -67),
    "B5": (1430, -67), "B6": (1580, -67),
    # ranhuras do armazém de entrada (fundo da ranhura = parede, y = 892)
    "ENT1": (101, 892), "ENT2": (251, 892), "ENT3": (401, 892), "ENT4": (551, 892),
    # ranhuras do armazém de saída (parede, y = -297)
    "SAI1": (1130, -297), "SAI2": (1280, -297), "SAI3": (1430, -297), "SAI4": (1580, -297),
    # máquinas: entrada à esquerda (o robô chega vindo de Oeste), saída à direita.
    # A = máquina tipo A (parede central em x = 470..489), B = tipo B (x = 1199..1218).
    # Linha 1/2 = qual das duas linhas atravessa a máquina. PROVISORIO para B.
    "A1_ENT": (470, 297.5), "A1_SAI": (489, 297.5),
    "A2_ENT": (470, 147.5), "A2_SAI": (489, 147.5),
    "B1_ENT": (1199, 448), "B1_SAI": (1218, 448),
    "B2_ENT": (1199, 297.5), "B2_SAI": (1218, 297.5),
}

# (de, para, direção de 'de' para 'para'). As arestas valem nos dois sentidos.
_ARESTAS = [
    ("T1", "T2", E), ("T2", "T3", E), ("T3", "T4", E), ("T4", "T5", E), ("T5", "T6", E),
    ("T1", "M1", S), ("M1", "L1", S), ("L1", "B1", S),
    ("T5", "R1", S), ("R1", "M2", S), ("M2", "L2", S), ("L2", "B2", S),
    ("T6", "R2", S), ("R2", "M3", S), ("M3", "B6", S),
    ("B1", "B2", E), ("B2", "B3", E), ("B3", "B4", E), ("B4", "B5", E), ("B5", "B6", E),
    # ranhuras (becos sem saída)
    ("T1", "ENT1", N), ("T2", "ENT2", N), ("T3", "ENT3", N), ("T4", "ENT4", N),
    ("B3", "SAI1", S), ("B4", "SAI2", S), ("B5", "SAI3", S), ("B6", "SAI4", S),
    # máquinas: as linhas que as atravessam ficam cortadas pela máquina
    ("M1", "A1_ENT", E), ("A1_SAI", "M2", E),
    ("L1", "A2_ENT", E), ("A2_SAI", "L2", E),
    ("R1", "B1_ENT", E), ("B1_SAI", "R2", E),
    ("M2", "B2_ENT", E), ("B2_SAI", "M3", E),
]

RANHURAS = [n for n in NOS if n[:3] in ("ENT", "SAI") or "_" in n]


def oposta(d):
    return (d + 2) % 4


def _construir():
    viz = {n: [] for n in NOS}
    for a, b, d in _ARESTAS:
        (xa, ya), (xb, yb) = NOS[a], NOS[b]
        comp = abs(xa - xb) + abs(ya - yb)
        viz[a].append((b, d, comp))
        viz[b].append((a, oposta(d), comp))
    return viz


VIZINHOS = _construir()


def vizinho(no, direcao):
    """Nó seguinte ao sair de 'no' na 'direcao', ou None se não há linha."""
    for b, d, comp in VIZINHOS[no]:
        if d == direcao:
            return b, comp
    return None


def e_ranhura(no):
    return no in RANHURAS


def entrada_da_ranhura(ranhura):
    """(nó de cruzamento antes da ranhura, direção para entrar na ranhura)."""
    for b, d, comp in VIZINHOS[ranhura]:
        return b, oposta(d)
    raise ValueError(ranhura)
