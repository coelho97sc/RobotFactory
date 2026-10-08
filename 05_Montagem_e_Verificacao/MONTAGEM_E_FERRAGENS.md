# Montagem e ferragens — V2 provisória

Montagem nominal, sujeita à confirmação dos componentes. Desligar a bateria antes de qualquer intervenção. Não imprimir tudo enquanto os cupões e as medidas críticas não estiverem aprovados.

## Ferragens

Comprimento de parafuso de cabeça cilíndrica medido sob a cabeça; escareado inclui cabeça. Usar porcas metálicas normais, não autotarraxantes no plástico. Não são necessários insertos térmicos nesta revisão.

| Aplicação | Quantidade | Parafuso | Porca / observação |
|---|---:|---|---|
| Berços dos motores | 4 | M3 × 12 escareado | M3 cativa no berço |
| Bandeja da bateria | 4 | M3 × 12 escareado | M3 cativa, inserir lateralmente |
| Guias dos dois sensores | 4 | M3 × 12 escareado | M3 cativa, inserir pela abertura lateral |
| Nariz do eletroíman | 2 | M3 × 12 escareado | M3 cativa |
| Patim frontal | 2 | M3 × 12 escareado | M3 cativa |
| 7 bandejas universais: 11A–11E, 13 e 18 | 28 | M3 × 12 | M3 cativa no piso; **anilhamento de 1,0 mm sob cada cabeça** |
| 2 passa-cabos | 4 | M3 × 12 | M3 cativa; anilhamento de 1,0 mm |
| Suporte HC-SR04 no chassis | 2 | M3 × 10 | M3 cativa; anilhamento de 1,0 mm |
| Suporte MDD3A no chassis | 2 | M3 × 8 | M3 cativa; anilhamento de 1,0 mm |
| Painel interruptor/fusível | 2 | M3 × 8 | M3 cativa; anilhamento de 1,0 mm |
| Suporte shield no deck | 4 | M3 × 8 | M3 cativa; anilhamento de 1,0 mm |
| Suporte VS1838B | 1 | M3 × 8 | M3 cativa; anilhamento de 1,0 mm |
| 4 colunas impressas de 42 | 4 | M3 × 55 | M3 na base; anilhamento superior de 1,0 mm |
| Ajuste das cassetes de linha | 8 | M3 × 16 | M3 cativa na cassete; anilha no rasgo da guia |
| Suportes dos microswitches no nariz | 4 | M3 × 12 | M3 cativa nos suportes |
| Tampa no deck | 4 | M3 × 16 | M3 cativa no deck; cabeça Ø≤5,5, ferramenta Ø≤5, poço Ø7 |
| Aperto dos cubos | 2 | M3 × 20 | M3 cativa; aperto tangencial, não no eixo |
| MDD3A no seu suporte | 4 | M3 × 12 | M3 cativa; alívio no chassis para a ponta |
| 7 placas de interface provisórias | 28 | M2 × 12 | 28 porcas M2 + 28 espaçadores nylon de 4 mm |
| Shield no seu suporte | 4 | M2 × 10 | M2 cativa; confirmar Ø e passo reais |
| HC-SR04 no seu suporte | 4 | M2 × 12 | 4 porcas M2 + 4 espaçadores nylon de 3 mm |
| Microswitches nos rasgos | 4 | M2 × 16 provisório | 4 porcas M2; comprimento depende do corpo real |
| Trackers nas cassetes | 4 | M2,5 × 10 provisório | 4 porcas M2,5 cativas; medir furação e espessura |
| Eletroíman | 1 | M4, comprimento **a medir** | anilha larga + anilha térmica 2 mm; não atingir fundo da rosca |

Resumo M3: 16 escareados ×12; 40 cilíndricos ×12; 2 ×10; 9 ×8; 12 ×16; 4 ×55; 2 ×20. Total 85 parafusos e 85 porcas M3. Total M2: 40 parafusos e 40 porcas. M2,5: 4 de cada. Confirmar disponibilidade das ferragens e tolerâncias do lote.

São **47 conjuntos de anilhamento de 1,0 mm** nos pontos especificados (por exemplo, duas anilhas medidas de 0,5 mm), mais 8 anilhas para os rasgos dos sensores. Não omitir este anilhamento: altera a posição das pontas dos parafusos e foi considerado na verificação. Diâmetro exterior recomendado ≤6,5 mm nas fixações das bandejas; não colocar anilhas grandes sobre componentes.

Consumíveis: 2 correias de bateria de 10 mm; 4 anéis de borracha de secção 4 (diâmetro interno a escolher/testar); PTFE comercial de 2 mm no patim; calços de silicone para TT (nominais 1 inferior, 3 superior, medir compressão); bridas; tubo isolante; anilha térmica compatível com o íman. Não esmagar motores, bateria ou placas ao apertar. O íman pode aquecer: confirmar temperatura, ciclo de serviço e material de isolamento antes de prender ao PETG. A chapa não deve ser levantada da pista pela estrutura sem validar as cargas.

