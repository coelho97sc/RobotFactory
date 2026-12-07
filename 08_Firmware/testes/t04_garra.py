# Teste 4: carregar nos microswitches. Com os dois carregados o íman liga.
import sys; sys.path.append("/lib")
import time
from p4d import Pico4Drive
from garra import Garra

g = Garra(Pico4Drive())
while True:
    e, d = g.toque()
    if e and d and not g.ligado:
        g.ligar()
    elif not (e and d) and g.ligado:
        g.desligar()
    print("esq", e, "dir", d, "íman", g.ligado)
    time.sleep_ms(200)
