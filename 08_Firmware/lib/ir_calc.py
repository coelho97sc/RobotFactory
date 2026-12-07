# Protocolo de arranque por infravermelho (regulamento RaF Lite 2027, secção 8.1).
# 'U' = ping a cada 500 ms; 'W' = partida, seguida de 4 bytes com a ordem das peças
# da esquerda para a direita: 'w' = vermelha, 'u' = verde, 'o' = azul.
# Sem hardware: testado no PC.

CORES = {ord("w"): "vermelha", ord("u"): "verde", ord("o"): "azul"}


class DescodificadorIR:
    def __init__(self):
        self.pings = 0
        self.partida = False
        self.ordem = []
        self._a_ler_ordem = False

    def receber(self, byte):
        """Processa um byte. Devolve True quando a partida e as 4 cores estão completas."""
        if self.partida and len(self.ordem) == 4:
            return True
        if byte == ord("U"):
            self.pings += 1
        elif byte == ord("W"):
            self.partida = True
            self._a_ler_ordem = True
            self.ordem = []
        elif self._a_ler_ordem and byte in CORES:
            self.ordem.append(CORES[byte])
        # qualquer outro byte é ruído e é ignorado
        return self.partida and len(self.ordem) == 4
