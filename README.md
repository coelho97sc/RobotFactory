# RobotFactory Pico

[![Estado: protótipo](https://img.shields.io/badge/estado-prot%C3%B3tipo%20provis%C3%B3rio-orange)](#estado-do-projeto)
[![Licença: CERN-OHL-S-2.0](https://img.shields.io/badge/licen%C3%A7a-CERN--OHL--S--2.0-blue)](LICENSE)
[![CAD: CadQuery](https://img.shields.io/badge/CAD-CadQuery-1f6f78)](02_Projeto_Editavel/gerar_robotfactory_v2.py)
[![Impressora: Bambu Lab A1](https://img.shields.io/badge/impressora-Bambu%20Lab%20A1-00ae42)](#impressão)

Estrutura mecânica paramétrica e imprimível em 3D para um robô da competição **Robot@Factory Lite 2026**, desenvolvida em dupla por **Simão e António**.

O repositório contém apenas a estrutura, suportes, bandejas, tampa, espaçadores e rodas que podem ser fabricados. Motores, sensores, placas, bateria, eletroíman, cabos e ferragens aparecem apenas como volumes de referência no projeto Blender e **não entram nos STL de impressão**.

![Estrutura mecânica vazia](04_Visualizacao/02_Estrutura_Vazia.png)

> [!IMPORTANT]
> Esta é uma **V2 paramétrica provisória**, ainda não validada com medições e impressão física. Não imprimir o kit inteiro antes de medir os componentes e executar os cupões de encaixe em [`06_Testes_de_Encaixe`](06_Testes_de_Encaixe/COMECAR_AQUI.md).

## Destaques

- 34 peças mecânicas independentes, todas em STL e STEP.
- Chassis de dois pisos com eletrónica acessível e bateria baixa/centrada.
- Rodas separadas, cubo DD com aperto tangencial e três cupões de tolerância.
- Dois sensores de linha transversais, à frente e atrás, inclinados longitudinalmente a 45° para dentro.
- Bandejas distintas para buck dos motores, buck de 5 V, boost de 12 V, MOSFET/díodo, distribuição e interface ADC.
- Suportes vazios para componentes reais: TT, Pico + Grove Shield, Cytron MDD3A, HC-SR04, VS1838B, microswitches e eletroíman P20/15.
- Tampa removível, acesso ao USB/BOOTSEL, passagem separada de cabos e manutenção documentada.
- Exportação por lista explícita: referências comerciais e ferramentas de modelação não podem entrar acidentalmente nos STL.

## Estado do projeto

| Verificação digital | Resultado |
|---|---:|
| STL do kit | 34 |
| Malhas fechadas e com orientação consistente | 34/34 |
| Sólidos STEP reimportados | 34/34 |
| Colisões CAD entre impressos | 0 |
| Colisões com referências nominais | 0 |
| Passagens de parafusos bloqueadas | 0 |
| Interferências na rotação nominal das rodas | 0 |
| Raios óticos centrais obstruídos | 0/10 |
| Peças que cabem individualmente na A1 com brim de 5 mm | 34/34 |

Envelope nominal do conjunto com pneus e referências: aproximadamente **283 × 216 × 148 mm**. O valor fica dentro do limite modelado de 300 mm por eixo, mas a conformidade final depende do robô montado e do regulamento aplicável.

Estes resultados são verificações geométricas reproduzíveis — não substituem impressão, medição, fatiamento, teste ótico, teste térmico, ensaio mecânico ou validação na pista. Consulte o [relatório completo](05_Montagem_e_Verificacao/RELATORIO_VERIFICACAO.md).

## Estrutura do repositório

```text
RobotFactory/
├── 01_Referencias_e_Medidas/   fontes públicas e tabela de cotas
├── 02_Projeto_Editavel/        CadQuery, parâmetros, Blender e STEP
├── 03_STL_Para_Imprimir/       somente as 34 peças imprimíveis
├── 04_Visualizacao/            renders e diagrama dos sensores
├── 05_Montagem_e_Verificacao/  montagem, ferragens e relatórios
├── 06_Testes_de_Encaixe/       cupões do cubo DD e furos/porcas
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
└── NOTICE
```

Backups históricos, prompts, fotografias pessoais, regulamento redistribuído, ZIP e malhas auxiliares de referência são preservados localmente, mas deliberadamente excluídos do GitHub.

## Começar

1. Ler [`LEIA_PRIMEIRO.md`](LEIA_PRIMEIRO.md) e a tabela de [medidas confirmadas e pendentes](01_Referencias_e_Medidas/MEDIDAS_E_FONTES.md).
2. Medir os dois motores/eixos TT, sensores, bateria, conversores, shield e eletroíman.
3. Imprimir os quatro [testes de encaixe](06_Testes_de_Encaixe/COMECAR_AQUI.md), começando pelo cupão de furos e pelos três cubos DD.
4. Atualizar [`parametros_v2.json`](02_Projeto_Editavel/parametros_v2.json) e o gerador quando necessário.
5. Regenerar e repetir as verificações conforme [`REGENERAR.md`](02_Projeto_Editavel/REGENERAR.md).
6. Só depois imprimir e montar o kit seguindo [`MONTAGEM_E_FERRAGENS.md`](05_Montagem_e_Verificacao/MONTAGEM_E_FERRAGENS.md).

Os STL estão orientados para impressão e usam coordenadas numéricas em **milímetros**. O formato STL não transporta a unidade de forma fiável: importar sempre a 100% como mm.

## Sensores a 45°

Os dois módulos de linha rodam em torno do eixo transversal **Y**. O sensor dianteiro olha para baixo e para o centro; o traseiro é simétrico. Não se trata de uma rotação de 45° vista de cima.

![Interpretação dos sensores](04_Visualizacao/01_Interpretacao_Sensores_45.png)

A face ativa central está provisoriamente a 17 mm do chão, com regulação vertical de ±4 mm. A distância normal central nominal é 24,04 mm. Isto define a mecânica, não garante desempenho ótico: é obrigatório testar e calibrar os cinco canais de cada sensor na pista real.

## Eletrónica prevista

- Raspberry Pi Pico ou Pico H sobre Grove Shield for Pi Pico V1.0.
- Dois motores TT e duas rodas independentes.
- Dois Waveshare Tracker Sensor, se a identificação física for confirmada.
- Cytron MDD3A, HC-SR04, dois microswitches, VS1838B e buzzer.
- Bateria 2S protegida, buck dos motores, buck de 5 V e boost de 12 V.
- Eletroíman P20/15, módulo MOSFET, díodo de proteção, interruptor e fusível.

Dez sinais analógicos não cabem num MCP3008 de oito canais. A proposta provisória reserva MCP3008 CH0–CH7 para oito sinais e Pico GP26/ADC0 + GP27/ADC1 para os dois restantes. É necessário verificar níveis de tensão, temporização, pinagem do shield e calibração; o repositório não apresenta esta solução como um esquema elétrico fechado.

## Projeto editável

- [`gerar_robotfactory_v2.py`](02_Projeto_Editavel/gerar_robotfactory_v2.py) + [`parametros_v2.json`](02_Projeto_Editavel/parametros_v2.json): fonte paramétrica.
- [`RobotFactory_Pico_V2_Estrutura.step`](02_Projeto_Editavel/RobotFactory_Pico_V2_Estrutura.step): montagem BRep com 34 sólidos.
- [`RobotFactory_Pico_V2.blend`](02_Projeto_Editavel/RobotFactory_Pico_V2.blend): cena organizada nas coleções obrigatórias:
  - `IMPRIMIR_ESTRUTURA`
  - `IMPRIMIR_RODAS`
  - `REFERENCIAS_NAO_IMPRIMIR`
  - `FERRAMENTAS_DE_MODELACAO_NAO_EXPORTAR`
- [`verificar_v2.py`](02_Projeto_Editavel/verificar_v2.py): testes CAD/STL reproduzíveis.

O Blender serve para visualização e inspeção das malhas. As fontes paramétricas são o código CadQuery e o JSON; editar uma malha no Blender não atualiza automaticamente o CAD.

## Impressão

Impressora de referência: **Bambu Lab A1, 256 × 256 × 256 mm**, PETG, bico 0,4 mm e camada inicial de 0,2 mm. A maior peça mede aproximadamente 206 × 160 mm. As impressoras existentes na escola ainda não foram identificadas ou verificadas.

Valores iniciais sugeridos, a validar com o PETG escolhido:

- 5 perímetros;
- 5 camadas superiores e inferiores;
- 30–40% gyroid nas peças estruturais;
- reforço local/100% no cubo e orelha de aperto;
- brim de 5 mm em peças altas ou estreitas.

O projeto não fornece G-code. Inspecionar cada camada no Bambu Studio, confirmar suportes removíveis e usar o perfil do fabricante do filamento.

## Galeria

| Kit imprimível explodido | Montagem de estudo — não imprimir |
|---|---|
| ![Kit explodido](04_Visualizacao/03_Explodida_Kit_Imprimivel.png) | ![Montagem com referências](04_Visualizacao/04_Montagem_Referencias_NAO_IMPRIMIR.png) |

## Equipa

- **Simão** — desenvolvimento e integração do robô.
- **António** — desenvolvimento e integração do robô.

Projeto realizado em dupla para a Robot@Factory Lite. Contribuições, medições e resultados de testes podem ser submetidos através de issues ou pull requests; consulte [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licença

O projeto é hardware aberto sob a **CERN Open Hardware Licence Version 2 — Strongly Reciprocal**, identificador SPDX [`CERN-OHL-S-2.0`](LICENSE). A licença permite estudar, modificar, fabricar e partilhar o projeto, impondo condições de reciprocidade ao distribuir versões modificadas ou produtos abrangidos.

Copyright © 2026 Simão e António. Consulte também [`NOTICE`](NOTICE). A licença não constitui garantia de segurança, desempenho, adequação à competição ou compatibilidade com componentes específicos.

As marcas e componentes comerciais citados pertencem aos respetivos titulares. O regulamento da competição e os ficheiros de terceiros não são relicenciados por este repositório.
