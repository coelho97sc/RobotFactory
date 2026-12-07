# Teste 1: cada motor para a frente e para trás, depois o íman.
# Robô levantado do chão! Confirmar o sentido e corrigir INVERTE_ESQ / INVERTE_DIR em config.py.
import sys; sys.path.append("/lib")
import time
import config
from p4d import Pico4Drive

p = Pico4Drive()
for nome, drv in (("esquerdo", config.DRV_MOTOR_ESQ), ("direito", config.DRV_MOTOR_DIR)):
    for v in (0.4, -0.4):
        print("motor", nome, "valor", v)
        p.ponte(drv, v)
        time.sleep(1.5)
        p.ponte(drv, 0)
        time.sleep(0.5)
print("íman ligado 2 s (testar com um objeto de ferro)")
p.ponte(config.DRV_IMAN, config.IMAN_PWM)
time.sleep(2)
p.parar_tudo()
p.atualizar()
print("bateria (mV):", p.bateria_mv)
