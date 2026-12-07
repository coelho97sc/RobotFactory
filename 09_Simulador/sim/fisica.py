"""Física simplificada do RF27 na pista: cinemática diferencial, motores com inércia,
sensores de linha planos, microswitches, íman, caixas e paredes.

O que este modelo NÃO sabe (tem de ser medido no robô real):
  - atrito real das rodas e das esferas, patinagem ao arrastar a caixa;
  - curva real velocidade/tensão dos FIT0458 e a descida da bateria;
  - ruído real e contraste dos sensores Waveshare na folha da prova;
  - força real do íman e o peso da caixa.
Os valores abaixo são estimativas (marcadas) e servem para o código ser robusto a variações.
"""
import math
import random
import pista

# ---------------- geometria do robô (de 10_RF27_V3/CAD/parametros_rf27.json) ----------------
ROBO_X0, ROBO_X1, ROBO_Y = -75.0, 76.0, 56.0     # corpo (a parte de trás e laterais)
FACE_IMAN = 91.0
ROLETES = ((92.0, 37.0), (92.0, -37.0))           # pontas dos microswitches
NARIZ_Y = 50.0
BITOLA = 2 * (4 + 23 + 3 + 13)                    # distância entre centros das rodas = 86 mm
SENSOR_X = {"frente": 61.0, "tras": -61.0}
SENSOR_PASSO = 16.0
CAIXA_P, CAIXA_L = 60.0, 90.0

# ---------------- motores (ESTIMATIVA: FIT0458 160 rpm a 6 V, roda Ø66) ----------------
V_NOMINAL = 6.0
VEL_6V = 160 / 60 * math.pi * 66 * 0.80           # ~440 mm/s com carga (80 % da velocidade em vazio)
TAU = 0.06                                         # constante de tempo do motor (s)
ZONA_MORTA_V = 0.9                                 # abaixo disto o motor não roda


