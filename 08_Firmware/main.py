# RF27: programa principal. Escolher o modo com o botão ON da Pico4Drive:
# carregar N vezes seguidas e esperar 2 s.
#   1 = calibrar sensores de linha (rodar o robô à mão por cima da linha durante 5 s)
#   2 = mostrar sensores na consola (Thonny)
#   3 = ronda 1 a partir de M1 virado a Norte, SEM esperar pelo IR (treino)
#   4 = competição: esperar o 'W' por infravermelho e fazer a ronda 1
import sys
sys.path.append("/lib")
import time
import config
from p4d import Pico4Drive
from linha import Linhas
from garra import Garra
from sinais import Sinais
from movimento import Movimento, ErroMovimento
from executor import Executor
import planeador
import mapa

p4d = Pico4Drive()
linhas = Linhas(p4d)
garra = Garra(p4d)
sinais = Sinais()
enc = None
if config.USAR_ENCODERS:
    from encoders import Encoder
    enc = (Encoder(config.ENC_ESQ, config.ENC_INVERTE_ESQ), Encoder(config.ENC_DIR, config.ENC_INVERTE_DIR))
mov = Movimento(p4d, linhas, garra, enc)

ESTADO_INICIAL = ("M1", mapa.N)     # PROVISORIO: onde o robô começa na zona verde


def escolher_modo():
    sinais.bips(1)
    contagem0 = p4d.botao_contagem
    ultimo = time.ticks_ms()
    while True:
        p4d.atualizar()
        if p4d.botao_contagem != contagem0:
            contagem0 = p4d.botao_contagem
            ultimo = time.ticks_ms()
            sinais.piscar()
        n = p4d.botao_contagem
        if n and time.ticks_diff(time.ticks_ms(), ultimo) > 2000:
            p4d.botao_contagem = 0
            return n
        time.sleep_ms(20)


def calibrar():
    sinais.bips(2)
    t0 = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), t0) < 5000:
        linhas.juntar_calibracao()
        time.sleep_ms(5)
    if linhas.calibracao_valida():
        linhas.guardar()
        sinais.bips(3)
    else:
        sinais.erro()
        print("calibração inválida: algum canal não viu branco e preto")


def mostrar():
    while True:
        p4d.atualizar()
        linhas.ler()
        print("F", ["%.2f" % v for v in linhas.frente.norm], linhas.frente.posicao(),
              "T", ["%.2f" % v for v in linhas.tras.norm], linhas.tras.posicao(),
              "bat", p4d.bateria_mv, "toque", garra.toque())
        time.sleep_ms(100)


def ronda1(esperar_ir):
    if esperar_ir:
        from ir_arranque import ArranqueIR
        ordem = ArranqueIR().esperar_partida(ao_ping=sinais.piscar)
        print("ordem das peças:", ordem)
    total, plano = planeador.ronda1(ESTADO_INICIAL)
    print("plano: %.1f s estimados" % total)
    ex = Executor(mov, garra, sinais, ESTADO_INICIAL)
    for origem, destino, acoes in plano:
        ex.executar(acoes)
    if config.DOCKING:
        pass   # TODO: voltar à docking station (bónus)
    sinais.bips(3)


def main():
    try:
        modo = escolher_modo()
        if modo == 1:
            calibrar()
        elif modo == 2:
            mostrar()
        elif modo == 3:
            ronda1(esperar_ir=False)
        elif modo == 4:
            ronda1(esperar_ir=True)
    except ErroMovimento as e:
        print("ERRO:", e)
        sinais.erro()
    finally:
        p4d.parar_tudo()


if __name__ == "__main__":
    main()