## Sequência de montagem

1. Medir as peças e atualizar JSON/script. Ensaiar cubos, furos e porcas. Confirmar tiretes dos motores, chicotes, rosca do íman e furação dos sensores.
2. Limpar suportes de impressão e verificar cada sólido. Colocar porcas cativas do chassis/deck antes de fechar acessos. Inserir as porcas dos montantes da bateria e das guias pelos canais laterais.
3. Colocar os motores nos berços com calços adequados. Fechar com o chassis e os 4 M3 escareados. A retenção é aparafusada e delimitada pelo berço; não depende de cola. Confirmar que os calços não tapam ventilação/terminais.
4. Montar bandeja de bateria, patim, guias de linha e nariz com escareados. As cabeças devem ficar niveladas com a face superior do chassis. Passar correias pelos rasgos; conferir que não passam perto dos eixos.
5. Montar cada placa real na sua bandeja fora do robô. Os 4 mm livres sob bandejas universais deixam espaço para porcas e pontas M2. Não utilizar um rasgo se o componente real não tiver furo livre: rever a bandeja, não furar a placa arbitrariamente.
6. Fixar as bandejas de potência, driver, painel e passa-cabos. Usar exatamente os comprimentos e anilhamentos acima. Confirmar aperto e acesso antes de montar o deck. Acesso com componentes já instalados está condicionado; ver a lista `retirar_antes` no relatório.
7. Montar placas Tracker nas cassetes com M2,5; componentes óticos do lado aberto. Colocar 4 M3 por cassete nas guias, começar no centro do curso e medir 17 mm da face ativa ao chão com os pneus instalados. Fixação a 45° definida pela geometria, regulação apenas vertical ±4 mm. Aperto pelos lados interiores das guias.
8. Montar HC-SR04 com os espaçadores, depois microswitches e íman reais. Ajustar Z do íman à chapa real; ajustar alavancas para atuar ligeiramente antes do contacto e poder recuar completamente. A face do íman não pode ficar atrás da alavanca comprimida. Retirar a cassete frontal para acesso ao parafuso traseiro do íman se necessário. O comprimento da rosca M4 não está fechado.
9. Depois do cupão aprovado, montar pneus nas rodas, encaixar os cubos sem forçar e apertar tangencialmente. Não usar um parafuso de ponta contra o plástico do eixo. Testar rotação completa e folga dos chicotes. O diâmetro ao chão pressupõe os anéis de borracha.
10. Montar quatro colunas e o deck, depois suporte shield/Pico, ADC, buzzer e recetor IR. Distinguir claramente conectores de potência e sinais. Não passar cabos no envelope das rodas nem pela ótica dos sensores.
11. Verificar USB ligado, BOOTSEL e seletor do shield pelas janelas. Reservar folga de cablagem entre pisos; ligar a bateria só depois de testar polaridades, isolamento e fusível apropriado ao circuito real.
12. Instalar a tampa pelos quatro poços de acesso. Para a retirar, desapertar e subir 45 mm. Para remover a bateria: desligar ficha, abrir correias, retirar a cassete IR traseira (4 M3, mantendo guia/chassis), deslizar bateria para −X.

## Impressão na A1

PETG seco; bico 0,4; camada 0,2; começar com o perfil do fabricante do filamento/Bambu Studio e ajustar após cupões. Estrutura: 5 perímetros, 5 camadas de topo/fundo, 30–40% de preenchimento; cubos/orelhas de aperto: reforçar localmente, idealmente sólidos. Não são valores de resistência certificados.

Os STL já foram orientados e assentes numericamente em Z0. Confirmar no fatiador: chassis e deck pela face lisa, rodas pela face exterior com cubo para cima, bandejas universais pela face lisa com pés para cima, tampa pelo teto. Berços/bandeja da bateria com abertura para cima. Suportes frontais e cassetes podem precisar de suporte localizado: ver nota por peça na lista automática. Não aceitar pontes ou saliências longas sem suporte só porque a malha é fechada.

Usar brim de 5 mm em peças altas/estreitas; verificar manualmente áreas excluídas da mesa e trajetos do bico. A maior peça tem aproximadamente 206 × 160 mm; não é necessário dividir o chassis para a A1. Impressoras da escola não foram verificadas. A análise de caixa de impressão também inclui a hipótese 220 × 220, mas isso não identifica as impressoras da escola.

Fazer primeiro: cupão de furos/porcas → três cubos → uma cassete/guia IR → ensaio ótico com sensor real → restantes peças. Não foi feita uma impressão real nem validação do fatiador nesta entrega.
