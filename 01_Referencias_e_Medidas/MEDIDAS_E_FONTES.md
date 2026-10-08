# Medidas, fontes e incertezas

Revisão de 8 de outubro de 2026. Não existe ainda nenhuma cota classificada como **medida na peça real**. Fotografias sem escala serviram para identificar a arquitetura e o hardware antigo, não para obter cotas exatas.

## Estado de cada componente

| Componente | Dado usado (mm) | Estado e o que falta |
|---|---|---|
| Pico normal/H | PCB 51 × 21 | Dimensão nominal confirmada pelo fabricante. Espessura/pilha, USB e headers são envelopes provisórios. Pico colocado sobre os headers do shield. |
| Grove Shield Pico V1.0 / Mauser 096-9542 | 56 × 56; passo provisório 49 × 49 | Contorno nominal do fabricante. Confirmar furação, Ø dos furos, face de encaixe, altura das fichas, seletor e posição do USB. Não tratar o passo 49 como cota oficial. |
| Cytron MDD3A | 48,26 × 41,66; passo 43,18 × 36,58; furos Ø3 | Planta e furação do desenho técnico. Altura 15 e volumes de bornes são provisórios. Confirmar revisão da placa e soldas inferiores. |
| 2× Waveshare Tracker, se forem esta referência | 78 × 18; sensores espaçados 16; furos Ø3 | Nominais confirmados. Desenho oficial guardado nesta pasta. A cota 26,25 é da extremidade ao furo direito e 5,80 da base ao centro; a cota 24,50 NÃO é um passo entre furos. Simetria/passo 25,5 e offset relativamente aos emissores usados no CAD continuam provisórios. Medir ambos os sensores, altura dos componentes e ficha. |
| 2× TT | 70 × 22,5 × 38; eixo a 18 do centro longitudinal, Z36 | Tudo provisório. Medir perfil da caixa/ressaltos, posição e comprimento útil do eixo, lado de saída e terminais. Berços não são cópias exatas inferidas de fotografias. |
| Eixo TT | DD: Ø5,5; entre faces 3,7; saída 18 | Provisório. Medir ambos; confirmar se DD, D único ou estriado. Não forçar o cupão se o perfil for diferente. |
| Bateria 2S protegida | 75 × 42 × 24 | Provisório. Incluir proteção, espuma, cabos, ficha e raio mínimo de dobra. |
| 3× conversores | cada PCB 60 × 32; altura 20 | Não foram escolhidos modelos definitivos. Bandejas com rasgos; furação, componentes e fichas são hipóteses. Devem ser atualizados para as placas reais. |
| Interface ADC | 54 × 36; altura 18 | Reserva ajustável, não uma placa comercial especificada. Arquitetura elétrica por fechar. |
| MOSFET + díodo | 26 × 26; altura 12 | Provisório; confirmar disposição e ventilação. |
| HC-SR04 | 45 × 20; passo 40 × 15; Ø2,2 | Provisório; variantes têm geometrias diferentes. 3 mm de espaçadores atrás da placa. |
| P20/15 | Ø20 × 15; rosca M4 | Designação sugere corpo; confirmar com peça/desenho exatos. Rosca, profundidade útil e cabo NÃO confirmados. Centro nominal Z25, ajuste ±7. |
| Microswitches | corpo 12 × 14 × 10 | Provisório. Medir furos, curso e alavanca. Ajustar para recuar até não ultrapassar a face do íman. |
| VS1838B, buzzer, distribuição | envelopes editáveis no script | Confirmar referência, polaridade, encapsulamento, fixação e componentes da interface. |
| Interruptor/porta-fusível | janela 13 × 19 / Ø12 | Provisório. Medir recorte do componente, não apenas a moldura exterior. |
| Rodas | corpo Ø68; pneu instalado Ø72 | Dimensão de projeto, não medição. Dois canais por roda para anéis de secção nominal 4. Confirmar diâmetro interno/estiramento do anel. |
| Parafusos/porcas | M3 passagem 3,4; alojamento AF5,7 × 2,6 | Cotas de projeto com tolerância, não medidas do lote de ferragens. Imprimir cupão primeiro. |

