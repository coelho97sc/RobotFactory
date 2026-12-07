"""Corre o firmware de 08_Firmware, sem alterações, contra a pista simulada.

Exemplos (na pasta 09_Simulador):
    python sim/correr.py                      # 20 tentativas da ronda 1 com ruído
    python sim/correr.py --n 1 --svg          # 1 tentativa e desenha o percurso
    python sim/correr.py --n 50 --set VEL_SEGUIR=0.6 KP=0.015
"""
import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FIRMWARE = os.path.join(RAIZ, "08_Firmware")


def _preparar_caminhos():
    for p in (os.path.join(AQUI, "hw_falso"), AQUI, os.path.join(FIRMWARE, "lib"), FIRMWARE):
        if p not in sys.path:
            sys.path.insert(0, p)
    # o 'time' e o 'machine' do MicroPython são substituídos pelos simulados
    import importlib.util
    real_time = sys.modules.get("time")
    for nome in ("time", "machine"):
        spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, "hw_falso", nome + ".py"))
        mod = importlib.util.module_from_spec(spec)
        sys.modules[nome] = mod
        spec.loader.exec_module(mod)
        if nome == "time":
            mod._real = real_time


GANCHOS = []


def correr_uma(semente, ronda=1, alteracoes=None, ruido=True, limite_s=300.0, trajeto=False):
    os.chdir(os.path.join(AQUI, ".."))   # calib_linha.json fica em 09_Simulador
    # cada tentativa começa do zero: o firmware é carregado de novo (senão, num processo que já
    # correu outra semente, o robô "lembrava-se" do acerto dos motores da tentativa anterior)
    for nome, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None) or ""
        if os.path.abspath(f).startswith(os.path.abspath(FIRMWARE)):
            del sys.modules[nome]
    sys.path.insert(0, os.path.join(AQUI))
    sys.path.insert(0, FIRMWARE)
    import config
    alteracoes = dict(alteracoes or {})
    # chaves SIM_* mudam o mundo (teste de esforço), não o firmware
    ordem = alteracoes.pop("SIM_ORDEM", "oooo")
    assim = alteracoes.pop("SIM_ASSIM", None)          # diferença máxima entre motores (0.06 = ±6 %)
    bateria = alteracoes.pop("SIM_BATERIA_MV", 7800)
    for k, v in alteracoes.items():
        setattr(config, k, v)
    import ligacao
    import fisica
    _preparar_caminhos()
    for g in GANCHOS:        # por exemplo o registo de ações do depurar.py
        g()
    import mapa

    no, frente = getattr(config, "SIM_INICIO", ("L1", mapa.N))
    x, y = mapa.NOS[no]
    mundo = fisica.Mundo(semente, x, y, 90 - frente * 90, ruido=ruido, bateria_mv=bateria)
    if assim is not None:
        mundo.ganho_l = 1 + mundo.rng.uniform(-assim, assim)
        mundo.ganho_r = 1 + mundo.rng.uniform(-assim, assim)
    if ordem == "aleatoria":
        ordem = "".join(mundo.rng.choice("wuo") for _ in range(4))
    for r in ("ENT1", "ENT2", "ENT3", "ENT4"):
        mundo.por_caixa(r)
    mundo.ir = {"partida_s": 1.0, "ordem": ordem}
    ligacao.iniciar(mundo, limite_s)

    import main as fw
    fw.ESTADO_INICIAL = (no, frente)
    # calibração: o robô roda por cima de uma linha antes da prova (como no modo 1)
    _calibrar(fw, mundo)

    erro = None
    try:
        fw.ronda1(esperar_ir=True)
    except ligacao.TempoEsgotado as e:
        erro = "tempo esgotado (%s)" % e
    except Exception as e:      # ErroMovimento e outros
        erro = "%s: %s" % (type(e).__name__, e)
    fw.p4d.parar_tudo()

    colocadas = [c for c in mundo.caixas if c["destino"] and c["destino"].startswith("SAI") and not c["presa"]]
    t_ultima = max([t for t, ev in mundo.eventos if ev.startswith("largou caixa em SAI")] or [None]) if colocadas else None
    out = {
        "semente": semente, "pontos": len(colocadas), "tempo_s": round(t_ultima, 1) if t_ultima else None,
        "tempo_total_s": round(mundo.t, 1), "erro": erro, "colisoes": mundo.colisoes,
        "consumo_mah": round(mundo.consumo_mah, 1),
        "eventos": mundo.eventos[-25:],
    }
    if trajeto:
        out["trajeto"] = mundo.trajeto
        out["caixas"] = [(c["x"], c["y"], c["th"], c["destino"]) for c in mundo.caixas]
    return out


