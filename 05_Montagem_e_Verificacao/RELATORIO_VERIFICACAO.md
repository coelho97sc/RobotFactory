# Relatório de verificação — V2

**Estado: protótipo paramétrico provisório. Não liberado para impressão definitiva.**

Os testes abaixo foram executados sobre os sólidos e ficheiros exportados. Nenhum teste físico foi simulado como se tivesse acontecido.

## Resultados digitais

- Exportação por whitelist: 34 STL mecânicos, exatamente os nomes autorizados. As 81 referências comerciais/envelopes e as ferramentas ficam fora dessa pasta.
- STEP reimportado: válido = True; 34 sólidos. Fonte CAD paramétrica: Python + JSON. A cena Blender é uma representação de malhas separada.
- Colisões entre peças impressas: 0. Entre impressos e referências: 0. Interseção BRep, filtro de caixas >0,01 mm e limiar de volume 0,02 mm³. Contactos tangentes projetados são permitidos.
- Furos de interface base/deck: 67 posições testadas com pino Ø3,0 em passagem Ø3,4; bloqueados = 0.
- Hastes dos parafusos estruturais: 63 verificadas com comprimentos e anilhamentos documentados; bloqueadas = 0. As fixações próprias dos componentes desconhecidos e rosca do íman continuam por confirmar.
- Ferramenta Ø5 × 60: lista real de peças obstrutivas em `ACESSO_FERRAMENTAS.csv`. **Não significa acesso a todos os parafusos com o robô fechado.** Montar suportes inferiores antes de placas/deck; retirar tampa/deck/módulos conforme a lista. Cabeças e porcas reais precisam de confirmação.
- Envelope completo nominal: 282.7 × 216.0 × 148.0 mm; limite 300 em cada eixo = True. Não equivale à aprovação de todos os requisitos do regulamento.
- Rodas: envelopes de rotação 360° (pneu R36 e cubo/orelhas R18) sem colisões com impressos. Eixo DD nominal encaixa na cavidade; perfil e retenção reais dependem do cupão.
- Dez normais óticas centrais, cilindros de raio 0,4 mm, sem obstáculos impressos. Ângulo 45° em Y; percurso central 24,04 mm a Z17. Curso de Z13–21 corresponde a 18,38–29,70 mm. Não foi simulado o cone ótico, reflexão ou desempenho de leitura.
- Tampa elevada nas posições 1, 2, 4, 8, 12, 20, 28, 36 e 45 mm: sem colisões. Amostragem discreta, não análise contínua de movimento/flexibilidade.
- Bateria: volume varrido retilíneo para trás livre **depois de desligar e retirar a cassete IR traseira e abrir correias**. Não pode atravessar o sensor montado.
- Caixa máxima 63 × 94,5 × 68,25 no plano de contacto: obstáculos impressos = 0. Microswitches representados comprimidos; alinhar com a chapa real. Nariz 115 vs abertura conservadora 123,5; confirmar a aproximação e profundidade na pista real.
- Reservas de USB, BOOTSEL, conversores e manutenção: sem interferências nos volumes definidos. Envelopes de conectores genéricos não comprovam que uma ficha específica cabe; medir antes de comprar/imprimir.
- Todos os STL estão numericamente em mm e foram comparados com as caixas CAD: erro máximo permitido 0,15 mm, resultado global = True. STL não codifica unidade de forma fiável: importar a 100% em mm.

## Verificação dos STL

As dimensões abaixo referem-se à orientação de impressão, não à montagem.

