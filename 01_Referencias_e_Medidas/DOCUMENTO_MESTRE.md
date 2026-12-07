# Documento Mestre do Projeto

**RobotAtFactoryLite P33a | Requisitos, componentes, desenho e planeamento**

> Transcrição em Markdown do documento `RobotFactory_Documento_Mestre.docx` (7 dez 2026). Os requisitos aqui listados são a referência; o estado da V2 mecânica está em [`LEIA_PRIMEIRO.md`](../LEIA_PRIMEIRO.md) e as cotas em [`MEDIDAS_E_FONTES.md`](MEDIDAS_E_FONTES.md).

Versão de consolidação: 7 de dezembro de 2026  
Este documento reúne as informações recuperadas das conversas sobre o projeto. Os pontos confirmados estão separados dos aspetos ainda por medir, testar ou decidir.

## 1. Visão geral e objetivo

O RobotFactory é o projeto de construção e desenvolvimento de um robô móvel para a plataforma RobotAtFactoryLite P33a. A ideia é reutilizar os componentes eletrónicos e mecânicos disponíveis sempre que possível e desenvolver uma estrutura própria, compacta e imprimível em 3D, adaptada à montagem real do robô.

O trabalho envolve a integração da eletrónica, motores, sensores, sistema de deteção de linha, eletroíman e estrutura mecânica, deixando espaço para montagem, cablagem, manutenção e futuras alterações.

## 2. Plataforma e componentes eletrónicos

### 2.1 Controlador e placa de expansão

- Controlador: Raspberry Pi Pico normal (não foi indicado um Pico W).

- Placa de expansão: Seeed Grove Shield for Raspberry Pi Pico, versão V1.0.

- A montagem deve permitir aceder facilmente às ligações, conectores e cabos.

- A posição definitiva da placa e a orientação dos conectores devem ser confirmadas com as peças físicas.

### 2.2 Componentes disponíveis ou previstos

- Motores TT reutilizados.

- Rodas reutilizadas, com possibilidade de produzir rodas separadas caso seja necessário adaptar o encaixe.

- Sensores de linha antigos, a reutilizar: um na zona dianteira e outro na zona traseira.

- Sensor ultrassónico HC-SR04.

- Microswitches/fins de curso.

- Buzzer.

- Cabos e parafusos disponíveis para a montagem.

- Eletroíman: foi considerada a utilização de um íman/eletroíman novo, com suporte próprio na estrutura.

A lista representa os componentes mencionados nas conversas. Quantidades exatas, referências, dimensões, tensões, correntes e estado de funcionamento ainda devem ser confirmados através da inspeção das peças reais.

## 3. Sensores e posicionamento

### 3.1 Sensores de linha

Requisito confirmado: reutilizar dois sensores de linha, um dianteiro e um traseiro. Ambos devem ficar inclinados 45 graus para dentro, isto é, orientados para a zona interior do robô, e não simplesmente colocados paralelos ao eixo longitudinal.

- Sensor dianteiro: montagem inclinada 45° para dentro.

- Sensor traseiro: montagem inclinada 45° para dentro.

- Os suportes devem manter o ângulo de forma rígida e repetível.

- A posição final deve permitir que os sensores leiam corretamente a linha sem interferência do chassis ou das rodas.

- A altura ao chão e a distância entre sensores e centro do robô ainda precisam de ser medidas/testadas.

### 3.2 Outros sensores e interruptores

- HC-SR04: reservar espaço para o módulo e para a orientação do emissor/recetor.

- Microswitches: prever pontos de fixação acessíveis e espaço para os respetivos cabos.

- Buzzer: reservar uma posição que não fique tapada pela tampa ou por outros componentes.

## 4. Sistema de tração e mecanismo de recolha

### 4.1 Motores e rodas

A intenção é reutilizar os motores TT e as rodas existentes. O chassis deve incluir suportes mecânicos adequados aos motores, com fixação segura e possibilidade de desmontagem. As rodas devem ser peças independentes no modelo 3D, para poderem ser impressas ou substituídas separadamente.

Não estão confirmadas neste registo as dimensões exatas dos motores, diâmetro/largura das rodas, distância entre eixos, posição dos veios ou tipo exato de acoplamento. Estas medidas não devem ser inventadas no modelo final.

### 4.2 Eletroíman/íman