def _calibrar(fw, mundo):
    """Simula o modo 1: rodar o robô por cima da linha 5 s e guardar min/max."""
    import ligacao
    x0, y0, th0 = mundo.x, mundo.y, mundo.th
    for i in range(400):
        mundo.th = th0 + math.radians((i % 100) * 3.6)
        fw.linhas.juntar_calibracao()
    mundo.x, mundo.y, mundo.th = x0, y0, th0
    mundo.t = 0.0
    ligacao._pendente = 0.0


def _tarefa(args):
    return correr_uma(*args)


def lote(n, alteracoes=None, ruido=True, sementes=None, processos=None):
    sementes = sementes or list(range(n))
    with ProcessPoolExecutor(max_workers=processos or os.cpu_count()) as ex:
        return list(ex.map(_tarefa, [(s, 1, alteracoes, ruido) for s in sementes]))


def resumo(res):
    n = len(res)
    completas = [r for r in res if r["pontos"] == 4]
    tempos = sorted(r["tempo_s"] for r in completas)
    erros = {}
    for r in res:
        if r["erro"]:
            k = r["erro"].split(":")[0] + ": " + r["erro"].split(":")[-1].strip()[:40]
            erros[k] = erros.get(k, 0) + 1
    return {
        "tentativas": n,
        "4_de_4": len(completas),
        "taxa_sucesso": round(len(completas) / n, 2),
        "pontos_medios": round(sum(r["pontos"] for r in res) / n, 2),
        "tempo_mediano_s": tempos[len(tempos) // 2] if tempos else None,
        "tempo_melhor_s": tempos[0] if tempos else None,
        "colisoes_total": sum(r["colisoes"] for r in res),
        "erros": erros,
    }


def svg(res, caminho):
    import pista
    sx = 0.5
    M = 40                      # margem em cima (título) e em baixo (caixas entregues)
    W, H = 1680 * sx, (892 + 298) * sx + 2 * M

    def P(x, y):
        return x * sx, (892 - y) * sx + M
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="white"/>' % (W, H)]
    for a, b in pista.LINHAS:
        (x1, y1), (x2, y2) = P(*a), P(*b)
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="black" stroke-width="%.1f"/>' % (x1, y1, x2, y2, 24 * sx))
    for x0, y0, x1, y1 in pista.OBSTACULOS:
        a, b = P(x0, y1)
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#a07850"/>' % (a, b, (x1 - x0) * sx, (y1 - y0) * sx))
    pts = " ".join("%.1f,%.1f" % P(x, y) for _, x, y, _ in res["trajeto"])
    o.append('<polyline points="%s" fill="none" stroke="#e0302a" stroke-width="2" opacity="0.8"/>' % pts)
    for x, y, th, dest in res["caixas"]:
        a, b = P(x, y)
        cor = "#2a9d8f" if dest and dest.startswith("SAI") else "#e9c46a"
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#333" transform="rotate(%.1f %.1f %.1f)"/>' % (
            a - 30 * sx, b - 45 * sx, 60 * sx, 90 * sx, cor, -math.degrees(th), a, b))
    o.append('<text x="10" y="26" font-family="sans-serif" font-size="14">Ronda 1 · semente %d · %d pontos · %s s · %s</text>' % (
        res["semente"], res["pontos"], res["tempo_s"], res["erro"] or "sem erros"))
    o.append("</svg>")
    with open(caminho, "w") as f:
        f.write("\n".join(o))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--sem-ruido", action="store_true")
    ap.add_argument("--svg", action="store_true")
    ap.add_argument("--semente", type=int, default=0)
    ap.add_argument("--set", nargs="*", default=[], help="NOME=valor para mudar config.py só nesta simulação")
    a = ap.parse_args()
    alt = {}
    for kv in a.set:
        k, v = kv.split("=", 1)
        alt[k] = json.loads(v)
    if a.n == 1:
        r = correr_uma(a.semente, 1, alt, not a.sem_ruido, trajeto=a.svg)
        if a.svg:
            os.makedirs(os.path.join(AQUI, "..", "resultados"), exist_ok=True)
            svg(r, os.path.join(AQUI, "..", "resultados", "percurso_semente_%d.svg" % a.semente))
            r.pop("trajeto"); r.pop("caixas")
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        res = lote(a.n, alt, not a.sem_ruido)
        print(json.dumps(resumo(res), indent=1, ensure_ascii=False))
