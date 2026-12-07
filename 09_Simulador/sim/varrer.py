"""Compara várias afinações (cada uma com as mesmas sementes de ruído).

    python sim/varrer.py --n 12 "VEL_SEGUIR=0.6 KP=0.015" "VEL_SEGUIR=0.75"
A primeira linha da tabela é sempre a configuração atual do config.py (referência)."""
import argparse
import contextlib
import io
import json

import correr


def _ler(txt):
    alt = {}
    for kv in txt.split():
        k, v = kv.split("=", 1)
        alt[k] = json.loads(v)
    return alt


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("variantes", nargs="*")
    a = ap.parse_args()
    print(f"{'variante':40s} {'4/4':>6s} {'mediana':>8s} {'melhor':>7s} {'pior':>7s} {'colis':>5s}  erros")
    for txt in [""] + a.variantes:
        with contextlib.redirect_stdout(io.StringIO()):
            res = correr.lote(a.n, _ler(txt))
        r = correr.resumo(res)
        ok = [x["tempo_s"] for x in res if x["pontos"] == 4]
        pior = max(ok) if ok else float("nan")
        print(f"{txt or '(config.py)':40s} {r['4_de_4']:>3d}/{a.n:<2d} {r['tempo_mediano_s'] or 0:8.1f} "
              f"{r['tempo_melhor_s'] or 0:7.1f} {pior:7.1f} {r['colisoes_total']:5d}  {r['erros']}", flush=True)