class Mundo:
    def __init__(self, semente=0, x=101.07, y=147.5, theta_graus=90.0, ruido=True, bateria_mv=7800):
        self.rng = random.Random(semente)
        r = self.rng if ruido else None
        self.x = x + (r.uniform(-8, 8) if r else 0)
        self.y = y + (r.uniform(-8, 8) if r else 0)
        self.th = math.radians(theta_graus + (r.uniform(-4, 4) if r else 0))
        self.vl = self.vr = 0.0
        self.cmd_l = self.cmd_r = 0.0
        self.iman = 0.0
        self.bateria_mv = bateria_mv
        self.roda_l_mm = 0.0
        self.roda_r_mm = 0.0
        self.ganho_l = 1 + (r.uniform(-0.06, 0.06) if r else 0)     # motores nunca são iguais
        self.ganho_r = 1 + (r.uniform(-0.06, 0.06) if r else 0)
        self.sens_ganho = [1 + (r.uniform(-0.08, 0.08) if r else 0) for _ in range(10)]
        self.ruido = ruido
        self.t = 0.0
        self.caixas = []           # dicts: x, y, th, presa, ranhura_ok
        self.eventos = []
        self.colisoes = 0
        self.bloqueado = False
        self.trajeto = []
        self.consumo_mah = 0.0

    # ---------- caixas ----------
    def por_caixa(self, ranhura, cor="azul"):
        cx, cy, ang = pista.RANHURAS[ranhura]
        a = math.radians(ang)
        # caixa encostada ao fundo: centro a 30 mm da parede, a parede está a 35 mm do centro da ranhura
        d = pista.PROFUNDIDADE_RANHURA / 2 - CAIXA_P / 2
        self.caixas.append({"x": cx + d * math.cos(a), "y": cy + d * math.sin(a), "th": a,
                            "presa": False, "cor": cor, "origem": ranhura, "destino": None})

    # ---------- transformações ----------
    def para_mundo(self, px, py, x=None, y=None, th=None):
        x = self.x if x is None else x
        y = self.y if y is None else y
        th = self.th if th is None else th
        c, s = math.cos(th), math.sin(th)
        return x + c * px - s * py, y + s * px + c * py

    def para_robo(self, wx, wy):
        c, s = math.cos(self.th), math.sin(self.th)
        dx, dy = wx - self.x, wy - self.y
        return c * dx + s * dy, -s * dx + c * dy

    def poligono_robo(self, x, y, th):
        # contorno do CAD: base até x=72, placa do nariz até 76 (±50), íman até 91 (±10)
        pts = [(ROBO_X0, -ROBO_Y), (72, -ROBO_Y), (72, -NARIZ_Y), (76, -NARIZ_Y), (76, -10), (FACE_IMAN, -10),
               (FACE_IMAN, 10), (76, 10), (76, NARIZ_Y), (72, NARIZ_Y), (72, ROBO_Y), (ROBO_X0, ROBO_Y)]
        return [self.para_mundo(px, py, x, y, th) for px, py in pts]

    @staticmethod
    def poligono_caixa(c):
        co, si = math.cos(c["th"]), math.sin(c["th"])
        pts = []
        for px, py in ((-CAIXA_P / 2, -CAIXA_L / 2), (CAIXA_P / 2, -CAIXA_L / 2), (CAIXA_P / 2, CAIXA_L / 2), (-CAIXA_P / 2, CAIXA_L / 2)):
            pts.append((c["x"] + co * px - si * py, c["y"] + si * px + co * py))
        return pts

    # ---------- sensores ----------
    def sensor_linha(self, qual, i):
        """Leitura bruta 0..65535 do canal i (0 = mais à esquerda). Branco alto, preto baixo."""
        py = (2 - i) * SENSOR_PASSO
        wx, wy = self.para_mundo(SENSOR_X[qual], py)
        d = pista.dist_linha(wx, wy)
        # mancha de leitura com ~6 mm de diâmetro: transição suave na borda da linha
        meio = pista.LARGURA_LINHA / 2
        preto = max(0.0, min(1.0, (meio + 3 - d) / 6))
        # caixas em cima da linha (por exemplo a caixa arrastada) não tapam o chão: a caixa está à frente
        branco, escuro = 52000, 9000
        k = self.sens_ganho[i + (5 if qual == "tras" else 0)]
        v = (branco - preto * (branco - escuro)) * k
        if self.ruido:
            v += self.rng.gauss(0, 700)
        return int(max(0, min(65535, v)))

    def microswitches(self):
        """(esq, dir): o rolete está dentro de uma caixa (ou encostado à parede de uma ranhura)."""
        res = []
        for rx, ry in ROLETES:
            wx, wy = self.para_mundo(rx, ry)
            toque = any(_ponto_em_poligono(wx, wy, self.poligono_caixa(c)) for c in self.caixas)
            res.append(toque)
        return tuple(res)

    def sonar_mm(self):
        """Distância à frente (até 1 m) a caixas e obstáculos, por amostragem ao longo de um raio."""
        for d in range(0, 1000, 5):
            wx, wy = self.para_mundo(FACE_IMAN + d, 0)
            if any(_ponto_em_poligono(wx, wy, self.poligono_caixa(c)) for c in self.caixas if not c["presa"]):
                return d + 10.0
            if any(o[0] <= wx <= o[2] and o[1] <= wy <= o[3] for o in pista.OBSTACULOS):
                return d + 10.0
        return None

    # ---------- passo de simulação ----------
    def passo(self, dt):
        v_l = self.cmd_l * self.bateria_mv / 1000 * self.ganho_l
        v_r = self.cmd_r * self.bateria_mv / 1000 * self.ganho_r
        alvo_l = 0.0 if abs(v_l) < ZONA_MORTA_V else VEL_6V * v_l / V_NOMINAL
        alvo_r = 0.0 if abs(v_r) < ZONA_MORTA_V else VEL_6V * v_r / V_NOMINAL
        a = dt / (TAU + dt)
        self.vl += a * (alvo_l - self.vl)
        self.vr += a * (alvo_r - self.vr)
        # rodas (para os encoders): contam a volta da roda mesmo que o robô esteja preso
        self.roda_l_mm += self.vl * dt
        self.roda_r_mm += self.vr * dt
        v = (self.vl + self.vr) / 2
        w = (self.vr - self.vl) / BITOLA
        nx = self.x + v * math.cos(self.th) * dt
        ny = self.y + v * math.sin(self.th) * dt
        nth = self.th + w * dt
        # consumo: ~0,15 A parado + motores proporcionais à tensão aplicada (estimativa)
        corrente = 0.15 + 0.35 * (abs(self.cmd_l) + abs(self.cmd_r)) + 0.4 * self.iman
        self.consumo_mah += corrente * dt / 3.6
        if self._colide(nx, ny, nth):
            self.vl = self.vr = 0.0
            if not self.bloqueado:
                self.bloqueado = True
                self.eventos.append((round(self.t, 2), "bloqueado"))
        else:
            try:
                self._empurrar_caixas(nx, ny, nth)
            except _Bloqueio:
                self.vl = self.vr = 0.0
                self.bloqueado = True
                self.t += dt
                return
            dx, dy = nx - self.x, ny - self.y
            dth = nth - self.th
            for c in self.caixas:
                if c["presa"]:
                    # roda e translada com o robô
                    rx, ry = self.para_robo(c["x"], c["y"])
                    c["x"], c["y"] = self.para_mundo(rx, ry, nx, ny, nth)
                    c["th"] += dth
            self.x, self.y, self.th = nx, ny, nth
            self.bloqueado = False
        self.t += dt
        if not self.trajeto or (self.t - self.trajeto[-1][0]) > 0.1:
            self.trajeto.append((round(self.t, 2), round(self.x, 1), round(self.y, 1), round(math.degrees(self.th), 1)))

    def _colide(self, x, y, th):
        poli = self.poligono_robo(x, y, th)
        corpos = [poli]
        for c in self.caixas:
            if c["presa"]:
                # a caixa move-se com o robô: verificar a posição futura
                rx, ry = self.para_robo(c["x"], c["y"])
                fx, fy = self.para_mundo(rx, ry, x, y, th)
                corpos.append(self.poligono_caixa({"x": fx, "y": fy, "th": c["th"] + (th - self.th)}))
        for corpo in corpos:
            for o in pista.OBSTACULOS:
                if _poligono_toca_retangulo(corpo, o):
                    if corpo is poli:
                        self.colisoes += 1
                    return True
        # sair da folha
        x0, y0, x1, y1 = pista.CAMPO
        if not (x0 < x < x1 and y0 < y < y1):
            if not self.eventos or self.eventos[-1][1] != "saiu da pista":
                self.eventos.append((round(self.t, 2), "saiu da pista"))
            return True
        return False

    def _empurrar_caixas(self, nx, ny, nth):
        poli = self.poligono_robo(nx, ny, nth)
        for c in self.caixas:
            if c["presa"]:
                continue
            if _poligonos_tocam(poli, self.poligono_caixa(c)):
                # o robô empurra a caixa na direção em que anda; se a caixa não pode andar, o robô para
                dx, dy = nx - self.x, ny - self.y
                nova = dict(c, x=c["x"] + dx, y=c["y"] + dy)
                if any(_poligono_toca_retangulo(self.poligono_caixa(nova), o) for o in pista.OBSTACULOS):
                    raise _Bloqueio()
                c["x"], c["y"] = nova["x"], nova["y"]

    def atualizar_iman(self, valor):
        self.iman = abs(valor)
        if self.iman >= 0.3:
            for c in self.caixas:
                if c["presa"]:
                    continue
                # face da caixa a menos de 3 mm da face do íman, centrada e alinhada
                rx, ry = self.para_robo(c["x"], c["y"])
                frente = rx - CAIXA_P / 2
                ang = abs(((c["th"] - self.th) + math.pi) % (2 * math.pi) - math.pi)
                ang = min(ang, abs(ang - math.pi))
                if abs(frente - FACE_IMAN) < 3.0 and abs(ry) < 25 and ang < math.radians(15):
                    c["presa"] = True
                    self.eventos.append((round(self.t, 2), "agarrou caixa de " + c["origem"]))
        else:
            for c in self.caixas:
                if c["presa"]:
                    c["presa"] = False
                    c["destino"] = ranhura_da_caixa(c)
                    self.eventos.append((round(self.t, 2), "largou caixa em " + str(c["destino"])))