Para medir: paquímetro; registar X/Y/Z do componente, coordenadas dos furos a partir de um canto, Ø, altura de soldas, ficha ligada, espaço para retirar a ficha e comprimento exposto dos eixos. Uma fotografia perpendicular com régua ajuda a identificar, mas não substitui as medições críticas.

## Fontes consultadas

- [Raspberry Pi Pico — fabricante](https://www.raspberrypi.com/products/raspberry-pi-pico/) e [product brief](https://datasheets.raspberrypi.com/pico/pico-product-brief.pdf).
- [Mauser — referência 096-9542](https://mauser.pt/096-9542/seeed-modulo-shield-grove-compativel-com-raspberry-pi-pico-shiel-for-pi-pico-v1-0) e [Seeed — documentação Grove/Pico](https://wiki.seeedstudio.com/Grove-Starter-Kit-for-Raspberry-Pi-Pico/).
- [Waveshare Tracker](https://www.waveshare.com/product/tracker-sensor.htm), [wiki](https://www.waveshare.com/wiki/Tracker_Sensor), [desenho dimensional do fabricante](https://www.waveshare.com/img/devkit/accBoard/Tracker-Sensor/Tracker-Sensor-size.jpg).
- [Cytron MDD3A](https://my.cytron.io/p-3amp-4v-16v-dc-motor-driver-2-channels), [datasheet de autoria Cytron, alojado pela RobotShop](https://cdn.robotshop.com/media/c/cyt/rb-cyt-260/pdf/cytron-3a-4-16v-dual-channel-dc-motor-driver-datasheet.pdf).
- [Microchip MCP3008](https://www.microchip.com/en-us/product/mcp3008) — oito canais analógicos.
- [Bambu Lab A1 — especificações](https://bambulab.com/pl/a1/tech-specs) — volume 256³ mm.
- Regulamento fornecido pelo utilizador: `RaF_Lite_2026_Rules.pdf`, preservado nesta pasta e em `00_Originais`. A entrega baseia-se nesta edição fornecida, não numa garantia de inexistência de revisões posteriores.

## Regulamento aplicado ao estudo

No PDF fornecido: secção 2, limite do robô 300 × 300 × 300; dimensão nominal da abertura 130; caixas 90 de largura × 60 de profundidade, altura total nominal 65 incluindo pés; chapa 80 × 20. A indicação geral de tolerância da arena de ±5% foi usada conservadoramente: abertura 123,5, caixa 94,5 × 63 × 68,25. Ver diagramas nas páginas PDF 9–11. A altura exata da chapa e massa da caixa não foram consideradas conhecidas.

O nariz tem 115 de largura e o chassis/rodas são mais largos: o robô não entra por inteiro na abertura. A travessa/íman fazem a aproximação; ensaiar profundidade, alinhamento e extração numa maquete da máquina. O HC-SR04 está acima da caixa nominal máxima, mas a acústica real e a deteção de obstáculos continuam por testar. Verificar autonomia, comunicação, identificação, segurança elétrica e restantes requisitos antes de competir.

## Dez sinais analógicos — não foram omitidos canais

Proposta de interface, ainda não fechada: frente IR1–IR5 → MCP3008 CH0–CH4; trás IR1–IR3 → CH5–CH7; trás IR4–IR5 → Pico GP26/ADC0 e GP27/ADC1. GP28 ficaria disponível, sujeito à pinagem e portas ocupadas do shield. Um MCP3008 sozinho não chega.

MCP3008 e Pico têm resolução/temporização diferentes: normalizar e calibrar cada canal. Alimentar a interface analógica de forma compatível com 3,3 V; não ligar sinais de 5 V diretamente ao Pico. Confirmar os níveis efetivos dos sensores e a seleção 3,3/5 V do shield. Alternativa a discutir: dois ADC externos para uniformizar leitura, não incluídos como compra obrigatória. O suporte reserva espaço; esta entrega não contém um esquema elétrico validado.

## O que foi aproveitado da versão anterior

Lista funcional e referências fornecidas, fotografias históricas e regulamento. A geometria mecânica foi reconstruída: a montagem antiga não demonstrava folgas, acesso, interfaces ou os dois sensores inclinados. Nenhum Mega/L298N das fotografias foi adotado na nova versão. Os ficheiros antigos foram copiados e preservados, não apagados nem substituídos.
