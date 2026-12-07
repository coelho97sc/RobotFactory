"""Testes da parte do firmware que não precisa de hardware.
Correr no PC, na pasta 08_Firmware:   python -m pytest testes_pc   (ou: python testes_pc/test_logica.py)
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "lib"))

import mapa  # noqa: E402
import planeador  # noqa: E402
from executor import linhas_ao_rodar  # noqa: E402
from ir_calc import DescodificadorIR  # noqa: E402
from linha_calc import normalizar, posicao, e_cruzamento, Calibracao  # noqa: E402


# ---------- linha ----------
def test_normalizar_preto_baixo():
    n = normalizar([1000, 30000, 60000], [1000, 1000, 1000], [60000, 60000, 60000], preto_alto=False)
    assert n[0] == 1.0 and n[2] == 0.0 and 0.4 < n[1] < 0.6


def test_posicao_centro_e_lados():
    assert posicao([0, 0, 1, 0, 0], 16, 0.5) == 0
    assert posicao([1, 0, 0, 0, 0], 16, 0.5) == -32
    assert abs(posicao([0, 0, 0, 0.8, 0.8], 16, 0.5) - 24) < 1e-9
    assert posicao([0, 0, 0, 0, 0], 16, 0.5) is None


def test_cruzamento():
    assert e_cruzamento([1, 1, 1, 1, 0.2], 0.5, 4)
    assert not e_cruzamento([0, 1, 1, 0, 0], 0.5, 4)
    assert e_cruzamento([0, 0, 1, 0, 1], 0.5, 4)      # T só para a direita
    assert not e_cruzamento([1, 0, 0, 0, 0], 0.5, 4)  # linha muito à esquerda não é cruzamento


def test_calibracao():
    c = Calibracao(2)
    for v in ([2000, 3000], [50000, 52000]):
        c.juntar(v)
    assert c.valida()
    c2 = Calibracao(2)
    c2.juntar([2000, 3000])
    assert not c2.valida()


# ---------- IR ----------
def test_ir_partida_e_ordem():
    d = DescodificadorIR()
    for b in b"UU":
        assert not d.receber(b)
    assert d.pings == 2
    pronto = False
    for b in b"Wwuoo":
        pronto = d.receber(b)
    assert pronto and d.ordem == ["vermelha", "verde", "azul", "azul"]


def test_ir_ignora_ruido():
    d = DescodificadorIR()
    for b in b"\x00W\xffwUuoo":
        d.receber(b)
    assert d.ordem == ["vermelha", "verde", "azul", "azul"]


# ---------- mapa ----------
def test_mapa_ligado():
    vistos = set()
    pilha = ["M1"]
    while pilha:
        n = pilha.pop()
        if n in vistos:
            continue
        vistos.add(n)
        pilha += [b for b, _, _ in mapa.VIZINHOS[n]]
    # todas as ranhuras e cruzamentos estão ligados, exceto o interior das máquinas
    assert vistos == set(mapa.NOS)


def test_ranhuras_sao_becos():
    for r in mapa.RANHURAS:
        assert len(mapa.VIZINHOS[r]) == 1, r


def test_espacamento_150():
    xs = [mapa.NOS["ENT%d" % i][0] for i in range(1, 5)]
    assert [b - a for a, b in zip(xs, xs[1:])] == [150, 150, 150]


# ---------- planeador ----------
def test_rota_simples():
    custo, acoes = planeador.ir_buscar(("M1", mapa.N), "ENT1")
    assert acoes == [("seguir", "T1"), ("seguir", "ENT1")]


def test_rota_nao_atravessa_maquina():
    custo, acoes = planeador.rota(("M1", mapa.E), "M2")
    nos = [a[1] for a in acoes if a[0] in ("seguir", "recuar")]
    assert "A1_ENT" not in nos and "A1_SAI" not in nos


def test_ronda1_completa():
    total, plano = planeador.ronda1(("M1", mapa.N))
    assert len(plano) == 4
    assert sorted(o for o, _, _ in plano) == ["ENT1", "ENT2", "ENT3", "ENT4"]
    assert sorted(d for _, d, _ in plano) == ["SAI1", "SAI2", "SAI3", "SAI4"]
    for _, _, acoes in plano:
        assert acoes.count(("agarrar", acoes[[a[0] for a in acoes].index("agarrar")][1])) == 1


# ---------- executor ----------
def test_linhas_ao_rodar():
    # em M2 há linhas nas 4 direções: meia-volta passa 2 linhas
    assert linhas_ao_rodar("M2", mapa.N, 2) == 2
    # em T6 (canto): chegando de Oeste (frente = E), virar à direita apanha a linha para Sul
    assert linhas_ao_rodar("T6", mapa.E, 1) == 1
    # em T6 a fazer meia-volta: a 1.ª direção (S) tem linha, a 2.ª (O) também
    assert linhas_ao_rodar("T6", mapa.E, 2) == 2


if __name__ == "__main__":
    falhas = 0
    for nome, f in sorted(globals().items()):
        if nome.startswith("test_") and callable(f):
            try:
                f()
                print("OK  ", nome)
            except AssertionError as e:
                falhas += 1
                print("FALHA", nome, e)
    total, plano = planeador.ronda1(("M1", mapa.N))
    print("\nRonda 1 estimada: %.1f s" % total)
    for o, d, acoes in plano:
        print(" ", o, "->", d, ":", len(acoes), "ações")
    sys.exit(1 if falhas else 0)
