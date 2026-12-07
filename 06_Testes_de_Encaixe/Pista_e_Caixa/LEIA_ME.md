# Caixa de teste e gabarito de ranhura

Peças para treinar em casa sem a pista oficial. Foram geradas por `gerar_caixa_e_ranhura.py` (CadQuery) com as medidas do regulamento [RaF Lite 2027](https://github.com/P33a/RobotAtFactoryLite), secções 4 e 5.

| Ficheiro | O que é | Medidas do regulamento | Provisório |
|---|---|---|---|
| `Caixa_Teste_RaF.stl` | Caixa aberta em cima, 90 × 60 × 60 mm + pés de 5 mm, com um rebaixo de 80 × 20 × 1,2 mm em baixo na face da frente para colar a chapa | 90 × 60, 60 + 5 de pés, chapa 80 × 20 | Diâmetro dos pés (16 mm), posição exata da chapa e peso |
| `Gabarito_Ranhura_130.stl` | Dois pilares de 20 × 70 × 65 mm com 130 mm livres entre eles, unidos por uma parede baixa | Ranhura 130, pilares 20 × 70 × 65 | Parede de fundo (a real tem 130 mm de altura) |

## Como usar

1. Imprimir a caixa em PLA ou PETG com 15 % de enchimento, e o gabarito com 10–15 % (é grande).
2. Colar no rebaixo uma tira de **chapa de aço** de 80 × 20 mm e cerca de 1 mm de espessura (uma régua de aço cortada ou uma chapa de ferragens). **Não serve alumínio nem inox não magnético**: testar com um íman antes.
3. Pôr peso dentro da caixa (moedas, areia num saco) até ficar parecida com a da prova. O regulamento ainda não diz o peso.
4. Colar fita preta de 24 mm numa folha branca e pôr o gabarito no fim da linha, para treinar a entrada na ranhura, o íman e a saída em marcha-atrás.

Quando houver uma caixa da prova, medir a altura da chapa ao chão e o diâmetro dos pés e corrigir as constantes no início do script.
