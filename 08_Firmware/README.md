# Firmware RF27 (MicroPython · Raspberry Pi Pico + Pico4Drive)

> [!IMPORTANT]
> Este código ainda **não foi testado num robô**. A lógica que não precisa de hardware (mapa, planeador, protocolo IR, cálculo da linha) tem testes que correm no PC. O resto segue a biblioteca oficial da Pico4Drive, mas tem de ser verificado peça a peça com os testes da pasta `testes/`.

## Instalar

1. Instalar o MicroPython no Pico: carregar no BOOTSEL, ligar o USB e copiar o `.uf2` do [site oficial](https://micropython.org/download/RPI_PICO/).
2. Instalar o [Thonny](https://thonny.org/) no PC (Windows) e escolher o intérprete "MicroPython (Raspberry Pi Pico)".
3. Copiar a pasta `lib/` para `/lib` no Pico, e `config.py` e `main.py` para a raiz.
4. Os testes da pasta `testes/` abrem-se no Thonny e correm com F5, sem os copiar.

## Ordem dos testes

| # | Ficheiro | O que confirma | O que muda em `config.py` |
|---|---|---|---|
| 1 | `t01_motores.py` (robô no ar) | Sentido de cada motor, íman e leitura da bateria | `INVERTE_ESQ`, `INVERTE_DIR`, `IMAN_PWM` |
| 2 | `t02_linha.py` | Os 10 canais leem e mudam no preto | `LINHA_PRETO_ALTO`, ordem em `LINHA_FRENTE/TRAS` |
| 3 | `t03_ir.py` | O recetor IR recebe `U` e `W` | `IR_RX` |
| 4 | `t04_garra.py` | Microswitches e íman | `MICRO_ESQ/DIR` |
| 5 | `t05_sonar.py` | Distância do HC-SR04 | — |
| 6 | `main.py` modo 1 | Calibração da linha (guarda `calib_linha.json`) | — |
| 7 | `t07_velocidade.py` | Velocidade real | `VEL_MM_S_A_1` |
| 8 | `t06_seguir_linha.py` | Seguir linha e rodar 90° | `KP`, `KD`, `VEL_*`, `DIST_SENSOR_*` |
| 9 | `main.py` modo 3 | Ronda 1 completa, sem IR | `ESTADO_INICIAL` em `main.py` |

`main.py`: carregar no botão ON da Pico4Drive **N vezes** e esperar 2 s. 1 = calibrar, 2 = ver sensores, 3 = ronda 1 de treino, 4 = competição (espera o `W` por IR).

## Estrutura

```text
config.py          pinos, velocidades, PID, geometria (tudo o que é PROVISORIO está aqui)
main.py            menu pelo botão ON e ronda 1
lib/p4d.py         Pico4Drive: pontes H, multiplexer + ADC, bateria e botão (via AVR)
lib/linha.py       2 sensores de linha + calibração guardada em JSON
lib/linha_calc.py  contas da linha (sem hardware)
lib/ir_arranque.py recetor VS1838B na UART0 a 2400 baud
lib/ir_calc.py     protocolo W/U/w/u/o (sem hardware)
lib/garra.py       eletroíman + microswitches
lib/sonar.py       HC-SR04
lib/encoders.py    encoders opcionais
lib/sinais.py      buzzer e LED
lib/movimento.py   seguir linha (frente/trás), rodar, aproximar e empurrar a caixa
lib/mapa.py        grafo da pista com as coordenadas do ficheiro oficial (sem hardware)
lib/planeador.py   rotas (Dijkstra) e ordem das caixas na ronda 1 (sem hardware)
lib/executor.py    executa o plano no robô
testes/            um teste por componente, para o Thonny
testes_pc/         testes da lógica no PC:  python testes_pc/test_logica.py
```

## Decisões importantes

- **Navegar por cruzamentos, não por tempo.** O planeador produz ações como `seguir T2`, `rodar +1`, `recuar M1`. Cada `seguir` termina quando o sensor vê um cruzamento, e depois o robô avança a distância sensor→eixo para rodar em cima do cruzamento.
- **Andar para trás** usa o sensor de trás. Para o robô corrigir para o lado certo, o sinal da correção inverte-se: ver `Movimento._passo_pd`.
- **Bateria:** o PWM é multiplicado por `7400 / bateria_mV`, para o robô andar à mesma velocidade com a bateria cheia ou gasta.
- **Arranque IR:** a saída do VS1838B está em alto quando não há sinal, tal como a linha de repouso da UART. Liga diretamente ao GP1, sem inversor.
- **Pinos em falta:** as UART do MicroPython exigem um pino TX. A UART1 do AVR usa GP20 como TX "falso", que é logo devolvido ao multiplexer. A UART0 do IR usa GP0, que fica sem ligação.

- **Encoders (`USAR_ENCODERS`):** com eles, o robô anda as distâncias curtas (centrar no cruzamento) por contagem, trava perto do fim e roda no lugar sem fugir do cruzamento, mesmo com motores diferentes. Sem eles (`False`) tudo funciona por tempo, com `VEL_MM_S_A_1` medido no t07.
- **Acerto automático dos motores:** enquanto segue a linha, o robô aprende qual motor é mais fraco e compensa em todos os movimentos.
- **Simulador:** `09_Simulador` corre este firmware sem alterações numa pista virtual. Ver `09_Simulador/README.md` e `REGISTO.md`.

## Por fazer

- Rondas 2 e 3: máquinas (tempo de processamento), prioridades por cor e bónus da docking station.
- Encoders também em `empurrar_ate_fundo` (parar quando as rodas param), que por agora usa tempo.
- Ligar ao SimTwo por *hardware-in-the-loop*, para testar com a física do SimTwo.
