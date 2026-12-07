# RF27 Compacto: arquitetura e plano para a Robot@Factory Lite 2027

_7 de dezembro de 2026 · proposta, ainda a validar com as peças reais_

**Fontes:** [regras oficiais 2027 e pista](https://github.com/P33a/RobotAtFactoryLite) (`RaF_Lite_2027_Rules.pdf`, `Track2023_24mm.svg`, robô de referência da organização em `robot2023/`), [Pico4Drive na Bot'n Roll](https://www.botnroll.com/pt/shields-hats/4722-pico4drive-placa-de-desenvolvimento-para-pi-pico.html) e a sua [biblioteca](https://github.com/pmarques-dev/pico4drive-library), e o artigo [Braun et al. 2019](https://bibliotecadigital.ipb.pt/bitstreams/d20e0e90-806b-4cdd-8c60-0f7a90336ae9/download) (ROBOT 2019).

![Esboço](../04_Visualizacao/06_RF27_Esboco_Vista_Cima.png)

## 1. O que as regras de 2027 realmente pedem

As regras de 2027 são praticamente iguais às de 2026. O que interessa para o desenho:

| Regra | Valor | Consequência para o robô |
|---|---|---|
| Tamanho máximo | 300 × 300 × 300 mm | Não é o limite que importa; o que importa é manobrar com a caixa (ver abaixo) |
| Pista | 1,7 × 1,2 m, linhas pretas de **24 mm**, tolerância ±5 % | Linhas paralelas a **150 mm** entre centros (≈126 mm de branco entre elas), medido no ficheiro oficial |
| Armazéns | 4 ranhuras de **130 mm** de largura entre pilares de 20 mm, pilares com 70 mm de profundidade e 65 mm de altura; linha de acesso de ≈226–233 mm | O nariz entra na ranhura até tocar na caixa |
| Máquinas | Mesmo tipo de ranhura (130 × 70), entrada à esquerda e saída à direita | Mesma manobra que nos armazéns |
| Caixa | 90 × 60 mm, 60 mm de altura + 5 mm de pés; chapa metálica **80 × 20 mm na parte de baixo da face da frente** | A face do íman tem de ficar baixa, por volta dos 15 mm do chão (estimativa pelas figuras, **medir na caixa real**). A V2 tem o íman a 25 mm ±7 e pode não lá chegar |
| **Arranque** | **Obrigatório por infravermelho**: recetor de 38 kHz (recomendado VS1838) ligado ao RX de uma UART a **2400 baud**. "W" = partida, "U" = ping a cada 500 ms, seguem 4 bytes com a ordem das peças (w = vermelha, u = verde, o = azul) | Sem isto o robô não arranca como deve. **A cor das peças chega pelo IR, por isso não é preciso sensor de cor** |
| Ronda 1 | 4 peças do armazém de entrada para o de saída | Só navegação e transporte |
| Rondas 2 e 3 | Verdes → máquina B; vermelhas → máquina A → B → saída; 1 minuto entre tentativas | Planeamento: aproveitar o tempo em que a máquina processa |
| Pontos | 1 ponto por cada colocação correta; azul vale 1, verde 2, vermelha 3; desempate pelo tempo; conta a melhor tentativa em 10 minutos | **Fiabilidade primeiro, velocidade depois**. Arrancar rápido entre tentativas também conta |
| Bónus | +1 ao começar na "docking station" (350 × 350) e colocar uma peça; +1 se o último robô voltar e parar lá dentro | Dois pontos fáceis para um robô que saiba onde está |
| Robôs | As regras dizem "um ou mais robôs" | Possível no futuro, mas não para já |

**O número que manda no tamanho é o raio de rotação com a caixa presa.** Depois de tirar a caixa da ranhura, o robô roda no cruzamento com a caixa à frente. Com o eixo das rodas a ≈90 mm da face do íman, a ponta da caixa varre um círculo de ≈157 mm de raio. Os pilares mais próximos ficam a cerca de 170 mm do cruzamento, por isso cabe, mas com pouca folga. Na V2 a distância do eixo ao íman é de cerca de 170–200 mm e a caixa bateria. Isto tem de ser confirmado no simulador e com a pista real antes de imprimir.

O robô de referência da própria organização (`robot2023`) tem uma base de **120 × 110 mm**. A V2 tem 283 × 216 mm.

## 2. A Pico4Drive muda tudo na eletrónica

Pela página e pela biblioteca oficial:

| Na placa | Detalhe | O que substitui na V2 |
|---|---|---|
| 4 pontes H DRV8212P, 2 A contínuos / 4 A pico, com proteções | GP10–GP17 (DRV1 = GP10/11 … DRV4 = GP16/17), PWM a 20 kHz | Cytron MDD3A **e** a bandeja MOSFET + díodo do íman (o íman vai para uma das pontes) |
| Fonte comutada de 5 V / 1,5 A, regulador de 3,3 V | Entrada de 5 a 11 V, proteção até 25 V e contra polaridade invertida | Buck de 5 V e buck dos motores |
| Corte por bateria fraca afinado para LiPo 2S, botão ON/OFF, leitura da tensão da bateria | Microcontrolador AVR na placa, comunica por UART1 (GP21) | Interruptor + parte da proteção |
| 10 entradas analógicas: 8 por multiplexer 74HC4051 (seleção GP18–GP20, leitura GP28) + 2 diretas com divisor (GP26/GP27) | — | **MCP3008**. 10 canais = exatamente 2 sensores de 5 canais |
| 13 GPIO livres nos headers: GP0–GP9, GP22, GP26, GP27 | 4 furos de montagem Ø3,2 | — |
| Tamanho 77 × 55 mm | Vem **por soldar** | Suporte do Grove Shield |

Ou seja: das 7 bandejas de eletrónica da V2 sobra praticamente só a bateria. Ficam fora o MDD3A, os 3 conversores, o boost de 12 V, o MCP3008, o MOSFET/díodo e a placa de distribuição.

### Mapa de pinos proposto (provisório)

Antes de ligar, confirmar com o esquema da placa.

| Pino | Função | Notas |
|---|---|---|
| DRV1 (GP10/11) | Motor esquerdo | |
| DRV2 (GP12/13) | Motor direito | |
| DRV3 (GP14/15) | Eletroíman | PWM para limitar a potência e o aquecimento |
| DRV4 (GP16/17) | Livre | Reserva |
| Mux 0–4 | Sensor da frente IR1–IR5 | Alimentar os sensores a 3,3 V para o sinal nunca passar de 3,3 V |
| Mux 5–7 + GP26/GP27 | Sensor de trás IR1–IR5 | Os canais diretos têm divisor: calibrar cada canal separadamente |
| GP1 (UART0 RX) | Recetor IR VS1838B | 2400 baud. A saída do VS1838 já está em repouso a 1, como a UART, por isso liga direto |
| GP2/GP3 e GP6/GP7 | Encoders esquerdo/direito | Opcional, lidos com PIO |
| GP4 / GP5 | Microswitch esquerdo / direito | Com pull-up interno |
| GP8 / GP9 | HC-SR04 trigger / echo | O echo é de 5 V: usar divisor resistivo ou a versão HC-SR04P de 3,3 V |
| GP0 | UART0 TX, sem ligação | O MicroPython exige um TX para a UART do IR |
| GP22 | Buzzer | |

Sobram muito poucos pinos: se faltarem, os dois microswitches podem partilhar um só pino.

### Alimentação

- Bateria **2S** (7,4 V nominal, 8,4 V carregada), Li-ion 18650 ou LiPo, ligada direta à Pico4Drive com fusível. Nada de conversores.
- **Motores TT a 7,4 V:** são motores de 3 a 6 V, por isso o PWM máximo fica limitado a ≈70 %. Compensar no código com a tensão da bateria que a placa mede, para o robô andar igual com a bateria cheia ou meio gasta.
- **Eletroíman:** escolher uma versão de **5 ou 6 V** do P20/15 e controlá-la com PWM. Uma versão de 12 V alimentada a 7,4 V fica com pouca força. Medir a corrente e a temperatura.

## 3. Mecânica: o RF27 Compacto

Esboço acima, com medidas-alvo, não de fabrico.

1. **Eixo das rodas a meio do robô**, para rodar no lugar em cima dos cruzamentos. Duas rodas livres de esfera, uma à frente e outra atrás (uma delas ligeiramente mais alta para não ficar a balançar).
2. **Largura de ≈115 mm sobre as rodas:** os dois TT encostados ao meio, com as rodas amarelas originais **com pneu de borracha**.
3. **Eixo → face do íman ≈90 mm.** É a medida mais importante do robô (ver secção 1).
4. **Três níveis:**
   - em baixo, motores, sensores de linha e nariz;
   - no meio, a bateria;
   - em cima, a Pico4Drive, o recetor IR no ponto mais alto (o emissor está por cima do armazém de entrada) e o botão ON acessível.
5. **Sensores de linha planos, um à frente e outro atrás, à mesma distância do eixo.** O de trás é para seguir a linha em marcha-atrás ao sair das ranhuras com a caixa. Recomendo **não inclinar a 45°**: um sensor de reflexão inclinado recebe menos luz e fica mais sensível à altura e à luz ambiente. Para "ver mais cedo" basta pôr o sensor mais longe do eixo. Fazer o teste com uma cassete impressa antes de decidir.
6. **Nariz como módulo único**, aparafusado e com regulação de altura: íman baixo (≈15 mm, a medir), 2 microswitches de rolete (o que já funcionava em 2026) e o HC-SR04 por cima, a apontar para a frente. O HC-SR04 serve para ver se há uma peça na saída de uma máquina antes de lá ir.
7. **Cablagem:** fichas com trinco (JST-XH ou Dupont com caixa de vários pinos), fios presos à estrutura e nenhum fio solto por cima das placas.
8. **Reaproveitar a V2:** o gerador CadQuery paramétrico, as verificações e os testes de encaixe são bons e continuam a servir. Proponho criar uma V3 no mesmo gerador com este layout, de 10 a 12 peças em vez de 34.

**Motores:** a curto prazo, reutilizar os TT. O artigo de 2019 conclui que o maior problema foi andar "por tempo" e recomenda encoders. O desenho deve admitir **TT com encoder** (já existem com o mesmo formato) ou motores N20 com encoder, que são mais pequenos e precisos.

## 4. Firmware MicroPython

Já existe uma primeira versão no repositório, em `08_Firmware/` (ver o README dessa pasta). Estrutura:

```text
config.py           pinos, velocidades, PID, geometria (tudo o que é provisório)
main.py             menu pelo botão ON: calibrar / ver sensores / ronda 1 treino / competição
lib/p4d.py          Pico4Drive: pontes H, multiplexer + ADC, bateria e botão via UART1
lib/linha.py        2 sensores, calibração min/max guardada em JSON
lib/ir_arranque.py  UART0 a 2400 baud: espera "W" e lê a ordem das 4 peças
lib/garra.py        íman com PWM + microswitches
lib/movimento.py    seguir linha para a frente e para trás, rodar no cruzamento, entrar na ranhura
lib/mapa.py         grafo da pista com as coordenadas do ficheiro oficial
lib/planeador.py    rotas (Dijkstra) e ordem das caixas na ronda 1
lib/executor.py     executa o plano no robô
testes/             um teste por componente (Thonny)
testes_pc/          testes da lógica no PC
```

Decisões técnicas:
- **Ciclo de controlo a 200–500 Hz** com `Timer` ou `asyncio`. Ler 10 canais pelo multiplexer demora menos de 1 ms em MicroPython. Se faltar tempo, o segundo núcleo do RP2040 (`_thread`) fica com o controlo dos motores.
- **Navegação por eventos, não por tempo:** "segue até ao 3.º cruzamento" em vez de "anda 2 segundos". Os encoders servem para as partes sem linha, como a aproximação final à caixa.
- **Testes sem robô:** o [SimTwo](https://github.com/P33a/SimTwo/releases) da organização tem a pista completa e aceita *hardware-in-the-loop* por porta série. O artigo de 2019 mostra que acelera muito o desenvolvimento. Vale a pena experimentar ligar o Pico ao simulador.
- **Registo:** guardar no flash os eventos de cada tentativa (cruzamentos vistos, tempos, falhas) para analisar depois da prova.

## 5. Plano 2027 atualizado

A data do festival de 2027 ainda não é conhecida (em 2026 foi em abril).

| Quando | O quê | Resultado |
|---|---|---|
| **Dez** | Comprar VS1838B e 2 TT com encoder (FIT0458); identificar o íman; imprimir a caixa de teste e o gabarito; instalar MicroPython e Thonny e correr os testes 1 a 5 | Peças na mão e testadas |
| **Dez–Jan** | Bancada: Pico4Drive + 2 TT + 1 sensor + IR + íman. Primeiro programa em MicroPython para cada componente; **receber "U"/"W" de um emissor IR de teste** | Tudo testado em separado |
| **Jan** | V3 no CadQuery com o layout compacto; imprimir primeiro o nariz e uma cassete de sensor; testar o íman na chapa e a leitura do sensor plano vs a 45° | Decisões fechadas com dados |
| **Jan–Fev** | Montar o RF27; seguir linha nos dois sentidos, contar cruzamentos, rodar 90°/180°; meia pista de treino (fita preta de 24 mm em fundo branco, 2 ranhuras de madeira) | Robô a navegar |
| **Fev–Mar** | Ronda 1 completa e depois rondas 2 e 3; planeador; bónus da docking station | Missão completa |
| **Mar–prova** | Correr a missão dezenas de vezes, corrigir falhas, peças de reserva, checklist de prova | Fiabilidade |

## 6. Decisões tomadas (7 dez 2026)

- **Firmware em MicroPython**, **Pico4Drive** como placa (já soldada), bateria 2S que já têm, PC com Windows para o SimTwo.
- **Sensores de linha planos**, a testar contra 45° com uma cassete impressa.
- **Motores:** comprar 2 × **DFRobot FIT0458** (TT com encoder, 6 V, 120:1, 160 rpm, 960 impulsos por volta da roda, ≈6,40 € + IVA cada [na Farnell](https://pt.farnell.com/dfrobot/fit0458/micro-dc-motor-arduino-board/dp/3879699); a [PTRobotics](https://www.ptrobotics.com/motor-dc-com-engrenagens/7853-tt-motor-encoder-2-unidades.html) também tem TT com encoder). Têm o formato dos TT, por isso as rodas e o suporte servem. Os TT antigos ficam como reserva. O encoder é alimentado a 4,5–7,5 V: os sinais A/B têm de passar por um divisor antes de entrar no Pico.
- **Caixa:** usar a caixa de teste imprimível em `06_Testes_de_Encaixe/Pista_e_Caixa`, feita com as medidas do regulamento, até haver uma caixa real para medir.

## 7. Como descobrir a tensão do eletroíman

1. **Ler a etiqueta:** procurar no corpo ou num autocolante no cabo algo como "P20/15", "KK-P20/15" e "DC 5V", "DC 12V" ou "DC 24V".
2. **Medir com o multímetro** em Ω entre os dois fios (com o íman desligado de tudo). Corrente = tensão ÷ resistência. Exemplo: 30 Ω a 12 V seriam 0,4 A. Mandem-me o valor medido e eu digo qual é a versão mais provável.
3. **Teste seguro:** ligar o íman à Pico4Drive com `t01_motores.py` e `IMAN_PWM` baixo (0,3), subir aos poucos e ver se segura a caixa de teste sem aquecer muito.
4. Se não houver etiqueta e ele segurar mal a 7,4 V, compra-se um P20/15 de **5 V** (é barato) e fica tudo com especificações conhecidas.

## 8. Perguntas em aberto

1. Valor da resistência do eletroíman (ponto 7).
2. Os TT antigos têm encoder? Se tiverem uma plaquinha atrás com 4 a 6 fios, têm. Caso contrário, comprar os FIT0458.
3. Quando estiverem na escola: altura da chapa ao chão numa caixa da prova e peso da caixa.
