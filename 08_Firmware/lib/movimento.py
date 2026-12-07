# Movimentos básicos: seguir linha (frente e trás), rodar no cruzamento, aproximar da ranhura.
# Convenções: posição da linha em mm, positiva = linha à DIREITA do robô (vista de cima).
# rodar(+1) = 90 graus para a direita (sentido dos ponteiros do relógio).
import time
import config


class ErroMovimento(Exception):
    pass


class Movimento:
    def __init__(self, p4d, linhas, garra, encoders=None):
        self.p4d = p4d
        self.linhas = linhas
        self.garra = garra
        self.enc = encoders          # (esq, dir) ou None

    # ---------- motores ----------
    def motores(self, esq, dir_):
        f = self.p4d.fator_bateria() * config.PWM_MAX
        esq *= f
        dir_ *= f
        if config.INVERTE_ESQ:
            esq = -esq
        if config.INVERTE_DIR:
            dir_ = -dir_
        self.p4d.ponte(config.DRV_MOTOR_ESQ, esq)
        self.p4d.ponte(config.DRV_MOTOR_DIR, dir_)

    def parar(self):
        self.motores(0.0, 0.0)

    def _andar_mm(self, mm, vel):
        """Anda a direito uma distância curta (sem seguir linha). Usa tempo; TODO encoders."""
        t = abs(mm) / (config.VEL_MM_S_A_1 * vel) * 1000
        s = 1 if mm >= 0 else -1
        self.motores(s * vel, s * vel)
        time.sleep_ms(int(t))
        self.parar()

    # ---------- seguir linha ----------
    def _passo_pd(self, sensor, vel, tras, estado):
        erro = sensor.posicao()
        if erro is None:
            erro = estado["ultimo"]            # perdeu a linha: continua a corrigir para o mesmo lado
        d = erro - estado["ultimo"]
        estado["ultimo"] = erro
        corr = config.KP * erro + config.KD * d
        if not tras:
            self.motores(vel + corr, vel - corr)
        else:
            # a andar para trás o sensor de trás vai à frente; ver README para a dedução do sinal
            self.motores(-vel - corr, -vel + corr)

    def seguir_ate_cruzamento(self, tras=False, vel=None, ignorar_ms=250, centrar=True):
        """Segue a linha até o sensor da frente (ou de trás) ver um cruzamento.
        centrar=True avança mais um pouco para o eixo das rodas ficar em cima do cruzamento."""
        vel = config.VEL_SEGUIR if vel is None else vel
        sensor = self.linhas.tras if tras else self.linhas.frente
        estado = {"ultimo": 0.0}
        t0 = time.ticks_ms()
        while True:
            self.p4d.atualizar()
            self.linhas.ler()
            dt = time.ticks_diff(time.ticks_ms(), t0)
            if dt > ignorar_ms and sensor.cruzamento():
                break
            if dt > config.TEMPO_MAX_TROCO_MS:
                self.parar()
                raise ErroMovimento("cruzamento não encontrado")
            self._passo_pd(sensor, vel, tras, estado)
            time.sleep_ms(config.CICLO_MS)
        if centrar:
            dist = config.DIST_SENSOR_TRAS_EIXO_MM if tras else config.DIST_SENSOR_FRENTE_EIXO_MM
            self._andar_mm(-dist if tras else dist, vel)
        self.parar()

    # ---------- rodar ----------
    def rodar(self, k, linhas_a_passar=1, ignorar_ms=300):
        """Roda no lugar até o sensor da frente apanhar a linha 'linhas_a_passar' vezes."""
        s = 1 if k > 0 else -1
        vel = config.VEL_RODAR
        vistas = 0
        em_linha = True
        t0 = time.ticks_ms()
        self.motores(s * vel, -s * vel)
        while vistas < linhas_a_passar:
            self.linhas.ler()
            centro = self.linhas.frente.norm[len(self.linhas.frente.norm) // 2]
            preto = centro >= config.LINHA_LIMIAR
            dt = time.ticks_diff(time.ticks_ms(), t0)
            if dt > ignorar_ms and preto and not em_linha:
                vistas += 1
            em_linha = preto
            if dt > config.TEMPO_MAX_TROCO_MS:
                self.parar()
                raise ErroMovimento("linha não encontrada ao rodar")
            time.sleep_ms(config.CICLO_MS)
        self.parar()

    # ---------- ranhuras ----------
    def aproximar_ate_tocar(self, limite_ms=4000):
        """Entra na ranhura devagar a seguir a linha até os dois microswitches tocarem na caixa."""
        estado = {"ultimo": 0.0}
        t0 = time.ticks_ms()
        while not self.garra.encostado():
            self.linhas.ler()
            if time.ticks_diff(time.ticks_ms(), t0) > limite_ms:
                self.parar()
                raise ErroMovimento("não encontrou a caixa")
            self._passo_pd(self.linhas.frente, config.VEL_APROXIMAR, False, estado)
            time.sleep_ms(config.CICLO_MS)
        self.parar()

    def empurrar_ate_fundo(self, tempo_ms=1200):
        """Empurra a caixa até ao fundo da ranhura. PROVISORIO: por tempo; com encoders
        passa a ser 'até as rodas pararem'."""
        estado = {"ultimo": 0.0}
        t0 = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t0) < tempo_ms:
            self.linhas.ler()
            self._passo_pd(self.linhas.frente, config.VEL_APROXIMAR, False, estado)
            time.sleep_ms(config.CICLO_MS)
        self.parar()

    def recuar_ate_cruzamento(self):
        self.seguir_ate_cruzamento(tras=True)
