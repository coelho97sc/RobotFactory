# Driver da Pico4Drive em MicroPython.
# Traduzido da biblioteca oficial em C (github.com/pmarques-dev/pico4drive-library):
#  - 4 pontes H DRV8212P em GP10..GP17, PWM a 20 kHz;
#  - parado = os dois pinos em ALTO (travão, e mantém o driver acordado);
#  - para andar, um dos pinos passa a fazer PWM com o tempo em BAIXO proporcional à velocidade;
#  - multiplexer 74HC4051: canal em GP18..GP20, leitura no ADC de GP28;
#  - o AVR da placa envia por UART1 (RX = GP21, 115200) um byte com o botão ON (bit 0)
#    e a bateria: mV = (byte >> 1) * 50 + 4800;
#  - pôr GP21 em BAIXO desliga a placa.
from machine import Pin, PWM, ADC, UART
import time
import config

_MAX = 65535


class Ponte:
    """Uma ponte H. valor de -1.0 a 1.0; positivo = saída A mais alta que B."""

    def __init__(self, pinos):
        a, b = pinos
        # acordar o driver: os dois pinos em alto mais de 100 us (como na biblioteca)
        Pin(a, Pin.OUT, value=1)
        Pin(b, Pin.OUT, value=1)
        time.sleep_ms(1)
        self.a = PWM(Pin(a))
        self.b = PWM(Pin(b))
        self.a.freq(config.PWM_FREQ)
        self.b.freq(config.PWM_FREQ)
        self.definir(0.0)

    def definir(self, valor):
        if valor > 1.0:
            valor = 1.0
        elif valor < -1.0:
            valor = -1.0
        baixo = int(abs(valor) * _MAX)
        if valor >= 0:
            self.a.duty_u16(_MAX - baixo)
            self.b.duty_u16(_MAX)
        else:
            self.a.duty_u16(_MAX)
            self.b.duty_u16(_MAX - baixo)


class Pico4Drive:
    def __init__(self):
        self.pontes = [Ponte(p) for p in config.DRV_PINOS]
        # UART1 para o AVR. O MicroPython exige um pino TX: usamos GP20 e depois
        # devolvemos GP20 ao multiplexer (o AVR não precisa de receber nada).
        self._tiny = UART(1, 115200, tx=Pin(20), rx=Pin(config.TINY_RX, Pin.IN, Pin.PULL_UP))
        self._mux = [Pin(p, Pin.OUT, value=0) for p in config.MUX_PINOS]
        self._adc_mux = ADC(config.MUX_ADC)
        self._adc_direto = {}
        self._canal = -1
        self.bateria_mv = config.BATERIA_REF_MV
        self.botao = 0
        self.botao_contagem = 0

    # ---------- motores / íman ----------
    def ponte(self, indice, valor):
        self.pontes[indice].definir(valor)

    def parar_tudo(self):
        for p in self.pontes:
            p.definir(0.0)

    # ---------- entradas analógicas (0..65535) ----------
    def ler_mux(self, canal):
        if canal != self._canal:
            self._mux[0].value(canal & 1)
            self._mux[1].value((canal >> 1) & 1)
            self._mux[2].value((canal >> 2) & 1)
            self._canal = canal
            time.sleep_us(10)          # tempo de estabilização, como na biblioteca
        return self._adc_mux.read_u16()

    def ler_direto(self, gpio):
        adc = self._adc_direto.get(gpio)
        if adc is None:
            adc = ADC(gpio)
            self._adc_direto[gpio] = adc
        return adc.read_u16()

    def ler(self, entrada):
        tipo, n = entrada
        return self.ler_mux(n) if tipo == "mux" else self.ler_direto(n)

    # ---------- bateria e botão ON ----------
    def atualizar(self):
        """Chamar pelo menos a cada 0,6 s."""
        while self._tiny.any():
            c = self._tiny.read(1)[0]
            estado = c & 1
            if estado and not self.botao:
                self.botao_contagem += 1
            self.botao = estado
            self.bateria_mv = (c >> 1) * 50 + 4800

    def fator_bateria(self):
        """Multiplicador do PWM para o robô andar igual com a bateria cheia ou gasta."""
        mv = self.bateria_mv if self.bateria_mv > 5000 else config.BATERIA_REF_MV
        return config.BATERIA_REF_MV / mv

    def desligar(self):
        self.parar_tudo()
        Pin(config.TINY_RX, Pin.OUT, value=0)
        while True:
            time.sleep_ms(100)
