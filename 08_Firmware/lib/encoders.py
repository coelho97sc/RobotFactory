# Encoders de quadratura (opcionais, por exemplo TT DFRobot FIT0458).
# Contagem por interrupção nas duas transições do canal A.
# ATENÇÃO: se o encoder for alimentado a 5 V, os sinais têm de passar por um
# divisor (ou o encoder ser alimentado a 3,3 V, se aceitar) antes de entrar no Pico.
from machine import Pin


class Encoder:
    def __init__(self, pinos, invertido=False):
        self.a = Pin(pinos[0], Pin.IN, Pin.PULL_UP)
        self.b = Pin(pinos[1], Pin.IN, Pin.PULL_UP)
        self.sinal = -1 if invertido else 1
        self.contagem = 0
        self.a.irq(self._irq, Pin.IRQ_RISING | Pin.IRQ_FALLING)

    def _irq(self, pin):
        if self.a.value() == self.b.value():
            self.contagem += self.sinal
        else:
            self.contagem -= self.sinal

    def ler_e_zerar(self):
        c = self.contagem
        self.contagem = 0
        return c

    def zerar(self):
        self.contagem = 0
