"""RF27 V3 Compacto: modelo 3D paramétrico (CadQuery).

Gera:
  ../IMPRIMIR_ESTRUTURA/*.stl   peças da estrutura para imprimir
  ../IMPRIMIR_RODAS/*.stl       rodas impressas (opcional: podem usar as amarelas)
  ../REFERENCIAS_NAO_IMPRIMIR/*.stl  componentes comprados e pista, só para ver
  ../Exportacoes/RF27_V3_montagem.step
  ../Exportacoes/manifest.json  lista de peças, grupos, cores e bounding boxes

Eixos: X para a frente, Y para a esquerda, Z para cima. Origem no chão, por baixo
do centro do eixo das rodas. Medidas em parametros_rf27.json, cada uma com a fonte.
Correr:  python gerar_rf27.py   e depois  python verificar_rf27.py
"""
from pathlib import Path
import json
import math
import cadquery as cq

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
P = json.loads((AQUI / "parametros_rf27.json").read_text(encoding="utf-8"))

IMPRIMIR = {}     # nome -> sólido
RODAS = {}
REFS = {}
CORES = {}


# ---------------------------------------------------------------- utilitários
def caixa(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cil_z(x, y, z0, z1, d):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def cil_x(x0, x1, y, z, d):
    return cq.Workplane("YZ").circle(d / 2).extrude(x1 - x0).translate((x0, y, z))


def cil_y(y0, y1, x, z, d):
    return cq.Workplane("XZ").circle(d / 2).extrude(-(y1 - y0)).translate((x, y0, z))


def furo_z(x, y, d=None, z0=-50, z1=200):
    return cil_z(x, y, z0, z1, d or P["m3"]["passagem"])


def rasgo_z(x, y, comprimento_x, d, z0=-50, z1=200):
    """Rasgo alongado em X (para afinar posição)."""
    r = cq.Workplane("XY").slot2D(comprimento_x + d, d).extrude(z1 - z0).translate((x, y, z0))
    return r


# ---------------------------------------------------------------- medidas derivadas
R = P["roda"]; M = P["motor"]; B = P["base"]; L = P["linha"]; IM = P["iman"]; N = P["nariz"]
EIXO_Z = R["diametro"] / 2
B_Z0 = B["z_baixo"]; B_Z1 = B_Z0 + B["espessura"]
MOT_Z0 = EIXO_Z - M["altura"] / 2
MOT_X1 = M["veio_da_frente"]                 # veio em x = 0
MOT_X0 = MOT_X1 - M["comprimento"]
MY0 = M["y_interior"]; MY1 = MY0 + M["largura"]
RODA_Y0 = MY1 + R["folga"]; RODA_Y1 = RODA_Y0 + R["largura"]
W2 = B["largura"] / 2
PCB_Z0 = L["altura_face"] + L["comp_altura"]; PCB_Z1 = PCB_Z0 + L["pcb_esp"]
COL = P["colunas"]
DB = P["deck_bateria"]; DT = P["deck_topo"]
ENTALHE_Y = L["pcb_y"] / 2 + 2              # entalhe aberto para os sensores de linha
BARRA_W = 8


# ---------------------------------------------------------------- IMPRIMIR_ESTRUTURA
def base():
    s = caixa(B["x_tras"], B["x_frente"], -W2, W2, B_Z0, B_Z1).edges("|Z").fillet(6)
    for sy in (1, -1):   # cortes das rodas
        y0, y1 = sorted((sy * B["corte_roda_y"], sy * (W2 + 5)))
        s = s.cut(caixa(-B["corte_roda_x"], B["corte_roda_x"], y0, y1, 0, 50))
    # entalhes abertos à frente e atrás para as placas de linha
    s = s.cut(caixa(L["x_frente"] - 11, B["x_frente"] + 5, -ENTALHE_Y, ENTALHE_Y, 0, 50))
    s = s.cut(caixa(B["x_tras"] - 5, L["x_tras"] + 11, -ENTALHE_Y, ENTALHE_Y, 0, 50))
    # furos: colunas, rodízios, barras dos sensores, orelhas do nariz, coluna central dos motores
    for sx in (1, -1):
        for sy in (1, -1):
            s = s.cut(furo_z(sx * COL["x"], sy * COL["y"]))
        xr = P["rodizio"]["x_frente"] if sx > 0 else P["rodizio"]["x_tras"]
        s = s.cut(furo_z(xr, 0, 10))                      # alívio para a esfera
        for sy in (1, -1):
            s = s.cut(furo_z(xr, sy * 9))                 # parafusos do rodízio
            xl = L["x_frente"] if sx > 0 else L["x_tras"]
            s = s.cut(furo_z(xl, sy * 45))                # barra do sensor
    for sy in (1, -1):
        s = s.cut(furo_z(68.5, sy * 46))                  # orelhas do nariz
    for x in (-40, 0):
        s = s.cut(furo_z(x, 0))                           # coluna central
    s = s.cut(cil_z(-20, 0, 0, 50, 14))                   # passagem de cabos
    return s


def coluna_central():
    """Entre os dois TT: os motores apertam-se a ela com 2 parafusos M3 que atravessam
    os dois motores (furos do TT: posição PROVISORIA). Também segura o piso da bateria."""
    x0, x1 = MOT_X0 + 3, MOT_X1 - 7
    s = caixa(x0, x1, -MY0, MY0, B_Z1, DB["z"])
    for x in (-40, 0):
        s = s.cut(furo_z(x, 0))
    for x in (MOT_X1 - 25.5, MOT_X1 - 45):                # furos do TT PROVISORIO
        s = s.cut(cil_y(-20, 20, x, MOT_Z0 + 18.5, P["m3"]["passagem"]))
    return s


def abracadeira_motor(lado):
    """Aperta o motor por fora contra a coluna central (2 parafusos M3 atravessam tudo)."""
    sy = 1 if lado == "esq" else -1
    y0, y1 = sorted((sy * MY1, sy * (MY1 + 2.5)))
    s = caixa(MOT_X1 - 52, MOT_X1 - 18, y0, y1, MOT_Z0 + 6, MOT_Z0 + 31)
    for x in (MOT_X1 - 25.5, MOT_X1 - 45):
        s = s.cut(cil_y(-40, 40, x, MOT_Z0 + 18.5, P["m3"]["passagem"]))
    s = s.cut(cil_y(-40, 40, 0, EIXO_Z, 12))              # folga para o veio
    return s


def barra_sensor(x):
    """Barra transversal que segura a placa de linha por baixo (pernas curtas com furos M2,5).
    Afinação de altura com anilhas por baixo das pontas."""
    s = caixa(x - BARRA_W / 2, x + BARRA_W / 2, -48, 48, B_Z1, B_Z1 + 5)
    for sy in (1, -1):
        s = s.union(caixa(x - 3, x + 3, sy * L["furos_y"] / 2 - 3, sy * L["furos_y"] / 2 + 3, PCB_Z1, B_Z1))
        s = s.cut(furo_z(x, sy * L["furos_y"] / 2, 2.7))
        s = s.cut(furo_z(x, sy * 45))
    return s


def nariz():
    x0, x1 = N["x"], N["x"] + N["espessura"]
    s = caixa(x0, x1, -N["largura"] / 2, N["largura"] / 2, N["z_baixo"], N["z_cima"])
    for sy in (1, -1):   # orelhas que assentam na base
        y0, y1 = sorted((sy * 42, sy * 51))
        s = s.union(caixa(65, x0, y0, y1, B_Z1, B_Z1 + 4))
        s = s.cut(furo_z(68.5, sy * 46))
        # reforços
        s = s.union(caixa(x0 - 6, x0, sy * 46 - 2, sy * 46 + 2, B_Z1 + 4, 40).cut(furo_z(68.5, sy * 46, 7)))
    # rasgo vertical para o parafuso M4 do íman (afinação de altura)
    c = IM["curso"]
    s = s.cut(cq.Workplane("YZ").slot2D(2 * c + 4.4, 4.4, 90).extrude(20).translate((x0 - 5, 0, IM["z_centro"])))
    # furos dos microswitches
    MI = P["micro"]
    for sy in (1, -1):
        for d in (-MI["furos_passo"] / 2, MI["furos_passo"] / 2):
            s = s.cut(cil_x(x0 - 5, x1 + 5, sy * MI["y"] + d, MI["z"], MI["furo_d"]))
    # janelas para os transdutores do HC-SR04 (a placa fica atrás do nariz)
    SO = P["sonar"]
    for sy in (1, -1):
        s = s.cut(cil_x(x0 - 5, x1 + 5, sy * SO["transdutor_passo"] / 2, SO["z"], SO["transdutor_d"] + 1))
    for sy in (1, -1):
        for sz in (1, -1):
            s = s.cut(cil_x(x0 - 5, x1 + 5, sy * SO["furos"][0] / 2, SO["z"] + sz * SO["furos"][1] / 2, 2.2))
    return s


def afastadores_sonar():
    """4 espaçadores entre a placa do HC-SR04 e as costas do nariz."""
    SO = P["sonar"]
    x1 = N["x"]; x0 = x1 - 8
    s = None
    for sy in (1, -1):
        for sz in (1, -1):
            c = cil_x(x0, x1, sy * SO["furos"][0] / 2, SO["z"] + sz * SO["furos"][1] / 2, 4).cut(
                cil_x(x0 - 1, x1 + 1, sy * SO["furos"][0] / 2, SO["z"] + sz * SO["furos"][1] / 2, 2.2))
            s = c if s is None else s.union(c)
    return s


def rodizio(x):
    esf = P["rodizio"]["esfera_d"]
    s = cil_z(x, 0, 3.5, B_Z0, esf + 7)
    s = s.union(cil_z(x, 0, B_Z0 - 2, B_Z0, 24))
    s = s.cut(cil_z(x, 0, 5, 50, esf + 0.5))               # alojamento da esfera
    s = s.cut(cil_z(x, 0, 0, 6, 10.5))                     # abertura de baixo (segura a esfera)
    s = s.cut(cq.Workplane("XY").sphere(esf / 2 + 0.25).translate((x, 0, esf / 2)))
    for sy in (1, -1):
        s = s.cut(furo_z(x, sy * 9))
    return s


def coluna(x, y):
    h0, h1 = B_Z1, DT["z"]
    return cil_z(x, y, h0, h1, COL["d"]).cut(furo_z(x, y))


def deck_bateria():
    x0, x1 = DB["x"]
    s = caixa(x0, x1, -DB["largura"] / 2, DB["largura"] / 2, DB["z"], DB["z"] + DB["espessura"]).edges("|Z").fillet(4)
    for x in (-40, 0):
        s = s.cut(furo_z(x, 0))
    BA = P["bateria"]
    for sx in (-1, 1):   # rasgos para a correia/velcro da bateria
        xc = BA["x"] + sx * (BA["dim"][0] / 2 - 12)
        for sy in (1, -1):
            s = s.cut(caixa(xc - 6, xc + 6, sy * (DB["largura"] / 2 - 5) - 1.5, sy * (DB["largura"] / 2 - 5) + 1.5, 0, 100))
    s = s.cut(cil_z(-20, 0, 0, 100, 14))
    return s


def deck_topo():
    x0, x1 = DT["x"]
    s = caixa(x0, x1, -W2, W2, DT["z"], DT["z"] + DT["espessura"]).edges("|Z").fillet(6)
    for sx in (1, -1):
        for sy in (1, -1):
            s = s.cut(furo_z(sx * COL["x"], sy * COL["y"]))
    PD = P["p4d"]
    for sx in (1, -1):
        for sy in (1, -1):
            s = s.cut(furo_z(PD["x"] + sx * (PD["dim"][0] / 2 - PD["furo_margem"]), sy * (PD["dim"][1] / 2 - PD["furo_margem"]), PD["furo_d"]))
    s = s.cut(caixa(-66, -54, -16, 16, 0, 100))            # passagem de cabos de trás
    s = s.cut(caixa(36, 50, -20, 20, 0, 100))              # passagem de cabos da frente
    s = s.cut(furo_z(P["ir"]["x"], 22))                    # mastro do IR
    return s


def afastadores_p4d():
    PD = P["p4d"]; z0 = DT["z"] + DT["espessura"]; z1 = z0 + PD["afastadores"]
    s = None
    for sx in (1, -1):
        for sy in (1, -1):
            x = PD["x"] + sx * (PD["dim"][0] / 2 - PD["furo_margem"]); y = sy * (PD["dim"][1] / 2 - PD["furo_margem"])
            c = cil_z(x, y, z0, z1, 6).cut(furo_z(x, y, 3.2))
            s = c if s is None else s.union(c)
    return s


def mastro_ir():
    x = P["ir"]["x"]; z0 = DT["z"] + DT["espessura"]
    s = caixa(x - 5, x + 5, 17, 27, z0, z0 + 3).cut(furo_z(x, 22))
    s = s.union(caixa(x - 4, x + 4, -4, 4, z0, z0 + 20))
    s = s.union(caixa(x - 4, x + 4, 4, 17, z0, z0 + 3))
    s = s.cut(caixa(x - 3, x + 3, -2.5, 2.5, z0 + 14, z0 + 25))   # encaixe do VS1838B
    return s


# ---------------------------------------------------------------- IMPRIMIR_RODAS
def roda_impressa(lado):
    """Roda opcional (podem usar as amarelas). Aro 4 mm menor que a roda; dois O-rings
    de secção 2 mm (PROVISORIO) completam o diâmetro e dão aderência."""
    sy = 1 if lado == "esq" else -1
    D = R["diametro"] - 4
    y0, y1 = sorted((sy * RODA_Y0, sy * RODA_Y1))
    s = cil_y(y0, y1, 0, EIXO_Z, D)
    for f in (0.28, 0.72):     # canais para os O-rings
        yc = y0 + f * (y1 - y0)
        s = s.cut(cil_y(yc - 1.5, yc + 1.5, 0, EIXO_Z, D + 2).cut(cil_y(yc - 2, yc + 2, 0, EIXO_Z, D - 3)))
    for a in range(5):         # 5 furos de alívio
        ang = math.radians(a * 72)
        r = D / 4 + 2
        s = s.cut(cil_y(y0 - 1, y1 + 1, r * math.cos(ang), EIXO_Z + r * math.sin(ang), 13))
    # furo DD para o veio TT (escolher a folga com os cupões de 06_Testes_de_Encaixe)
    folga = 0.25
    dd = cil_y(y0 - 1, y1 + 1, 0, EIXO_Z, M["veio_d"] + folga).intersect(
        caixa(-(M["veio_planos"] + folga) / 2, (M["veio_planos"] + folga) / 2, y0 - 1, y1 + 1, EIXO_Z - 5, EIXO_Z + 5))
    return s.cut(dd)


# ---------------------------------------------------------------- REFERENCIAS_NAO_IMPRIMIR
def ref_motor(lado):
    sy = 1 if lado == "esq" else -1
    y0, y1 = sorted((sy * MY0, sy * MY1))
    s = caixa(MOT_X0 + 20, MOT_X1, y0, y1, MOT_Z0, MOT_Z0 + M["altura"]).edges("|Y").fillet(3)
    s = s.union(cil_x(MOT_X0, MOT_X0 + 20, (y0 + y1) / 2, EIXO_Z, 20))          # motor DC
    s = s.union(cil_x(MOT_X0 - M["encoder_comprimento"], MOT_X0, (y0 + y1) / 2, EIXO_Z, M["encoder_d"]))  # encoder
    ys0, ys1 = sorted((sy * MY1, sy * (MY1 + M["veio_saida"])))
    veio = cil_y(ys0, ys1, 0, EIXO_Z, M["veio_d"]).intersect(
        caixa(-M["veio_planos"] / 2, M["veio_planos"] / 2, ys0, ys1, EIXO_Z - 5, EIXO_Z + 5))   # veio DD
    s = s.union(veio)
    return s


def ref_roda(lado):
    sy = 1 if lado == "esq" else -1
    y0, y1 = sorted((sy * RODA_Y0, sy * RODA_Y1))
    jante = cil_y(y0 + 2, y1 - 2, 0, EIXO_Z, R["diametro"] - 13)
    for a in range(6):
        ang = math.radians(a * 60)
        jante = jante.cut(cil_y(y0, y1, 15 * math.cos(ang), EIXO_Z + 15 * math.sin(ang), 9))
    return jante.cut(cil_y(y0 - 1, y1 + 1, 0, EIXO_Z, M["veio_d"] + 0.4))


def ref_pneu(lado):
    sy = 1 if lado == "esq" else -1
    y0, y1 = sorted((sy * RODA_Y0, sy * RODA_Y1))
    return cil_y(y0, y1, 0, EIXO_Z, R["diametro"]).cut(cil_y(y0 - 1, y1 + 1, 0, EIXO_Z, R["diametro"] - 13))


def ref_tracker(x):
    s = caixa(x - L["pcb_x"] / 2, x + L["pcb_x"] / 2, -L["pcb_y"] / 2, L["pcb_y"] / 2, PCB_Z0, PCB_Z1)
    for i in range(5):   # 5 pares emissor/recetor virados para o chão
        s = s.union(caixa(x - 2.5, x + 2.5, (i - 2) * 16 - 3, (i - 2) * 16 + 3, L["altura_face"], PCB_Z0))
    for sy in (1, -1):
        s = s.cut(furo_z(x, sy * L["furos_y"] / 2, L["furo_d"]))
    return s


def ref_iman():
    x1 = IM["face_x"]; x0 = x1 - IM["comprimento"]
    s = cil_x(x0, x1, 0, IM["z_centro"], IM["d"])
    return s.union(cil_x(x0 - 10, x0, 0, IM["z_centro"], IM["rosca"]))     # parafuso M4


def ref_micro(sy):
    MI = P["micro"]; t, w, h = MI["corpo"]
    x0 = N["x"] + N["espessura"]
    yc = sy * MI["y"]
    s = caixa(x0, x0 + t, yc - w / 2, yc + w / 2, MI["z"] - h / 2, MI["z"] + h / 2)
    # alavanca com rolete: termina 1 mm à frente da face do íman (carrega quando o íman toca)
    xr = IM["face_x"] + 1 - 2.5
    yr = sy * (MI["y"] + 5)
    lev = cq.Workplane("XY").polyline([(x0 + t, yc - sy * 8), (xr, yr), (xr - 1, yr), (x0 + t - 0.5, yc - sy * 8)]).close().extrude(4).translate((0, 0, MI["z"] - 2))
    s = s.union(lev)
    s = s.union(cil_z(xr, yr, MI["z"] - 2, MI["z"] + 2, 5))
    return s


def ref_sonar():
    SO = P["sonar"]; x1 = N["x"] - 8; x0 = x1 - SO["pcb"][2]
    s = caixa(x0, x1, -SO["pcb"][0] / 2, SO["pcb"][0] / 2, SO["z"] - SO["pcb"][1] / 2, SO["z"] + SO["pcb"][1] / 2)
    for sy in (1, -1):
        s = s.union(cil_x(x1, x1 + SO["transdutor_h"], sy * SO["transdutor_passo"] / 2, SO["z"], SO["transdutor_d"]))
    s = s.union(caixa(x0 - 8, x0, -5, 5, SO["z"] - 10, SO["z"] - 7))       # pinos
    return s


def ref_bateria():
    BA = P["bateria"]; l, w, h = BA["dim"]; z0 = DB["z"] + DB["espessura"]
    s = caixa(BA["x"] - l / 2, BA["x"] + l / 2, -w / 2, w / 2, z0, z0 + h)
    for sy in (1, -1):
        s = s.union(cil_x(BA["x"] - 33, BA["x"] + 33, sy * 10, z0 + h / 2 + 1, 18.4))
    return s


def ref_p4d():
    PD = P["p4d"]; l, w, t = PD["dim"]; z0 = DT["z"] + DT["espessura"] + PD["afastadores"]
    s = caixa(PD["x"] - l / 2, PD["x"] + l / 2, -w / 2, w / 2, z0, z0 + t)
    for sx in (1, -1):
        for sy in (1, -1):
            s = s.cut(furo_z(PD["x"] + sx * (l / 2 - PD["furo_margem"]), sy * (w / 2 - PD["furo_margem"]), PD["furo_d"]))
    s = s.union(caixa(PD["x"] - l / 2 + 2, PD["x"] - l / 2 + 12, -w / 2 + 2, -w / 2 + 14, z0 + t, z0 + t + 10))   # borne bateria
    for sy in (1, -1):   # headers do Pico
        s = s.union(caixa(PD["x"] - 25.5, PD["x"] + 25.5, sy * 8.9 - 1.3, sy * 8.9 + 1.3, z0 + t, z0 + t + PD["altura_pico"] - 1))
    return s


def ref_pico():
    PD = P["p4d"]; z0 = DT["z"] + DT["espessura"] + PD["afastadores"] + PD["dim"][2] + PD["altura_pico"] - 1
    s = caixa(PD["x"] - 25.5, PD["x"] + 25.5, -10.5, 10.5, z0, z0 + 1)
    s = s.union(caixa(PD["x"] + 25.5 - 5, PD["x"] + 25.5 + 1, -4, 4, z0 + 1, z0 + 4))   # USB
    return s


def ref_ir():
    x = P["ir"]["x"]; z0 = DT["z"] + DT["espessura"] + 14
    s = caixa(x - 3, x + 3, -2.5, 2.5, z0, z0 + 7)
    return s.union(cq.Workplane("XY").sphere(2.5).translate((x, 0, z0 + 7.5)))


def ref_esfera(x):
    d = P["rodizio"]["esfera_d"]
    return cq.Workplane("XY").sphere(d / 2).translate((x, 0, d / 2))


# ---------------------------------------------------------------- pista e caixa (contexto)
CX = P["caixa"]; RA = P["ranhura"]
ESP_CHAPA = 0.8
X_CAIXA0 = IM["face_x"] + ESP_CHAPA          # chapa encostada ao íman, caixa logo atrás
X_CAIXA1 = X_CAIXA0 + CX["dim"][0]
X_PAREDE = X_CAIXA1                           # caixa empurrada até à parede
X_PILAR0 = X_PAREDE - RA["pilar"][0]
X_CRUZ = X_PAREDE - 226                       # cruzamento: 226 mm da parede (ficheiro oficial)


def ref_caixa(yc=0.0):
    x0, x1 = X_CAIXA0, X_CAIXA1; w = CX["dim"][1]; h = CX["dim"][2]; pe = CX["pes"]
    s = caixa(x0, x1, yc - w / 2, yc + w / 2, pe, pe + h)
    for sx in (0.25, 0.75):
        for sy in (-0.35, 0.35):
            s = s.union(cil_z(x0 + sx * (x1 - x0), yc + sy * w, 0, pe, 14))
    return s


def ref_chapa(yc=0.0):
    cl, ch = CX["chapa"]
    return caixa(X_CAIXA0 - ESP_CHAPA, X_CAIXA0, yc - cl / 2, yc + cl / 2, CX["pes"], CX["pes"] + ch)


def ref_armazem():
    ys = [-225, -75, 75, 225]
    s = caixa(X_PAREDE, X_PAREDE + 20, -305, 305, 0, RA["parede"])
    for y in ys:
        s = s.union(caixa(X_PILAR0, X_PAREDE, y - 10, y + 10, 0, RA["pilar"][2]))
    return s


def ref_chao():
    return caixa(X_CRUZ - 260, X_PAREDE + 40, -330, 330, -2, -0.3)


def ref_linhas():
    w = P["pista"]["linha"]
    s = caixa(X_CRUZ - w / 2, X_PAREDE, -w / 2, w / 2, -0.3, 0)                 # ramal da ranhura
    s = s.union(caixa(X_CRUZ - w / 2, X_CRUZ + w / 2, -330, 330, -0.3, 0))      # linha principal
    for y in (-150, 150):
        s = s.union(caixa(X_CRUZ, X_PAREDE, y - w / 2, y + w / 2, -0.3, 0))
    return s


# ---------------------------------------------------------------- montagem
def construir():
    IMPRIMIR["01_Base"] = base()
    IMPRIMIR["02_Coluna_Central_Motores"] = coluna_central()
    IMPRIMIR["03_Abracadeira_Motor_Esq"] = abracadeira_motor("esq")
    IMPRIMIR["03_Abracadeira_Motor_Dir"] = abracadeira_motor("dir")
    IMPRIMIR["04_Barra_Sensor_Frente"] = barra_sensor(L["x_frente"])
    IMPRIMIR["04_Barra_Sensor_Tras"] = barra_sensor(L["x_tras"])
    IMPRIMIR["05_Nariz_Iman_Micro_Sonar"] = nariz()
    IMPRIMIR["06_Afastadores_Sonar"] = afastadores_sonar()
    IMPRIMIR["07_Rodizio_Frente"] = rodizio(P["rodizio"]["x_frente"])
    IMPRIMIR["07_Rodizio_Tras"] = rodizio(P["rodizio"]["x_tras"])
    k = 1
    for sx in (1, -1):
        for sy in (1, -1):
            IMPRIMIR["08_Coluna_%d" % k] = coluna(sx * COL["x"], sy * COL["y"])
            k += 1
    IMPRIMIR["09_Piso_Bateria"] = deck_bateria()
    IMPRIMIR["10_Piso_Topo"] = deck_topo()
    IMPRIMIR["11_Afastadores_Pico4Drive"] = afastadores_p4d()
    IMPRIMIR["12_Mastro_IR"] = mastro_ir()

    RODAS["20_Roda_Impressa_Esq"] = roda_impressa("esq")
    RODAS["20_Roda_Impressa_Dir"] = roda_impressa("dir")

    REFS["Motor_TT_Encoder_Esq"] = ref_motor("esq")
    REFS["Motor_TT_Encoder_Dir"] = ref_motor("dir")
    REFS["Roda_Amarela_Esq"] = ref_roda("esq")
    REFS["Roda_Amarela_Dir"] = ref_roda("dir")
    REFS["Pneu_Esq"] = ref_pneu("esq")
    REFS["Pneu_Dir"] = ref_pneu("dir")
    REFS["Sensor_Linha_Frente"] = ref_tracker(L["x_frente"])
    REFS["Sensor_Linha_Tras"] = ref_tracker(L["x_tras"])
    REFS["Eletroiman_P20_15"] = ref_iman()
    REFS["Microswitch_Esq"] = ref_micro(1)
    REFS["Microswitch_Dir"] = ref_micro(-1)
    REFS["HC_SR04"] = ref_sonar()
    REFS["Bateria_2S"] = ref_bateria()
    REFS["Pico4Drive"] = ref_p4d()
    REFS["Raspberry_Pi_Pico"] = ref_pico()
    REFS["VS1838B"] = ref_ir()
    REFS["Esfera_Frente"] = ref_esfera(P["rodizio"]["x_frente"])
    REFS["Esfera_Tras"] = ref_esfera(P["rodizio"]["x_tras"])
    REFS["PISTA_Caixa"] = ref_caixa()
    REFS["PISTA_Caixa_Vizinha_1"] = ref_caixa(150)
    REFS["PISTA_Caixa_Vizinha_2"] = ref_caixa(-150)
    REFS["PISTA_Chapa"] = ref_chapa()
    REFS["PISTA_Armazem"] = ref_armazem()
    REFS["PISTA_Chao"] = ref_chao()
    REFS["PISTA_Linhas"] = ref_linhas()


COR = {
    "IMPRIMIR_ESTRUTURA": (0.15, 0.45, 0.75),
    "IMPRIMIR_RODAS": (0.95, 0.55, 0.1),
    "Motor": (0.95, 0.8, 0.1), "Roda_Amarela": (0.98, 0.82, 0.1), "Pneu": (0.08, 0.08, 0.08), "Sensor_Linha": (0.1, 0.25, 0.6),
    "Eletroiman": (0.6, 0.6, 0.62), "Microswitch": (0.85, 0.15, 0.15), "HC_SR04": (0.2, 0.4, 0.8),
    "Bateria": (0.2, 0.7, 0.3), "Pico4Drive": (0.1, 0.45, 0.2), "Raspberry_Pi_Pico": (0.1, 0.55, 0.25),
    "VS1838B": (0.1, 0.1, 0.1), "Esfera": (0.8, 0.8, 0.85),
    "PISTA_Caixa": (0.0, 0.55, 0.55), "PISTA_Chapa": (0.75, 0.75, 0.78), "PISTA_Armazem": (0.55, 0.42, 0.3),
    "PISTA_Chao": (0.97, 0.97, 0.97), "PISTA_Linhas": (0.02, 0.02, 0.02),
}


def cor(nome, grupo):
    if grupo != "REFERENCIAS_NAO_IMPRIMIR":
        return COR[grupo]
    for k, v in COR.items():
        if nome.startswith(k):
            return v
    return (0.5, 0.5, 0.5)


def exportar():
    pastas = {"IMPRIMIR_ESTRUTURA": IMPRIMIR, "IMPRIMIR_RODAS": RODAS, "REFERENCIAS_NAO_IMPRIMIR": REFS}
    manifest = []
    assy = cq.Assembly(name="RF27_V3")
    for grupo, pecas in pastas.items():
        d = RAIZ / grupo
        d.mkdir(exist_ok=True)
        for f in d.glob("*.stl"):
            f.unlink()
        for nome, s in pecas.items():
            cq.exporters.export(s, str(d / (nome + ".stl")), tolerance=0.05, angularTolerance=0.15)
            bb = s.val().BoundingBox()
            c = cor(nome, grupo)
            manifest.append({"nome": nome, "grupo": grupo, "cor": c,
                             "bbox": [round(v, 2) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)]})
            if not nome.startswith("PISTA") and not (grupo == "IMPRIMIR_RODAS"):
                assy.add(s, name=nome, color=cq.Color(*c))
    ex = RAIZ / "Exportacoes"
    ex.mkdir(exist_ok=True)
    assy.save(str(ex / "RF27_V3_montagem.step"))
    (ex / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    return manifest


if __name__ == "__main__":
    construir()
    m = exportar()
    print("peças: %d imprimir, %d rodas, %d referências" % (len(IMPRIMIR), len(RODAS), len(REFS)))
