# Buzzer e LED da placa do Pico, para o robô "falar" sem computador.
from machine import Pin, PWM
import time
import config


class Sinais:
    def __init__(self):
        self.led = Pin("LED", Pin.OUT)
        self._pin = config.BUZZER
        self.buz = None

    def bip(self, ms=60, freq=2500):
        self.buz = PWM(Pin(self._pin))
        self.buz.freq(freq)
        self.buz.duty_u16(32768)
        time.sleep_ms(ms)
        self.buz.duty_u16(0)
        self.buz.deinit()
        Pin(self._pin, Pin.OUT, value=0)

    def bips(self, n, ms=60, pausa=90):
        for _ in range(n):
            self.bip(ms)
            time.sleep_ms(pausa)

    def erro(self):
        self.bip(400, 600)

    def piscar(self):
        self.led.toggle()
