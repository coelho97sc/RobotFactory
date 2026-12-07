"""Substituto do módulo time do MicroPython, com relógio simulado."""
import ligacao


def ticks_ms():
    return int(ligacao.agora() * 1000)


def ticks_us():
    return int(ligacao.agora() * 1e6)


def ticks_diff(a, b):
    return a - b


def ticks_add(a, b):
    return a + b


def sleep_ms(ms):
    ligacao.avancar(ms / 1000)


def sleep_us(us):
    ligacao.avancar(us / 1e6)


def sleep(s):
    ligacao.avancar(s)


def time():
    return ligacao.agora()

_real = None


def __getattr__(nome):
    # tudo o que o MicroPython não tem (monotonic, perf_counter...) vem do time verdadeiro
    return getattr(_real, nome)
