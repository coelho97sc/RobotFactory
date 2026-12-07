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
        # Acerto automático de motores: dois motores TT nunca andam igual. Enquanto segue
        # a linha, a correção média do PD mostra qual é o mais fraco; esse valor passa a
        # ser aplicado em TODOS os movimentos (também ao rodar e ao andar sem linha).
        self.acerto = config.ACERTO_MOTORES_INICIAL

    # ---------- motores ----------
    def motores(self, esq, dir_):
        esq *= 1.0 + self.acerto
        dir_ *= 1.0 - self.acerto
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

    def _zerar_enc(self):
        if self.enc:
            self.enc[0].zerar()
            self.enc[1].zerar()

    def _rodar_equilibrado(self, s, v):
        """Roda no lugar. Com encoders, mantém as duas rodas a andar o mesmo (em sentidos
        opostos) para o robô não fugir do cruzamento quando um motor é mais fraco."""
        k = 0.0
        if self.enc:
            # a rodar no lugar, uma roda anda +n e a outra -n: a soma tem de ficar em 0.
            # Se a soma for positiva o centro está a fugir para a frente -> puxa as duas para trás.
            k = config.ENC_KP * (self.enc[0].contagem + self.enc[1].contagem)
            k = max(-0.1, min(0.1, k))
        self.motores(s * v - k, -s * v - k)

    def _andar_mm(self, mm, vel):
        """Anda a direito uma distância curta (sem seguir linha).
        Com encoders: conta as voltas das rodas e mantém as duas iguais. Sem encoders: por tempo."""
        s = 1 if mm >= 0 else -1
        # o robô não pára logo: desconta o que anda depois de cortar os motores
        if not self.enc:
            t = abs(mm) / (config.VEL_MM_S_A_1 * vel) * 1000 - config.TEMPO_PARAGEM_MS
            self.motores(s * vel, s * vel)
            time.sleep_ms(max(0, int(t)))
            self.parar()
            return
        por_mm = config.ENC_CONTAGENS_VOLTA / (3.14159 * config.RODA_DIAMETRO_MM)
        alvo = abs(mm) * por_mm
        self._zerar_enc()
        t0 = time.ticks_ms()
        limite = 3000 + abs(mm) / (config.VEL_MM_S_A_1 * vel) * 2000
        antes, t_antes = 0.0, t0
        while True:
            ce, cd = abs(self.enc[0].contagem), abs(self.enc[1].contagem)
            agora = time.ticks_ms()
            feito = (ce + cd) / 2
            dt = time.ticks_diff(agora, t_antes)
            v = (feito - antes) / dt if dt > 0 else 0.0     # contagens por ms
            antes, t_antes = feito, agora
            if feito + v * config.TEMPO_PARAGEM_MS >= alvo or time.ticks_diff(agora, t0) > limite:
                break
            # trava ao chegar perto: pára quase parado e no sítio certo (não depende da inércia)
            falta_mm = (alvo - feito) / por_mm
            vv = min(vel, max(config.VEL_MIN_ANDAR, falta_mm * config.ANDAR_KP))
            k = config.ENC_KP * (ce - cd)       # esquerda adiantada -> abranda-a
            k = max(-0.1, min(0.1, k))
            self.motores(s * (vv - k), s * (vv + k))
            time.sleep_ms(config.CICLO_MS)
        self.parar()

    # ---------- seguir linha ----------
    def _passo_pd(self, sensor, vel, tras, estado):
        lido = sensor.posicao()
        erro = lido
        if erro is None:
            # sem linha ou em cima de um cruzamento: mantém o último erro conhecido
            erro = estado["ultimo"]
        d = erro - estado["ultimo"]
        estado["ultimo"] = erro
        corr = config.KP * erro + config.KD * d
        if lido is not None and abs(erro) < config.ACERTO_ERRO_MAX_MM:
            # linha quase centrada: a correção que sobra é culpa dos motores -> aprende
            a = self.acerto + config.ACERTO_GANHO * corr / vel
            lim = config.ACERTO_MAX
            self.acerto = -lim if a < -lim else (lim if a > lim else a)
        if not tras:
            self.motores(vel + corr, vel - corr)
        else:
            # a andar para trás o sensor de trás vai à frente; ver README para a dedução do sinal
            self.motores(-vel - corr, -vel + corr)

    def seguir_ate_cruzamento(self, tras=False, vel=None, ignorar_ms=0, centrar=True, sair_primeiro=False):
        """Segue a linha até o sensor da frente (ou de trás) ver um cruzamento.
        Não é preciso ignorar o cruzamento de partida: o sensor que vai à frente já está 61 mm à frente dele.
        centrar=True avança mais um pouco para o eixo das rodas ficar em cima do cruzamento."""
        vel = config.VEL_SEGUIR if vel is None else vel
        sensor = self.linhas.tras if tras else self.linhas.frente
        estado = {"ultimo": 0.0}
        t0 = time.ticks_ms()
        if sair_primeiro:
            # o sensor ainda está em cima do cruzamento anterior (passou sem parar): ignora
            # cruzamentos enquanto anda a largura da linha + margem (os cruzamentos estão a 150 mm)
            t_sair = (config.LINHA_LARGURA_MM + 25) / (config.VEL_MM_S_A_1 * vel) * 1000
            ignorar_ms = max(ignorar_ms, int(t_sair))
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
            # o sensor dá o cruzamento logo na borda da linha, meia largura antes do meio
            dist += config.LINHA_LARGURA_MM / 2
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
        self._zerar_enc()
        self._rodar_equilibrado(s, vel)
        devagar = False
        while vistas < linhas_a_passar:
            self.linhas.ler()
            norm = self.linhas.frente.norm
            centro = norm[len(norm) // 2]
            preto = centro >= config.LINHA_LIMIAR
            dt = time.ticks_diff(time.ticks_ms(), t0)
            # Na última linha: quando um sensor da ponta a vê, abranda para não passar do ponto
            # (a alta velocidade o robô parava ~10° depois da linha).
            if (not devagar and dt > ignorar_ms and vistas == linhas_a_passar - 1
                    and not em_linha and max(norm) >= config.LINHA_LIMIAR):
                devagar = True
            if dt > ignorar_ms and preto and not em_linha:
                vistas += 1
            em_linha = preto
            if dt > config.TEMPO_MAX_TROCO_MS:
                self.parar()
                raise ErroMovimento("linha não encontrada ao rodar")
            self._rodar_equilibrado(s, config.VEL_RODAR_FINAL if devagar else vel)
            time.sleep_ms(config.CICLO_MS)
        # O sensor do centro vê o preto logo na borda da linha (~11° antes do meio, a linha tem
        # 24 mm). Continua devagar até a linha ficar centrada (ou passar o centro).
        t1 = time.ticks_ms()
        inicio = None
        while time.ticks_diff(time.ticks_ms(), t1) < config.TEMPO_CENTRAR_RODAR_MS:
            self._rodar_equilibrado(s, config.VEL_RODAR_FINAL)
            self.linhas.ler()
            p = self.linhas.frente.posicao()
            if p is not None:
                if inicio is None:
                    inicio = p
                if abs(p) <= config.TOL_CENTRAR_RODAR_MM or (p > 0) != (inicio > 0):
                    break
            time.sleep_ms(config.CICLO_MS)
        self.parar()

    # ---------- ranhuras ----------
    def aproximar_ate_tocar(self, limite_ms=4000):
        """Entra na ranhura devagar a seguir a linha até os dois microswitches tocarem na caixa.
        Se só um tocar, o robô está torto: roda só a roda do outro lado para endireitar."""
        estado = {"ultimo": 0.0}
        t0 = time.ticks_ms()
        while True:
            e, d = self.garra.toque()
            if e and d:
                break
            if time.ticks_diff(time.ticks_ms(), t0) > limite_ms:
                self.parar()
                raise ErroMovimento("não encontrou a caixa")
            # Só um toca: o robô está torto. Em vez de empurrar o outro lado para a frente
            # (o íman bate na caixa encostada ao fundo e o robô fica preso), recua a roda
            # do lado que tocou: o robô endireita-se a afastar-se da caixa.
            if e:
                self.motores(-config.VEL_ALINHAR, 0.0)
            elif d:
                self.motores(0.0, -config.VEL_ALINHAR)
            else:
                self.linhas.ler()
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
