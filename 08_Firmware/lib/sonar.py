# HC-SR04. O pino ECHO é de 5 V: usar divisor resistivo ou a versão HC-SR04P (3,3 V).
from machine import Pin, time_pulse_us
import time
import config


class Sonar:
    def __init__(self):
        self.trig = Pin(config.SONAR_TRIG, Pin.OUT, value=0)
        self.echo = Pin(config.SONAR_ECHO, Pin.IN)

    def distancia_mm(self, limite_mm=1000):
        """Distância em mm, ou None se não houve eco dentro do limite."""
        self.trig.value(0)
        time.sleep_us(2)
        self.trig.value(1)
        time.sleep_us(10)
        self.trig.value(0)
        t = time_pulse_us(self.echo, 1, int(limite_mm * 2 / 0.343) + 500)
        if t < 0:
            return None
        return t * 0.343 / 2