| Peça | Dimensões STL em mm | Sólidos | Fechada/orientada | A1 com brim 5 |
|---|---|---:|---|---|
| 01_Chassis | 206.00 × 160.00 × 7.00 | 1 | Sim | Sim |
| 02_Deck_Servico | 196.00 × 148.00 × 4.00 | 1 | Sim | Sim |
| 03_Suporte_Motor_Direito | 98.00 × 29.70 × 44.00 | 1 | Sim | Sim |
| 03_Suporte_Motor_Esquerdo | 98.00 × 29.70 × 44.00 | 1 | Sim | Sim |
| 05_Guia_Linha_Frente | 23.00 × 30.00 × 101.00 | 1 | Sim | Sim |
| 05_Guia_Linha_Tras | 23.00 × 30.00 × 101.00 | 1 | Sim | Sim |
| 06_Portasensor_45_Frente | 31.38 × 100.00 × 18.44 | 1 | Sim | Sim |
| 06_Portasensor_45_Tras | 31.38 × 100.00 × 18.44 | 1 | Sim | Sim |
| 07_Suporte_Eletroiman | 43.00 × 115.00 × 47.00 | 1 | Sim | Sim |
| 08_Suporte_HC_SR04 | 37.00 × 54.00 × 14.00 | 1 | Sim | Sim |
| 09_Bandeja_Bateria | 81.00 × 64.00 × 43.00 | 1 | Sim | Sim |
| 10_Suporte_Pico_Shield | 66.00 × 66.00 × 7.00 | 1 | Sim | Sim |
| 11A_Bandeja_Buck_Motores | 68.00 × 48.00 × 7.00 | 1 | Sim | Sim |
| 11B_Bandeja_Buck_5V | 68.00 × 48.00 × 7.00 | 1 | Sim | Sim |
| 11C_Bandeja_Boost_12V | 68.00 × 48.00 × 7.00 | 1 | Sim | Sim |
| 11D_Bandeja_MOSFET_Diodo | 34.00 × 42.00 × 7.00 | 1 | Sim | Sim |
| 11E_Bandeja_Distribuicao | 26.00 × 38.00 × 7.00 | 1 | Sim | Sim |
| 12_Suporte_MDD3A | 56.26 × 55.16 × 7.00 | 1 | Sim | Sim |
| 13_Bandeja_Interface_ADC | 62.00 × 52.00 × 7.00 | 1 | Sim | Sim |
| 14_Suporte_Microswitch_Direito | 15.00 × 16.00 × 16.00 | 1 | Sim | Sim |
| 14_Suporte_Microswitch_Esquerdo | 15.00 × 16.00 × 16.00 | 1 | Sim | Sim |
| 15_Patim | 28.00 × 22.00 × 56.00 | 1 | Sim | Sim |
| 16_Espacador_01 | 9.00 × 9.00 × 42.00 | 1 | Sim | Sim |
| 16_Espacador_02 | 9.00 × 9.00 × 42.00 | 1 | Sim | Sim |
| 16_Espacador_03 | 9.00 × 9.00 × 42.00 | 1 | Sim | Sim |
| 16_Espacador_04 | 9.00 × 9.00 × 42.00 | 1 | Sim | Sim |
| 17_Painel_Interruptor_Fusivel | 33.00 × 27.00 × 12.00 | 1 | Sim | Sim |
| 18_Bandeja_Buzzer | 24.00 × 34.00 × 7.00 | 1 | Sim | Sim |
| 19_Suporte_VS1838B | 19.00 × 12.00 × 16.00 | 1 | Sim | Sim |
| 20_Passa_Cabos_Duplo_1 | 22.00 × 13.00 × 7.00 | 1 | Sim | Sim |
| 20_Passa_Cabos_Duplo_2 | 22.00 × 13.00 × 7.00 | 1 | Sim | Sim |
| 21_Carcaca_Tampa | 188.00 × 138.00 × 40.00 | 1 | Sim | Sim |
| 22_Roda_Direita | 67.98 × 67.99 × 24.00 | 1 | Sim | Sim |
| 22_Roda_Esquerda | 67.98 × 67.99 × 24.00 | 1 | Sim | Sim |

## Estabilidade e cargas: não certificadas

Estimativa ilustrativa de massa: 989 g; centro de massa aproximado (7.5, 0.4, 65.0) mm. Hipóteses: PETG 1,27 g/cm³, 70% de ocupação efetiva do volume CAD e massas comerciais estimadas. Faltam ferragens/chicotes e a massa da caixa. A projeção longitudinal está entre eixo e patim, mas isto não valida estabilidade dinâmica, travagem, rampa, aderência nem carga do íman. Medir massas/CG, confirmar todos os apoios e testar com caixa apoiada no chão.

## O que falta para aprovar a impressão definitiva

1. Confirmar componentes e todas as medidas pendentes da tabela de fontes.
2. Ensaiar cubos DD, porcas, furos e suportes IR na A1.
3. Verificar fichas ligadas, raio de curva, acessos, cabeças dos parafusos e caminho de montagem com ferragens reais. O CAD contém volumes simplificados, não geometria exata de todos os componentes.
4. Fatiar e inspecionar cada camada; confirmar suportes removíveis, orientação, espessuras locais e primeira camada. Não foi executado um fatiador nesta entrega.
5. Ensaiar aquecimento do íman/conversores, esforço do nariz, flexão do patim, aperto dos TT e cubos. Não foi feita FEA nem ensaio de resistência/fadiga.
6. Ensaiar sensores inclinados nos dois sentidos, calibração dos dez canais e níveis elétricos 3,3 V.
7. Ensaiar recolha/transporte/entrega de caixa e conformidade global na pista real.

Ficheiros brutos: `validacao_v2.json`, `auditoria_final.json`, `ACESSO_FERRAMENTAS.csv`. Arquivo local: 94 ficheiros inventariados por SHA256; diferenças detetadas = 0. A proveniência detalhada permanece no arquivo local e não é publicada no GitHub.
