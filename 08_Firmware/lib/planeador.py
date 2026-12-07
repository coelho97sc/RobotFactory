# Planeamento de rotas e de tarefas. Sem hardware: corre no PC.
#
# Estado do robô = (nó, direção para onde a frente aponta).
# Ações possíveis:
#   ("seguir", nó)   anda para a frente pela linha até ao nó seguinte
#   ("recuar", nó)   anda para trás pela linha (usa o sensor de trás) até ao nó seguinte
#   ("rodar", k)     roda no lugar k x 90 graus (+1 = direita, -1 = esquerda, 2 = meia-volta)
# Os custos são tempos estimados em segundos (PROVISORIO: medir no robô e afinar).
import mapa

VEL_FRENTE_MM_S = 250.0
VEL_TRAS_MM_S = 180.0
T_RODAR_90 = 0.9
T_PARAGEM = 0.15        # travar/arrancar em cada cruzamento
T_EXTRA_RECUAR = 0.4    # andar para trás é menos fiável: penalização por troço


def _custo_rodar(k):
    return T_RODAR_90 * (2 if k == 2 else 1)


def _passos(estado):
    no, frente = estado
    for b, d, comp in mapa.VIZINHOS[no]:
        if d == frente:
            yield ("seguir", b), (b, frente), comp / VEL_FRENTE_MM_S + T_PARAGEM
        elif d == mapa.oposta(frente):
            yield ("recuar", b), (b, frente), comp / VEL_TRAS_MM_S + T_PARAGEM + T_EXTRA_RECUAR
    for k, nova in ((1, (frente + 1) % 4), (-1, (frente + 3) % 4), (2, (frente + 2) % 4)):
        # só vale a pena rodar para uma direção onde há linha
        if any(d == nova or d == mapa.oposta(nova) for _, d, _ in mapa.VIZINHOS[no]):
            yield ("rodar", k), (no, nova), _custo_rodar(k)


def rota(inicio, destino, frente_final=None, evitar=()):
    """Dijkstra. inicio = (nó, direção). destino = nó.
    frente_final: direção obrigatória à chegada (para entrar numa ranhura de frente).
    evitar: nós por onde não se pode passar (por exemplo ranhuras que não são o destino).
    Devolve (custo, [ações]) ou (None, None)."""
    import heapq
    fila = [(0.0, 0, inicio, [])]
    vistos = {}
    contador = 1
    while fila:
        custo, _, estado, acoes = heapq.heappop(fila)
        if estado in vistos and vistos[estado] <= custo:
            continue
        vistos[estado] = custo
        no, frente = estado
        if no == destino and (frente_final is None or frente == frente_final):
            return custo, acoes
        for acao, novo, c in _passos(estado):
            prox = novo[0]
            if prox != destino and (prox in evitar or mapa.e_ranhura(prox)):
                continue
            heapq.heappush(fila, (custo + c, contador, novo, acoes + [acao]))
            contador += 1
    return None, None


def ir_buscar(estado, ranhura):
    """Rota até ficar dentro da ranhura, de frente para a caixa."""
    _, d_entrar = mapa.entrada_da_ranhura(ranhura)
    return rota(estado, ranhura, frente_final=d_entrar)


def transporte(estado, origem, destino):
    """Buscar a caixa em 'origem' e largá-la em 'destino'. Devolve (custo, ações, estado_final).
    Inclui as ações especiais 'agarrar' e 'largar'."""
    c1, a1 = ir_buscar(estado, origem)
    if a1 is None:
        return None, None, estado
    _, d1 = mapa.entrada_da_ranhura(origem)
    no_saida, _ = mapa.entrada_da_ranhura(origem)
    # agarrar e recuar com a caixa até ao cruzamento
    acoes = a1 + [("agarrar", origem), ("recuar", no_saida)]
    custo = c1 + 1.0 + 200.0 / VEL_TRAS_MM_S
    c2, a2 = ir_buscar((no_saida, d1), destino)
    if a2 is None:
        return None, None, estado
    no_fim, d2 = mapa.entrada_da_ranhura(destino)
    acoes += a2 + [("largar", destino), ("recuar", no_fim)]
    custo += c2 + 1.0 + 200.0 / VEL_TRAS_MM_S
    return custo, acoes, (no_fim, d2)


def ronda1(estado, entradas=("ENT1", "ENT2", "ENT3", "ENT4"),
           saidas=("SAI1", "SAI2", "SAI3", "SAI4")):
    """Ronda 1: as 4 caixas de entrada para a saída. Escolhe, de forma gulosa, a caixa
    e a ranhura de saída que dão a viagem mais curta a cada passo."""
    por_buscar = list(entradas)
    livres = list(saidas)
    plano = []
    total = 0.0
    while por_buscar:
        melhor = None
        for o in por_buscar:
            for d in livres:
                c, a, fim = transporte(estado, o, d)
                if c is not None and (melhor is None or c < melhor[0]):
                    melhor = (c, a, fim, o, d)
        if melhor is None:
            break
        c, a, fim, o, d = melhor
        plano.append((o, d, a))
        total += c
        estado = fim
        por_buscar.remove(o)
        livres.remove(d)
    return total, plano
