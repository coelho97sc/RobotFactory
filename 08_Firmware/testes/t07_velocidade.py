# Teste 7: medir VEL_MM_S_A_1. Pôr o robô numa reta, correr, medir com uma fita métrica
# quantos mm andou em 2 s com PWM 0.5, e calcular: VEL_MM_S_A_1 = mm / 2 / 0.5
import sys; sys.path.append("/lib")
import time
from p4d import Pico4Drive
from linha import Linhas
from garra import Garra
from movimento import Movimento

p = Pico4Drive()
m = Movimento(p, Linhas(p), Garra(p))
time.sleep(2)
m.motores(0.5, 0.5)
time.sleep(2)
m.parar()
print("bateria (mV):", p.bateria_mv)
