# Leitura dos dois sensores de linha (frente e trás) através da Pico4Drive.
import json
import config
from linha_calc import normalizar, posicao, e_cruzamento, lados, confiavel, Calibracao

FICHEIRO = "calib_linha.json"


class SensorLinha:
    def __init__(self, p4d, entradas, nome):
        self.p4d = p4d
        self.entradas = entradas
        self.nome = nome
        self.cal = Calibracao(len(entradas))
        self.brutos = [0] * len(entradas)
        self.norm = [0.0] * len(entradas)

    def ler(self):
        self.brutos = [self.p4d.ler(e) for e in self.entradas]
        self.norm = normalizar(self.brutos, self.cal.minimos, self.cal.maximos,
                               config.LINHA_PRETO_ALTO)
        return self.norm

    def posicao(self):
        """Posição da linha em mm, ou None se não há linha ou se está em cima de um cruzamento."""
        if not confiavel(self.norm, config.LINHA_LIMIAR):
            return None
        return posicao(self.norm, config.LINHA_PASSO_MM, config.LINHA_LIMIAR)

    def cruzamento(self):
        return e_cruzamento(self.norm, config.LINHA_LIMIAR, config.CRUZAMENTO_MIN_SENSORES)

    def lados(self):
        return lados(self.norm, config.LINHA_LIMIAR)


class Linhas:
    """Os dois sensores. Esquerda/direita são sempre vistas de cima com o robô virado para a frente."""

    def __init__(self, p4d):
        self.frente = SensorLinha(p4d, config.LINHA_FRENTE, "frente")
        self.tras = SensorLinha(p4d, config.LINHA_TRAS, "tras")
        self.carregar()

    def ler(self):
        self.frente.ler()
        self.tras.ler()

    def juntar_calibracao(self):
        self.frente.cal.juntar([self.frente.p4d.ler(e) for e in self.frente.entradas])
        self.tras.cal.juntar([self.tras.p4d.ler(e) for e in self.tras.entradas])

    def calibracao_valida(self):
        return self.frente.cal.valida() and self.tras.cal.valida()

    def guardar(self):
        dados = {}
        for s in (self.frente, self.tras):
            dados[s.nome] = {"min": s.cal.minimos, "max": s.cal.maximos}
        with open(FICHEIRO, "w") as f:
            json.dump(dados, f)

    def carregar(self):
        try:
            with open(FICHEIRO) as f:
                dados = json.load(f)
        except OSError:
            return False
        for s in (self.frente, self.tras):
            if s.nome in dados:
                s.cal.minimos = dados[s.nome]["min"]
                s.cal.maximos = dados[s.nome]["max"]
        return True
