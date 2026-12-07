"""Imprime cada ação do plano com a pose do robô (usado pelo depurar.py)."""
import math


def _gancho():
    import executor
    import ligacao

    def ao_fim(ac):
        m = ligacao.mundo
        print("%6.2f s  %-22s -> x=%7.1f y=%7.1f th=%6.1f  toque=%s" % (
            m.t, ac, m.x, m.y, math.degrees(m.th) % 360, m.microswitches()))
    executor.Executor.ao_fim_de_acao = staticmethod(ao_fim)


import correr  # noqa: E402
correr.GANCHOS.append(_gancho)
