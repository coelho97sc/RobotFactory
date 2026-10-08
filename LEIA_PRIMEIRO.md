# RobotFactory Pico — V2 provisória

Kit mecânico de 34 peças independentes, não uma miniatura do robô.

**Não imprimir o conjunto completo antes de confirmar os encaixes.** As geometrias foram verificadas no CAD; as peças reais ainda não foram medidas nem ensaiadas. Começar pelos testes de cubo e de furos em `06_Testes_de_Encaixe`.

## Onde está cada coisa

- `00_Originais`: cópias intactas da entrega anterior, pedidos, fotografias e regulamento, preservadas apenas no arquivo local e excluídas da publicação no GitHub por privacidade/licenciamento. Não usar os STL antigos para esta revisão.
- `01_Referencias_e_Medidas`: fontes, estado das medidas e desenho oficial do Tracker.
- `02_Projeto_Editavel`: código CadQuery + parâmetros JSON, sólidos STEP e cena Blender. O projeto paramétrico é o código com os parâmetros; o STEP é a geometria BRep resultante. O Blender contém malhas para edição/inspeção, não uma árvore paramétrica CAD nativa.
- `03_STL_Para_Imprimir`: apenas 34 peças mecânicas, uma unidade de cada ficheiro. Rodas esquerda/direita separadas. Nenhum motor, placa, sensor, bateria, eletroíman ou parafuso.
- `04_Visualizacao`: estrutura vazia, kit explodido, interpretação 45° e montagem de referências **NÃO IMPRIMIR**. A subpasta de malhas é exclusivamente para visualização.
- `05_Montagem_e_Verificacao`: instruções, ferragens, lista de peças e relatórios de verificações efetivamente executadas.
- `06_Testes_de_Encaixe`: três folgas de cubo DD e cupão de furos/porcas.

Impressora de referência: **Bambu Lab A1, 256 × 256 × 256 mm**. Peças em PETG, bico 0,4 mm, camada inicial de projeto 0,2 mm. Todos os STL contêm coordenadas numéricas em **mm**; importar no Bambu Studio sem mudar escala. Não foi gerado G-code nem iniciado qualquer trabalho de impressão.

Envelope nominal aproximado com componentes e pneus: **283 × 216 × 148 mm**. É maior que a preferência inicial para acomodar os componentes sem os fundir na estrutura. O limite dimensional de 300 mm do regulamento é satisfeito no modelo nominal, mas isto não constitui certificação completa do robô.

Os sensores são inclinados **longitudinalmente** a 45°, em torno de Y. A face ativa central está provisoriamente a 17 mm do chão. Retirar a cassete IR traseira para extrair a bateria para trás. A tampa sai verticalmente; o deck pode ser retirado para manutenção da potência.

## Para fechar a versão de impressão

São prioritárias: medidas dos TT e dos seus eixos; identificação/furos dos dois sensores; tamanho real da bateria; placas e fichas dos três conversores; furação e pilha de conectores do shield; rosca e saída do cabo do eletroíman; posição da chapa na caixa. A lista completa está em `01_Referencias_e_Medidas/MEDIDAS_E_FONTES.md`.

Não usar os ficheiros da montagem com referências como STL de impressão. Não exportar a cena Blender inteira.
