# Contribuir

Obrigado por melhorar o RobotFactory Pico. O objetivo é manter um projeto mecânico reproduzível, verificável e honesto sobre o que ainda é provisório.

## Antes de alterar geometria

1. Abrir uma issue com fotografias sem dados pessoais e medições obtidas por paquímetro.
2. Identificar o componente e a revisão exatos.
3. Indicar origem de cada cota: desenho técnico, medição física ou hipótese provisória.
4. Evitar deduzir medidas exatas de fotografias sem escala.

## Fluxo recomendado

1. Criar um branch a partir de `main`.
2. Alterar `parametros_v2.json` e/ou o gerador CadQuery.
3. Executar `verificar_v2.py` e confirmar o gate digital completo.
4. Atualizar documentação e renders afetados.
5. Não adicionar componentes comerciais à whitelist de impressão.
6. Submeter pull request com medidas antes/depois, resultado dos testes e fotografias da peça impressa quando existirem.

## Regras dos ficheiros

- Um STL por sólido imprimível; unidade numérica mm.
- Motores, placas, sensores, bateria, íman, ferragens e cabos são apenas referências.
- Não adicionar G-code sem indicar impressora, filamento, perfil e riscos.
- Não enviar prompts, ficheiros privados, regras redistribuídas sem autorização ou fotografias identificáveis de terceiros.
- Ficheiros maiores ou derivados devem ser regeneráveis a partir da fonte sempre que possível.

## Licença das contribuições

Ao contribuir para o Covered Source, aceita disponibilizar a contribuição sob CERN-OHL-S-2.0 e declara ter o direito de o fazer. Alterações distribuídas devem conservar avisos e identificar data e natureza da modificação conforme a licença.
