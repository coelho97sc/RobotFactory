# RF27 V3: o 3D do carro novo

Modelo 3D completo do robô 2027, feito em código (CadQuery). As medidas vêm de
`CAD/parametros_rf27.json`, onde cada valor diz de onde veio: regras oficiais, fabricante
ou **PROVISORIO** (estimado, tem de ser medido na peça real).

![Robô](Renders/02_Perspetiva_Robo.png)

## Números principais (verificados por `CAD/verificar_rf27.py`)

| | |
|---|---|
| Tamanho | 167 × 112 × 112 mm (regulamento: até 300 × 300 × 300) |
| Eixo das rodas → face do íman | 91 mm (V2 tinha ~170–200 mm) |
| Sensores de linha | um à frente e um atrás, ambos a 61 mm do eixo |
| Centro do íman | 15 mm do chão, no meio da chapa de aço da caixa (5–25 mm) |
| Rodar com a caixa presa | raio 157,6 mm; pilar mais próximo a 169 mm, sobram 11,4 mm |
| Colisões entre peças | 0 |
| Altura mínima ao chão | 3,5 mm |
| Plástico estimado | ~119 g |

## Como ver o modelo

- **Blender** (grátis, blender.org): abrir `Exportacoes/RF27_V3.blend`. As coleções são:
  - `IMPRIMIR_ESTRUTURA`: as 18 peças para imprimir.
  - `IMPRIMIR_RODAS`: rodas impressas opcionais (escondidas: usamos as rodas amarelas TT).
  - `REFERENCIAS_NAO_IMPRIMIR`: peças compradas (motores, Pico4Drive, bateria, sonar...).
  - `PISTA_CONTEXTO`: bocado da pista com caixas, pilares e linhas.

  Para esconder ou mostrar um grupo, clica no olho da coleção, no painel do canto superior direito.
- **Qualquer CAD** (Fusion 360, FreeCAD, Onshape): abrir `Exportacoes/RF27_V3_montagem.step`.
- **Para imprimir**: os `.stl` em `IMPRIMIR_ESTRUTURA/` (e `IMPRIMIR_RODAS/` se quiserem
  as rodas impressas). O que está em `REFERENCIAS_NAO_IMPRIMIR/` **não se imprime**:
  serve só para ver se tudo cabe.
- **Imagens prontas**: pasta `Renders/`.

## O que ainda é PROVISORIO (medir antes de imprimir tudo)

1. Motores FIT0458: o comprimento com encoder e a posição do veio (não consegui o desenho do fabricante).
2. Rodas amarelas TT: diâmetro (66 mm) e largura.
3. Microswitches com rolete: tamanho e furos (medir os do robô antigo).
4. HC-SR04: furos da placa.
5. Suporte da bateria 2S: tamanho (76 × 41 × 21 mm estimado).
6. Eletroíman: diâmetro e altura (Ø20 × 15 estimado).
7. Chapa de aço da caixa: a altura exata (só se mede na escola, ou com a caixa de teste em `06_Testes_de_Encaixe`).

Quando tiverem a medida real, mudem o número em `CAD/parametros_rf27.json` e voltem a gerar.
Imprimam primeiro a base e o nariz e experimentem com as peças reais antes de imprimir o resto.

## Como voltar a gerar

```
pip install cadquery trimesh
cd 10_RF27_V3/CAD
python gerar_rf27.py        # gera todos os STL e o STEP
python verificar_rf27.py    # colisões, tamanho, folga a rodar com a caixa
blender -b -P montar_blender.py   # opcional: .blend e imagens
```
