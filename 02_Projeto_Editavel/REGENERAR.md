# Projeto paramétrico

Fonte de verdade: `gerar_robotfactory_v2.py` + `parametros_v2.json`, usando CadQuery/OCP. Os parâmetros globais e os parâmetros das peças desconhecidas ficam no JSON; posições internas, rasgos e interfaces auxiliares são editáveis nas secções comentadas do script. Alterações grandes podem exigir reimplantação dos suportes; o código não é um otimizador automático de empacotamento.

O STEP contém sólidos BRep válidos, não uma malha renomeada. O `.blend` é uma cena de inspeção/edição de malhas em mm com os scripts incorporados. Modificar uma malha no Blender não atualiza automaticamente o CAD nem os STL: regenerar a partir da fonte para manter coerência.

Ambiente usado durante a geração: Python num ambiente virtual isolado e Blender 5.2.2 LTS. Os ficheiros finais não dependem desse ambiente continuar a existir. Para recriar noutro ambiente Python compatível, instalar as bibliotecas listadas em `requirements.txt` num ambiente virtual e executar:

```powershell
python .\diagrama_sensores.py
python .\verificar_v2.py
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' --background --python .\visualizar_blender_v2.py
python .\fechar_documentacao.py
```

`verificar_v2.py` regenera a geometria e executa os testes. Estes comandos substituem apenas os ficheiros V2 gerados; não alteram `00_Originais`. Antes de fazer uma nova revisão pessoal, copiar a pasta V2 para preservar o estado que se pretende guardar.

Cada STL é gerado de uma entrada explícita da whitelist `PARTS`, validada para um único sólido. Referências e ferramentas têm registos separados, excluídos do exportador mesmo que estejam visíveis. A escala STL é 1 unidade numérica = 1 mm; o importador do fatiador deve interpretar mm.

Verificar novamente após qualquer alteração: colisões CAD, alinhamento dos furos, comprimentos dos parafusos, percursos de manutenção, alcance dos sensores, cama e dimensões exportadas. Os resultados da revisão anterior não validam geometrias alteradas.