Foi previsto um suporte dedicado para o eletroíman/íman. O suporte deve ser ajustável sempre que possível, aparafusável e suficientemente robusto. Deve permitir alterar a posição ou altura do mecanismo sem redesenhar todo o chassis.

A escolha final do eletroíman, respetivas dimensões, alimentação, corrente e método de controlo ainda carece de confirmação.

## 5. Estrutura mecânica e impressão 3D

### 5.1 Objetivo do conjunto imprimível

O objetivo é criar um kit de peças imprimíveis vazio, isto é, uma estrutura mecânica preparada para receber os componentes reais, sem incorporar modelos tridimensionais detalhados de cada componente eletrónico ou mecânico.

- Chassis principal.

- Carcaça ou tampa, se necessária.

- Suportes de motores.

- Suportes dos sensores dianteiro e traseiro, com inclinação de 45° para dentro.

- Suporte ajustável do eletroíman.

- Bandejas, apoios e elementos de fixação necessários.

- Rodas como peças independentes.

### 5.2 Regras de desenho confirmadas

- Usar fixações aparafusáveis sempre que adequado.

- Deixar espaço suficiente para conectores, cabos e respetivos raios de curvatura.

- Evitar suportes que impeçam o acesso aos componentes ou dificultem a manutenção.

- Não criar componentes eletrónicos fictícios integrados no chassis.

- Os componentes reais podem aparecer no projeto CAD apenas como referências de posicionamento, não exportáveis nem destinados à impressão.

- Manter a estrutura compacta, mas sem comprometer a montagem ou a leitura dos sensores.

- Separar claramente as peças que se imprimem das referências que servem apenas para verificar encaixes e volumes.

### 5.3 Organização das peças no projeto CAD

A organização solicitada para o conjunto foi:

- IMPRIMIR_ESTRUTURA — chassis, tampa, suportes, bandejas e fixações.

- IMPRIMIR_RODAS — rodas independentes.

- REFERENCIAS_NAO_IMPRIMIR — modelos ou volumes de referência dos componentes reais, apenas para posicionamento e verificação.

A separação deve ser clara no ficheiro CAD e nos ficheiros exportados, para evitar imprimir acidentalmente referências ou modelos de componentes que já existem fisicamente.

### 5.4 Dimensões e parametrização

Foi definido que as primeiras dimensões poderiam ser provisórias e parametrizadas, mas que a versão definitiva deve ser ajustada às dimensões reais dos componentes. Antes de fechar o desenho, medir os motores, rodas, placa Pico com Grove Shield, sensores, eletroíman, parafusos e espaços necessários para cabos.

Não há, no contexto recuperado, medidas finais confirmadas para comprimento, largura, altura, espessuras, distância entre rodas ou posição dos furos. Por isso, este documento não atribui valores fictícios a essas dimensões.

## 6. Programação e comportamento do robô

A plataforma de controlo definida é o Raspberry Pi Pico com a Grove Shield. Os componentes mencionados apontam para um robô que terá de integrar locomoção por motores, deteção de linha, deteção de obstáculos/proximidade com o HC-SR04, deteção por microswitches e controlo do eletroíman, além de sinalização por buzzer.

A lógica exata de navegação, sequência de tarefas, algoritmo de seguimento de linha, controlo dos motores, gestão de obstáculos e ativação do eletroíman ainda não está especificada neste registo. Também não estão confirmados o mapa de pinos, o esquema elétrico, a linguagem final ou a arquitetura do firmware.

### 6.1 Tarefas de software a desenvolver

1.  Inventariar os componentes e identificar os pinos disponíveis na Grove Shield.

2.  Criar e testar um programa mínimo para cada sensor e atuador, individualmente.

3.  Testar os motores e determinar o sentido de rotação de cada um.

4.  Ler os sensores de linha e validar a resposta com o robô parado e em movimento.

5.  Testar o HC-SR04 e os microswitches.

6.  Testar o buzzer e o acionamento do eletroíman com alimentação e circuito adequados.

7.  Integrar os módulos num programa principal e testar o comportamento completo.

## 7. Organização dos ficheiros

Foi pedido que os ficheiros do projeto do robô ficassem reunidos numa pasta no Ambiente de Trabalho com o nome:

**RobotFactory_Pico**

Estrutura de pastas recomendada para manter o projeto organizado:

```text
RobotFactory_Pico/
├── 01_Documentacao/
├── 02_CAD/
│   ├── IMPRIMIR_ESTRUTURA/
│   ├── IMPRIMIR_RODAS/
│   └── REFERENCIAS_NAO_IMPRIMIR/
├── 03_Eletronica/
├── 04_Firmware/
├── 05_Testes/
├── 06_Fotografias_e_Medidas/
└── 07_Exportacoes_STL_3MF/
```

## 8. Decisões já confirmadas

- A plataforma-alvo é RobotAtFactoryLite P33a.

- O controlador é um Raspberry Pi Pico normal.

- A placa de expansão é Seeed Grove Shield Pi Pico V1.0.

- A intenção é reutilizar os motores TT, rodas e sensores antigos disponíveis.

- Serão usados dois sensores de linha: um dianteiro e um traseiro.

- Os dois sensores de linha devem ficar inclinados 45° para dentro.

- O chassis deve ser um kit imprimível, com rodas separadas.

- As fixações devem permitir montagem com parafusos.

- Deve existir espaço para conectores e cabos.

- O suporte do eletroíman deve ser ajustável.

- Os componentes reais no CAD são referências não imprimíveis.

- A estrutura CAD deve separar estrutura imprimível, rodas imprimíveis e referências não imprimíveis.

- As dimensões finais devem respeitar as peças físicas reais.

## 9. Pontos ainda por confirmar

- Medidas exatas do chassis e limites dimensionais impostos pela prova/arena.

- Dimensões, furos e posição dos veios dos motores TT.

- Dimensões e encaixe das rodas existentes.

- Modelo exato e dimensões dos sensores de linha.

- Altura e distância ideais dos sensores de linha ao chão.

- Dimensões e método de montagem do HC-SR04.

- Quantidade, dimensões e posição dos microswitches.

- Modelo, dimensões, alimentação e corrente do eletroíman.

- Tipo e dimensões dos parafusos e porcas disponíveis.

- Distribuição de alimentação, baterias e reguladores.

- Esquema de ligações e mapa de pinos da Grove Shield.

- Algoritmo e sequência de funcionamento exigidos para a tarefa.

- Material de impressão, tolerâncias, espessuras e parâmetros de impressão.

- Regras oficiais atualizadas da prova RobotAtFactoryLite P33a.

## 10. Plano de trabalho recomendado

1.  Reunir e fotografar todos os componentes físicos.

2.  Medir cada componente e registar dimensões, furos, conectores e cabos.

3. Confirmar as regras e dimensões oficiais da plataforma/prova.

4. Criar um esquema de distribuição dos componentes no chassis.

5. Desenhar o chassis parametrizado e os suportes, mantendo as referências não imprimíveis separadas.

6. Verificar interferências entre rodas, motores, sensores, cabos, placa e eletroíman.

7. Exportar primeiro uma versão de teste e imprimir apenas as peças necessárias para validar encaixes.

8. Montar os componentes reais e corrigir tolerâncias ou posições.

9. Testar individualmente eletrónica e motores.

10. Integrar o firmware e realizar testes progressivos do robô completo.

11. Guardar versões, fotografias, medições e resultados de testes na pasta do projeto.

## 11. Critérios para considerar o chassis pronto

- Todos os componentes reais encaixam sem forçar nem ficar soltos.

- Os sensores dianteiro e traseiro mantêm a inclinação de 45° para dentro.

- As rodas rodam livremente e não tocam no chassis.

- Os motores ficam firmemente fixos e podem ser removidos.

- A placa Pico/Grove Shield fica acessível.

- Os cabos não ficam esmagados nem presos em partes móveis.

- O suporte do eletroíman permite o ajuste previsto.

- As peças imprimíveis estão separadas das referências CAD.

- O conjunto pode ser montado e desmontado com ferramentas comuns.

## 12. Registo de alterações e notas

Este documento é uma consolidação do que foi possível recuperar das conversas do projeto. Não substitui o regulamento oficial, medições físicas, esquemas elétricos nem testes. Sempre que uma decisão nova for tomada, deve ser registada aqui com data e indicação de se substitui uma decisão anterior.

Estado geral: fase de consolidação de requisitos e preparação do desenho/montagem. As dimensões finais, ligações elétricas e firmware completo continuam por fechar.
