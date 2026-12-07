# Executa a lista de ações do planeador no robô real.
import mapa


def linhas_ao_rodar(no, frente, k):
    """Quantas linhas o sensor da frente atravessa ao rodar k x 90 graus em 'no'
    (conta a linha de chegada). Puro: testado no PC."""
    passo = 1 if k > 0 else -1
    voltas = 2 if k == 2 else 1
    direcoes = set(d for _, d, _ in mapa.VIZINHOS[no])
    n = 0
    d = frente
    for _ in range(voltas):
        d = (d + passo) % 4
        if d in direcoes:
            n += 1
    return max(n, 1)


class Executor:
    def __init__(self, mov, garra, sinais, estado):
        self.mov = mov
        self.garra = garra
        self.sinais = sinais
        self.no, self.frente = estado

    def executar(self, acoes):
        for tipo, arg in acoes:
            if tipo == "seguir":
                if mapa.e_ranhura(arg):
                    self.mov.aproximar_ate_tocar() if not self.garra.ligado else self.mov.empurrar_ate_fundo()
                else:
                    self.mov.seguir_ate_cruzamento()
                self.no = arg
            elif tipo == "recuar":
                self.mov.recuar_ate_cruzamento()
                self.no = arg
            elif tipo == "rodar":
                self.mov.rodar(arg, linhas_ao_rodar(self.no, self.frente, arg))
                self.frente = (self.frente + (2 if arg == 2 else arg)) % 4
            elif tipo == "agarrar":
                self.garra.ligar()
                self.sinais.bip(40)
            elif tipo == "largar":
                self.garra.desligar()
                self.sinais.bip(40)
            else:
                raise ValueError(tipo)
        return self.no, self.frente
