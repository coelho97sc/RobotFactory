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
    ao_fim_de_acao = None        # função opcional (registo/depuração no simulador)

    def __init__(self, mov, garra, sinais, estado):
        self.mov = mov
        self.garra = garra
        self.sinais = sinais
        self.no, self.frente = estado

    def executar(self, acoes):
        em_movimento = False     # True = o robô passou o último cruzamento sem parar
        for i, (tipo, arg) in enumerate(acoes):
            if tipo == "seguir":
                if mapa.e_ranhura(arg):
                    self.mov.aproximar_ate_tocar() if not self.garra.ligado else self.mov.empurrar_ate_fundo()
                    em_movimento = False
                else:
                    # Se a seguir vem outro "seguir" pela mesma linha, não vale a pena parar no
                    # meio do cruzamento: passa por cima dele a andar.
                    seguinte = acoes[i + 1] if i + 1 < len(acoes) else None
                    passa = (seguinte is not None and seguinte[0] == "seguir"
                             and not mapa.e_ranhura(seguinte[1]))
                    self.mov.seguir_ate_cruzamento(centrar=not passa, sair_primeiro=em_movimento)
                    em_movimento = passa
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
            if self.ao_fim_de_acao:
                self.ao_fim_de_acao((tipo, arg))
        return self.no, self.frente
