# Teste 2: leituras BRUTAS dos 10 canais (0..65535). Passar uma linha preta por baixo
# de cada sensor e ver se o valor sobe ou desce -> define LINHA_PRETO_ALTO em config.py.
import sys; sys.path.append("/lib")
import time
import config
from p4d import Pico4Drive

p = Pico4Drive()
while True:
    f = [p.ler(e) for e in config.LINHA_FRENTE]
    t = [p.ler(e) for e in config.LINHA_TRAS]
    print("frente", f, "  tras", t)
    time.sleep_ms(200)