class _Bloqueio(Exception):
    pass


def ranhura_da_caixa(c):
    """Nome da ranhura onde a caixa está bem colocada (centro dentro da ranhura), ou None."""
    for nome, (cx, cy, ang) in pista.RANHURAS.items():
        a = math.radians(ang)
        dx, dy = c["x"] - cx, c["y"] - cy
        prof = dx * math.cos(a) + dy * math.sin(a)          # ao longo da ranhura
        lat = -dx * math.sin(a) + dy * math.cos(a)
        if abs(lat) < (pista.LARGURA_RANHURA - CAIXA_L) / 2 + 5 and -10 < prof < pista.PROFUNDIDADE_RANHURA / 2:
            return nome
    return None


# ---------- geometria 2D ----------
def _ponto_em_poligono(x, y, poli):
    dentro = False
    n = len(poli)
    for i in range(n):
        x1, y1 = poli[i]
        x2, y2 = poli[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xc:
                dentro = not dentro
    return dentro


def _segmentos_cruzam(p1, p2, p3, p4):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(p3, p4, p1), orient(p3, p4, p2)
    d3, d4 = orient(p1, p2, p3), orient(p1, p2, p4)
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)


def _poligonos_tocam(a, b):
    for i in range(len(a)):
        for j in range(len(b)):
            if _segmentos_cruzam(a[i], a[(i + 1) % len(a)], b[j], b[(j + 1) % len(b)]):
                return True
    return _ponto_em_poligono(*a[0], b) or _ponto_em_poligono(*b[0], a)


def _poligono_toca_retangulo(poli, r):
    x0, y0, x1, y1 = r
    xs = [p[0] for p in poli]
    ys = [p[1] for p in poli]
    if max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1:
        return False
    return _poligonos_tocam(poli, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
