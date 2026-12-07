# Recetor VS1838B ligado ao RX da UART0. A saída do VS1838B está em ALTO sem sinal
# (como a linha de repouso da UART) e vai a BAIXO com portadora de 38 kHz, por isso
# liga diretamente, sem inverter.
from machine import UART, Pin
import time
import config
from ir_calc import DescodificadorIR


class ArranqueIR:
    def __init__(self):
        self.uart = UART(0, config.IR_BAUD, tx=Pin(config.IR_TX_NAO_USADO),
                         rx=Pin(config.IR_RX, Pin.IN, Pin.PULL_UP))
        self.desc = DescodificadorIR()

    def processar(self):
        """Lê tudo o que chegou. Devolve True quando já pode arrancar."""
        pronto = False
        while self.uart.any():
            pronto = self.desc.receber(self.uart.read(1)[0])
        return pronto or (self.desc.partida and len(self.desc.ordem) == 4)

    def esperar_partida(self, ao_ping=None, limite_ms=None, tempo_ordem_ms=300):
        """Bloqueia até receber 'W'. ao_ping() é chamado a cada 'U' (para piscar/apitar)."""
        inicio = time.ticks_ms()
        pings = self.desc.pings
        while True:
            self.processar()
            if self.desc.pings != pings:
                pings = self.desc.pings
                if ao_ping:
                    ao_ping()
            if self.desc.partida:
                # dar tempo aos 4 bytes da ordem (4 bytes a 2400 baud = ~17 ms)
                t0 = time.ticks_ms()
                while len(self.desc.ordem) < 4 and time.ticks_diff(time.ticks_ms(), t0) < tempo_ordem_ms:
                    self.processar()
                return self.desc.ordem
            if limite_ms is not None and time.ticks_diff(time.ticks_ms(), inicio) > limite_ms:
                return None
            time.sleep_ms(2)
