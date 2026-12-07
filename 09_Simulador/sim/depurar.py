"""Corre uma tentativa e mostra cada ação do plano com a posição do robô (para encontrar erros)."""
import math
import sys
import correr

semente = int(sys.argv[1]) if len(sys.argv) > 1 else 0
alt = {}
for kv in sys.argv[2:]:
    k, v = kv.split("=", 1)
    import json
    alt[k] = json.loads(v)

import executor_log  # noqa: F401  (instala o registo)
r = correr.correr_uma(semente, 1, alt, True, trajeto=True)
r.pop("trajeto"); r.pop("caixas")
print(r)
