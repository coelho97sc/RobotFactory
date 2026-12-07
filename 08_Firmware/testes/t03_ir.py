# Teste 3: recetor IR. Com o emissor da prova (ou um comando/Arduino a enviar 'U' e 'W'
# a 2400 baud numa portadora de 38 kHz) devem aparecer os bytes recebidos.
import sys; sys.path.append("/lib")
import time
from ir_arranque import ArranqueIR

ir = ArranqueIR()
print("à espera...")
while True:
    while ir.uart.any():
        b = ir.uart.read(1)[0]
        print(repr(chr(b)) if 32 <= b < 127 else b)
        ir.desc.receber(b)
    if ir.desc.partida and len(ir.desc.ordem) == 4:
        print("PARTIDA! ordem:", ir.desc.ordem)
        ir.desc.__init__()
    time.sleep_ms(5)
