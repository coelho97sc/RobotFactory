# Teste 6: seguir a linha até ao próximo cruzamento, rodar 90° à direita, repetir.
# Antes: calibrar (main.py, modo 1). Afinar KP/KD e velocidades em config.py.
import sys; sys.path.append("/lib")
import time
from p4d import Pico4Drive
from linha import Linhas
from garra import Garra
from movimento import Movimento

p = Pico4Drive()
l = Linhas(p)
m = Movimento(p, l, Garra(p))
time.sleep(2)
for _ in range(4):
    m.seguir_ate_cruzamento()
    time.sleep_ms(300)
    m.rodar(1)
    time.sleep_ms(300)
p.parar_tudo()
