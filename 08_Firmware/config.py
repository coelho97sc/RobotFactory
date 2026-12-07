# Configuração do robô RF27 (MicroPython, Raspberry Pi Pico + Pico4Drive).
# TUDO o que depende do robô real está aqui. Valores marcados PROVISORIO
# têm de ser confirmados com as peças e com testes.

# ---------- Pico4Drive (fixo na placa, confirmado pela biblioteca oficial) ----------
# Pontes H DRV8212P: DRV1 = GP10/GP11, DRV2 = GP12/GP13, DRV3 = GP14/GP15, DRV4 = GP16/GP17
DRV_PINOS = ((10, 11), (12, 13), (14, 15), (16, 17))
PWM_FREQ = 20000              # 20 kHz, como na biblioteca oficial
MUX_PINOS = (18, 19, 20)      # seleção do multiplexer 74HC4051 (A, B, C)
MUX_ADC = 28                  # saída do multiplexer -> ADC2
TINY_RX = 21                  # UART1 RX: o AVR envia bateria + botão ON a 115200

# ---------- Ligações escolhidas por nós (PROVISORIO: confirmar no esquema) ----------
DRV_MOTOR_ESQ = 0             # DRV1
DRV_MOTOR_DIR = 1             # DRV2
DRV_IMAN = 2                  # DRV3
INVERTE_ESQ = False           # trocar se o motor andar ao contrário
INVERTE_DIR = True

IR_RX = 1                     # GP1 = UART0 RX <- VS1838B
IR_TX_NAO_USADO = 0           # a UART precisa de um pino TX; GP0 fica livre/sem ligação
IR_BAUD = 2400

ENC_ESQ = (2, 3)              # (A, B) opcional
ENC_DIR = (6, 7)
USAR_ENCODERS = True          # False se os motores não tiverem encoder (anda por tempo)
ENC_INVERTE_ESQ = False       # acertar com testes/t07 se a contagem andar ao contrário
ENC_INVERTE_DIR = False
ENC_CONTAGENS_VOLTA = 960     # contagens por volta da RODA (FIT0458 120:1, canal A nas 2 transições). PROVISORIO: medir
RODA_DIAMETRO_MM = 66.0
MICRO_ESQ = 4                 # microswitches para GND, com pull-up interno
MICRO_DIR = 5
SONAR_TRIG = 8
SONAR_ECHO = 9                # ATENÇÃO: echo do HC-SR04 é 5 V -> divisor ou HC-SR04P
BUZZER = 22

# ---------- Sensores de linha (2 x Waveshare Tracker, 5 canais) ----------
# Cada entrada: ("mux", canal) ou ("adc", gpio). Ordem: da esquerda para a direita
# vista de CIMA do robô, com o robô virado para a frente.
LINHA_FRENTE = (("mux", 0), ("mux", 1), ("mux", 2), ("mux", 3), ("mux", 4))
LINHA_TRAS = (("mux", 5), ("mux", 6), ("mux", 7), ("adc", 26), ("adc", 27))
LINHA_PASSO_MM = 16.0         # distância entre sensores do Tracker (fabricante)
LINHA_PRETO_ALTO = False      # PROVISORIO: True se a leitura SOBE em cima do preto
LINHA_LARGURA_MM = 24.0       # regras oficiais
LINHA_LIMIAR = 0.5            # depois de normalizar 0 (branco) .. 1 (preto)
CRUZAMENTO_MIN_SENSORES = 4   # quantos sensores pretos ao mesmo tempo = cruzamento

# ---------- Movimento (PROVISORIO: afinar na pista) ----------
PWM_MAX = 0.70                # TT são de 3-6 V e a bateria 2S chega a 8,4 V
BATERIA_REF_MV = 7400         # a compensação mantém o robô igual com a bateria a descer
VEL_SEGUIR = 0.60            # simulador: 0.70 com KP 0.02 e KD 0.09 também dá 20/20 e poupa ~7 s. Experimentar só depois de tudo funcionar no real
VEL_RODAR = 0.50
TEMPO_CENTRAR_RODAR_MS = 400
TOL_CENTRAR_RODAR_MM = 3.0
VEL_RODAR_FINAL = 0.25        # abranda no fim da rotação (quando a ponta do sensor vê a linha)
VEL_APROXIMAR = 0.30
VEL_ALINHAR = 0.35             # endireitar contra a caixa quando só um microswitch toca
KP = 0.015                    # por mm de erro
KD = 0.050
ACERTO_MOTORES_INICIAL = 0.0   # >0 = motor esquerdo mais fraco. Aprende sozinho a seguir linha
ACERTO_GANHO = 0.01            # rapidez da aprendizagem (por ciclo de controlo)
ACERTO_MAX = 0.25
ACERTO_ERRO_MAX_MM = 6.0       # só aprende com a linha quase centrada
ANDAR_KP = 0.012               # com encoders: abranda nos últimos ~50 mm (PWM por mm que falta)
VEL_MIN_ANDAR = 0.28          # abaixo de ~0.15 os TT nem arrancam (zona morta). PROVISORIO: medir
ENC_KP = 0.004                 # por contagem de diferença entre rodas (andar e rodar a direito)
CICLO_MS = 5                  # 200 Hz

# ---------- Eletroíman ----------
IMAN_PWM = 0.70               # PROVISORIO: depende da tensão do íman (ver README)

# ---------- Pista ----------
DOCKING = False               # começar na docking station (bónus na ronda 3)

# ---------- Geometria (PROVISORIO: medir no robô montado) ----------
DIST_SENSOR_FRENTE_EIXO_MM = 61.0   # do centro do sensor da frente ao eixo das rodas
DIST_SENSOR_TRAS_EIXO_MM = 61.0    # igual ao CAD V3 (10_RF27_V3)
TEMPO_PARAGEM_MS = 60                # o robô ainda anda ~v x isto depois de parar. PROVISORIO: medir
VEL_MM_S_A_1 = 380.0                # estimado (FIT0458 160 rpm, roda 66 mm, igual ao simulador). MEDIR com testes/t07
TEMPO_MAX_TROCO_MS = 6000           # se não aparecer cruzamento neste tempo -> erro
