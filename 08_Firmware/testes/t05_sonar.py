# Teste 5: HC-SR04. Pôr a caixa de teste à frente a várias distâncias.
import sys; sys.path.append("/lib")
import time
from sonar import Sonar

s = Sonar()
while True:
    print("distância (mm):", s.distancia_mm())
    time.sleep_ms(200)
