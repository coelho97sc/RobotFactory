# Cálculos dos sensores de linha. Sem hardware: corre no PC (testes_pc) e no Pico.

def normalizar(brutos, minimos, maximos, preto_alto):
    """Converte leituras brutas em 0.0 (branco) .. 1.0 (preto), canal a canal."""
    out = []
    for v, lo, hi in zip(brutos, minimos, maximos):
        span = hi - lo
        if span <= 0:
            out.append(0.0)
            continue
        x = (v - lo) / span
        if x < 0.0:
            x = 0.0
        elif x > 1.0:
            x = 1.0
        out.append(x if preto_alto else 1.0 - x)
    return out


def posicao(norm, passo_mm, limiar):
    """Posição da linha em mm (negativo = à esquerda do centro). None se não vê linha.

    Média pesada só com os canais acima do limiar, para o branco não puxar a média.
    """
    n = len(norm)
    meio = (n - 1) / 2.0
    soma = 0.0
    peso = 0.0
    for i, v in enumerate(norm):
        if v >= limiar:
            soma += (i - meio) * passo_mm * v
            peso += v
    if peso == 0.0:
        return None
    return soma / peso


def contar_pretos(norm, limiar):
    c = 0
    for v in norm:
        if v >= limiar:
            c += 1
    return c


def e_cruzamento(norm, limiar, minimo):
    """Linha perpendicular por baixo do sensor: muitos sensores pretos ao mesmo tempo,
    ou o do meio e uma das pontas (cruzamento em T, só com ramo para um lado)."""
    if contar_pretos(norm, limiar) >= minimo:
        return True
    meio = norm[len(norm) // 2] >= limiar
    return meio and (norm[0] >= limiar or norm[-1] >= limiar)


def confiavel(norm, limiar, maximo=2):
    """A posição só é de confiança quando a linha cobre no máximo 2 sensores.
    Com 3 ou mais pretos o sensor está em cima de um cruzamento e a média engana."""
    return 0 < contar_pretos(norm, limiar) <= maximo


def lados(norm, limiar):
    """(esquerda, direita): há linha nas pontas? Serve para ver ramos em T."""
    return norm[0] >= limiar, norm[-1] >= limiar


class Calibracao:
    """Guarda o mínimo e o máximo vistos em cada canal."""

    def __init__(self, n):
        self.minimos = [65535] * n
        self.maximos = [0] * n

    def juntar(self, brutos):
        for i, v in enumerate(brutos):
            if v < self.minimos[i]:
                self.minimos[i] = v
            if v > self.maximos[i]:
                self.maximos[i] = v

    def valida(self, contraste_minimo=4000):
        """Cada canal tem de ter visto branco E preto com diferença suficiente."""
        for lo, hi in zip(self.minimos, self.maximos):
            if hi - lo < contraste_minimo:
                return False
        return True
