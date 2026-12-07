"""Substituto do módulo machine (Raspberry Pi Pico + Pico4Drive) ligado ao mundo simulado."""
import ligacao
import config

_pinos = {}          # gpio -> valor de saída
_duty = {}           # gpio -> duty_u16
_irqs = {}           # gpio -> (Pin, função)
_enc_contados = {}   # roda -> contagens já entregues
_MAX = 65535


def _drv(i):
    a, b = config.DRV_PINOS[i]
    da, db = _duty.get(a, _MAX), _duty.get(b, _MAX)
    if db >= _MAX and da < _MAX:
        return (_MAX - da) / _MAX
    if da >= _MAX and db < _MAX:
        return -(_MAX - db) / _MAX
    return 0.0


def _atualizar_motores():
    m = ligacao.mundo
    e = _drv(config.DRV_MOTOR_ESQ)
    d = _drv(config.DRV_MOTOR_DIR)
    # a ligação física "certa" é a que os testes t01 encontram: o firmware inverte o que for preciso
    m.cmd_l = -e if config.INVERTE_ESQ else e
    m.cmd_r = -d if config.INVERTE_DIR else d
    m.atualizar_iman(_drv(config.DRV_IMAN))


class Pin:
    IN, OUT = 0, 1
    PULL_UP, PULL_DOWN = 1, 2
    IRQ_RISING, IRQ_FALLING = 1, 2

    def __init__(self, n, modo=None, pull=None, value=None):
        self.n = n
        if value is not None:
            _pinos[n] = value

    def value(self, v=None):
        if v is not None:
            _pinos[self.n] = v
            return None
        if self.n in (config.MICRO_ESQ, config.MICRO_DIR):
            esq, dir_ = ligacao.mundo.microswitches()
            premido = esq if self.n == config.MICRO_ESQ else dir_
            return 0 if premido else 1
        return _pinos.get(self.n, 0)

    def toggle(self):
        _pinos[self.n] = 1 - _pinos.get(self.n, 0)

    def irq(self, handler=None, trigger=None, **k):
        # só os encoders usam interrupções: o simulador chama-as quando a roda anda
        _irqs[self.n] = (self, handler)

    def init(self, *a, **k):
        pass


class PWM:
    def __init__(self, pin, freq=None, duty_u16=None):
        self.n = pin.n

    def freq(self, f=None):
        return 20000

    def duty_u16(self, d=None):
        if d is None:
            return _duty.get(self.n, 0)
        _duty[self.n] = d
        _atualizar_motores()

    def deinit(self):
        pass


def _mux_canal():
    a, b, c = config.MUX_PINOS
    return _pinos.get(a, 0) | (_pinos.get(b, 0) << 1) | (_pinos.get(c, 0) << 2)


class ADC:
    def __init__(self, n):
        self.n = n

    def read_u16(self):
        ligacao.avancar(ligacao.CUSTO_ADC_S)
        if self.n == config.MUX_ADC:
            chave = ("mux", _mux_canal())
        else:
            chave = ("adc", self.n)
        for qual, entradas in (("frente", config.LINHA_FRENTE), ("tras", config.LINHA_TRAS)):
            if chave in entradas:
                return ligacao.mundo.sensor_linha(qual, entradas.index(chave))
        return 0


class UART:
    """UART1 = AVR da Pico4Drive (bateria e botão). UART0 = recetor IR da prova."""

    def __init__(self, uid, baud=9600, tx=None, rx=None, **k):
        self.uid = uid
        self.fila = []
        self.proximo = 0.0
        self.partida_enviada = False

    def _encher(self):
        t = ligacao.agora()
        m = ligacao.mundo
        if self.uid == 1:
            while self.proximo <= t:
                b = max(0, min(127, int((m.bateria_mv - 4800) / 50)))
                self.fila.append(b << 1)
                self.proximo += 0.02
        else:
            ir = getattr(m, "ir", None)
            if ir is None:
                return
            while self.proximo <= t:
                self.fila.append(ord("U"))
                self.proximo += 0.5
            if not self.partida_enviada and t >= ir["partida_s"]:
                self.fila += [ord("W")] + [ord(c) for c in ir["ordem"]]
                self.partida_enviada = True

    def any(self):
        self._encher()
        return len(self.fila)

    def read(self, n=1):
        self._encher()
        out, self.fila = self.fila[:n], self.fila[n:]
        if self.uid == 0:
            ligacao.avancar(0.0042 * len(out))     # 1 byte a 2400 baud
        return bytes(out)


def time_pulse_us(pin, nivel, limite_us):
    d = ligacao.mundo.sonar_mm()
    if d is None:
        ligacao.avancar(limite_us / 1e6)
        return -1
    us = d * 2 / 0.343
    ligacao.avancar(us / 1e6)
    return int(us)


def _encoders():
    """Gera as transições do canal A dos encoders conforme a roda andou (chamado a cada passo)."""
    if not getattr(config, "USAR_ENCODERS", False):
        return
    m = ligacao.mundo
    por_mm = config.ENC_CONTAGENS_VOLTA / (3.14159265 * config.RODA_DIAMETRO_MM)
    for nome, pinos, mm, inv in (("e", config.ENC_ESQ, m.roda_l_mm, config.ENC_INVERTE_ESQ),
                                 ("d", config.ENC_DIR, m.roda_r_mm, config.ENC_INVERTE_DIR)):
        a, b = pinos
        if a not in _irqs:
            continue
        total = int(mm * por_mm)
        feitas = _enc_contados.get(nome, 0)
        passo = 1 if total > feitas else -1
        while feitas != total:
            feitas += passo
            _pinos[a] = 1 - _pinos.get(a, 0)
            # para a frente A == B depois da transição (convenção do firmware)
            _pinos[b] = _pinos[a] if passo > 0 else 1 - _pinos[a]
            pino, f = _irqs[a]
            f(pino)
        _enc_contados[nome] = feitas
