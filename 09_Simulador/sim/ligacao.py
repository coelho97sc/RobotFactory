"""Liga o firmware (que corre sem alterações) ao mundo simulado.
O relógio é simulado: cada time.sleep_ms() do firmware avança a física."""
DT = 0.001                 # passo da física: 1 ms
CUSTO_ADC_S = 40e-6        # ESTIMATIVA: tempo de uma leitura ADC em MicroPython
mundo = None
limite_s = 300.0
_pendente = 0.0
_enc = None


class TempoEsgotado(Exception):
    pass


def iniciar(m, limite=300.0):
    global mundo, limite_s, _pendente, _enc
    import sys
    mundo = m
    _enc = getattr(sys.modules.get("machine"), "_encoders", None)
    limite_s = limite
    _pendente = 0.0


def avancar(segundos):
    global _pendente
    _pendente += segundos
    while _pendente >= DT:
        mundo.passo(DT)
        _pendente -= DT
        if _enc:
            _enc()
    if mundo.t > limite_s:
        raise TempoEsgotado("limite de %.0f s" % limite_s)


def agora():
    return mundo.t + _pendente
