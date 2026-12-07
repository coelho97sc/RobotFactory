# Simulador RF27

Corre **o firmware verdadeiro** (`08_Firmware`, sem mudar uma linha) num computador, numa
pista virtual com as medidas oficiais. Só os módulos `machine` e `time` do MicroPython são
trocados por versões falsas que ligam o código a um "mundo" simulado. O relógio também é
simulado: 100 s de prova correm em poucos segundos.

## Como usar (Windows, Mac ou Linux, com Python 3.9+)

```
cd 09_Simulador
python sim/correr.py --n 20                 # 20 corridas com ruído diferente, resumo no fim
python sim/correr.py --n 1 --semente 3 --svg   # 1 corrida e desenho do percurso em resultados/
python sim/depurar.py 3                     # mostra cada ação do plano e onde o robô ficou
python sim/varrer.py --n 20 "VEL_SEGUIR=0.7 KP=0.02"   # compara afinações com o config.py
```

`--set NOME=valor` (no correr.py) ou `NOME=valor` (no depurar.py e varrer.py) mudam qualquer valor do `config.py` só nessa corrida.
Os que começam por `SIM_` mudam o mundo, não o robô:
- `SIM_ASSIM=0.15`: motores até ±15 % diferentes um do outro;
- `SIM_BATERIA_MV=7000`: bateria mais fraca;
- `SIM_ORDEM="wuoo"` ou `"aleatoria"`: ordem das cores enviada pelo infravermelho.

## O que está simulado

- Pista: linhas, ranhuras, pilares e paredes tirados do SVG oficial (`pista.py`).
  As paredes da máquina B foram feitas por simetria (PROVISORIO).
- Robô com as medidas do CAD V3: rodas a 61 mm dos sensores, nariz, íman a 91 mm.
- Motores com inércia (atraso 60 ms), zona morta (abaixo de ~0,9 V não rodam),
  diferença entre motores, velocidade a partir dos 160 rpm do FIT0458.
- Sensores de linha com ruído, ganho diferente em cada sensor, calibração como no modo 1.
- Microswitches, sonar, encoders (interrupções como no Pico), IR de arranque ('W' e cores),
  bateria pela placa AVR, eletroíman (só agarra se a face estiver a menos de 3 mm e direita).
- Caixas empurradas pelo robô; ficam presas se baterem numa parede.

## O que o simulador **não** prova (tem de ser medido no robô real)

| Coisa | Porquê importa | Como medir |
|---|---|---|
| Velocidade real (`VEL_MM_S_A_1`) | Sem encoders, as distâncias são feitas por tempo | `testes/t07` |
| Contagens do encoder por volta | Distâncias com encoders | rodar a roda 10 voltas à mão e ver a contagem |
| Contraste e altura dos sensores | O simulador assume branco/preto perfeitos com ruído | `testes/t03`, ver valores min/máx |
| Atrito e escorregar a arrastar a caixa | A caixa no simulador desliza sem atrito | arrastar a caixa e ver se o robô desvia |
| Força do eletroíman | O simulador assume que segura sempre | pendurar a caixa / puxar com dinamómetro |
| Inércia real e travagem | O DRV8212 trava mais depressa que o modelo | ver quanto anda depois de parar (`TEMPO_PARAGEM_MS`) |
| PWM mínimo que faz os motores andar | Zona morta real | subir o PWM devagar até a roda andar |
| Zona de partida real e paredes da máquina B | Medidas PROVISORIO | medir na escola |

**Regra**: um resultado bom no simulador quer dizer "o código e a estratégia fazem sentido".
Não quer dizer que o robô real vai fazer o mesmo tempo. Quando houver medidas reais, mudem
os números em `sim/fisica.py` (por exemplo `TAU`, `ZONA_MORTA_V`, `VEL_6V`) para o
simulador ficar mais parecido com o robô.

Os resultados de cada versão estão em `REGISTO.md`.
