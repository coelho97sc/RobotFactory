# Eletroíman (numa ponte H da Pico4Drive) + dois microswitches no nariz.
from machine import Pin
import config


class Garra:
    def __init__(self, p4d):
        self.p4d = p4d
        self.sw_esq = Pin(config.MICRO_ESQ, Pin.IN, Pin.PULL_UP)
        self.sw_dir = Pin(config.MICRO_DIR, Pin.IN, Pin.PULL_UP)
        self.ligado = False

    def ligar(self, potencia=None):
        self.p4d.ponte(config.DRV_IMAN, config.IMAN_PWM if potencia is None else potencia)
        self.ligado = True

    def desligar(self):
        self.p4d.ponte(config.DRV_IMAN, 0.0)
        self.ligado = False

    def toque(self):
        """(esquerdo, direito): True quando o microswitch está carregado (fecha para GND)."""
        return self.sw_esq.value() == 0, self.sw_dir.value() == 0

    def encostado(self):
        e, d = self.toque()
        return e and d

    def algum(self):
        e, d = self.toque()
        return e or d
