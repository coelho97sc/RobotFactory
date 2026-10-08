"""Gera inventarios, proveniencia SHA256 e resumo a partir dos testes executados."""
from pathlib import Path
import json, csv, hashlib, importlib.metadata, zipfile
import cadquery as cq
import trimesh
R=Path(__file__).resolve().parents[1]; CAD=R/'02_Projeto_Editavel'; DOC=R/'05_Montagem_e_Verificacao'
m=json.loads((CAD/'manifest_v2.json').read_text(encoding='utf-8'))
v=json.loads((DOC/'validacao_v2.json').read_text(encoding='utf-8'))
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def table(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,delimiter=';'); w.writerow(header); w.writerows(rows)
actual={p.stem for p in (R/'03_STL_Para_Imprimir').glob('*.stl')}
allowed=set(m['whitelist_imprimivel']); assert actual==allowed,('EXPORTACAO_DIVERGENTE',actual^allowed)
extra={'whitelist_exata':actual==allowed,'numero_pecas':len(actual),'malhas_ensaio':[],'STEP':{},'dimensoes_exportadas':[],'versoes':{}}
for module in ['cadquery','trimesh','numpy','matplotlib']: extra['versoes'][module]=importlib.metadata.version(module)
step=cq.importers.importStep(str(CAD/'RobotFactory_Pico_V2_Estrutura.step')).val()
extra['STEP']={'valido':step.isValid(),'numero_solidos':len(step.Solids()),'volume_mm3':step.Volume()}
for p in m['parts']:
    t=trimesh.load(R/p['stl'],force='mesh'); e=t.extents; b=p['bounds_print']; desired=[b[i+3]-b[i] for i in range(3)]
    err=max(abs(float(e[i])-desired[i]) for i in range(3))
    extra['dimensoes_exportadas'].append({'peca':p['name'],'erro_max_mm':err,'passa_0p15mm':err<.15,'zmin_mm':float(t.bounds[0,2])})
for p in (R/'06_Testes_de_Encaixe').glob('*.stl'):
    t=trimesh.load(p,force='mesh'); extra['malhas_ensaio'].append({'ficheiro':p.name,'fechada':bool(t.is_watertight),'orientacao_consistente':bool(t.is_winding_consistent),'solidos':len(t.split()),'volume_mm3':float(t.volume)})
(DOC/'auditoria_final.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2),encoding='utf-8')
table(DOC/'LISTA_PECAS_E_IMPRESSAO.csv',['Ficheiro','Quantidade','Categoria','X_mm','Y_mm','Z_mm','Orientacao_e_notas'],[[p['name']+'.stl',1,p['category'],*[round(p['bounds_print'][i+3]-p['bounds_print'][i],3) for i in range(3)],p['note']] for p in m['parts']])
toolrows=[]
for a in v['acesso_ferramenta']:
    toolrows.append([a['suporte'],*a['xy'],a['ferramenta_diam_mm'],', '.join(a['retirar_antes']) or 'Nenhuma peca impressa obstrui no estado nominal'])
table(DOC/'ACESSO_FERRAMENTAS.csv',['Fixacao','X_mm','Y_mm','Diam_ferramenta_mm','Retirar_antes_de_apertar'],toolrows)

# Inventário opcional do arquivo local. Esta informação não é publicada no GitHub.
rows=[]
for p in sorted((R/'00_Originais').rglob('*')):
    if not p.is_file(): continue
    rel=p.relative_to(R/'00_Originais')
    rows.append([str(rel),'arquivo local não publicado',p.stat().st_size,digest(p),'não aplicável'])
table(R/'01_Referencias_e_Medidas'/'ORIGENS_E_COPIAS_SHA256.csv',['Copia_em_00_Originais','Origem','Bytes','SHA256_da_copia','Copia_identica_a_origem'],rows)
notidentical=[r for r in rows if r[-1] is False]
extra['copias_originais']={'ficheiros':len(rows),'diferentes_da_origem':len(notidentical)}
assert not notidentical,notidentical

flat=[]
for mesh in v['meshes']:
    flat.append(f"| {mesh['name']} | {' × '.join(f'{d:.2f}' for d in mesh['dimensoes_mm'])} | {mesh['solidos_conexos']} | {'Sim' if mesh['watertight'] and mesh['winding'] else 'NAO'} | {'Sim' if mesh['cabe_A1_com_brim_5'] else 'NAO'} |")
extent=' × '.join(f'{d:.1f}' for d in v['envelope_robo_mm'])
failed=[a for a in v['parafusos_estrutura'] if a['obstrucao_haste']]
report=f'''# Relatório de verificação — V2

**Estado: protótipo paramétrico provisório. Não liberado para impressão definitiva.**

Os testes abaixo foram executados sobre os sólidos e ficheiros exportados. Nenhum teste físico foi simulado como se tivesse acontecido.

## Resultados digitais

- Exportação por whitelist: {len(actual)} STL mecânicos, exatamente os nomes autorizados. As {len(m['references'])} referências comerciais/envelopes e as ferramentas ficam fora dessa pasta.
- STEP reimportado: válido = {extra['STEP']['valido']}; {extra['STEP']['numero_solidos']} sólidos. Fonte CAD paramétrica: Python + JSON. A cena Blender é uma representação de malhas separada.
- Colisões entre peças impressas: {len(v['colisoes_estrutura'])}. Entre impressos e referências: {len(v['colisoes_referencias'])}. Interseção BRep, filtro de caixas >0,01 mm e limiar de volume 0,02 mm³. Contactos tangentes projetados são permitidos.
- Furos de interface base/deck: {len(v['furos'])} posições testadas com pino Ø3,0 em passagem Ø3,4; bloqueados = {sum(not x['livre'] for x in v['furos'])}.
- Hastes dos parafusos estruturais: {len(v['parafusos_estrutura'])} verificadas com comprimentos e anilhamentos documentados; bloqueadas = {len(failed)}. As fixações próprias dos componentes desconhecidos e rosca do íman continuam por confirmar.
- Ferramenta Ø5 × 60: lista real de peças obstrutivas em `ACESSO_FERRAMENTAS.csv`. **Não significa acesso a todos os parafusos com o robô fechado.** Montar suportes inferiores antes de placas/deck; retirar tampa/deck/módulos conforme a lista. Cabeças e porcas reais precisam de confirmação.
- Envelope completo nominal: {extent} mm; limite 300 em cada eixo = {v['limite_300_geometria_nominal']}. Não equivale à aprovação de todos os requisitos do regulamento.
- Rodas: envelopes de rotação 360° (pneu R36 e cubo/orelhas R18) sem colisões com impressos. Eixo DD nominal encaixa na cavidade; perfil e retenção reais dependem do cupão.
- Dez normais óticas centrais, cilindros de raio 0,4 mm, sem obstáculos impressos. Ângulo 45° em Y; percurso central 24,04 mm a Z17. Curso de Z13–21 corresponde a 18,38–29,70 mm. Não foi simulado o cone ótico, reflexão ou desempenho de leitura.
- Tampa elevada nas posições 1, 2, 4, 8, 12, 20, 28, 36 e 45 mm: sem colisões. Amostragem discreta, não análise contínua de movimento/flexibilidade.
- Bateria: volume varrido retilíneo para trás livre **depois de desligar e retirar a cassete IR traseira e abrir correias**. Não pode atravessar o sensor montado.
- Caixa máxima 63 × 94,5 × 68,25 no plano de contacto: obstáculos impressos = {len(v['contacto_caixa']['obstaculos'])}. Microswitches representados comprimidos; alinhar com a chapa real. Nariz 115 vs abertura conservadora 123,5; confirmar a aproximação e profundidade na pista real.
- Reservas de USB, BOOTSEL, conversores e manutenção: sem interferências nos volumes definidos. Envelopes de conectores genéricos não comprovam que uma ficha específica cabe; medir antes de comprar/imprimir.
- Todos os STL estão numericamente em mm e foram comparados com as caixas CAD: erro máximo permitido 0,15 mm, resultado global = {all(x['passa_0p15mm'] for x in extra['dimensoes_exportadas'])}. STL não codifica unidade de forma fiável: importar a 100% em mm.

## Verificação dos STL

As dimensões abaixo referem-se à orientação de impressão, não à montagem.

| Peça | Dimensões STL em mm | Sólidos | Fechada/orientada | A1 com brim 5 |
|---|---|---:|---|---|
{chr(10).join(flat)}

## Estabilidade e cargas: não certificadas

Estimativa ilustrativa de massa: {v['estabilidade_estimativa']['massa_g']:.0f} g; centro de massa aproximado ({', '.join(f'{x:.1f}' for x in v['estabilidade_estimativa']['CG_mm'])}) mm. Hipóteses: PETG 1,27 g/cm³, 70% de ocupação efetiva do volume CAD e massas comerciais estimadas. Faltam ferragens/chicotes e a massa da caixa. A projeção longitudinal está entre eixo e patim, mas isto não valida estabilidade dinâmica, travagem, rampa, aderência nem carga do íman. Medir massas/CG, confirmar todos os apoios e testar com caixa apoiada no chão.

## O que falta para aprovar a impressão definitiva

1. Confirmar componentes e todas as medidas pendentes da tabela de fontes.
2. Ensaiar cubos DD, porcas, furos e suportes IR na A1.
3. Verificar fichas ligadas, raio de curva, acessos, cabeças dos parafusos e caminho de montagem com ferragens reais. O CAD contém volumes simplificados, não geometria exata de todos os componentes.
4. Fatiar e inspecionar cada camada; confirmar suportes removíveis, orientação, espessuras locais e primeira camada. Não foi executado um fatiador nesta entrega.
5. Ensaiar aquecimento do íman/conversores, esforço do nariz, flexão do patim, aperto dos TT e cubos. Não foi feita FEA nem ensaio de resistência/fadiga.
6. Ensaiar sensores inclinados nos dois sentidos, calibração dos dez canais e níveis elétricos 3,3 V.
7. Ensaiar recolha/transporte/entrega de caixa e conformidade global na pista real.

Ficheiros brutos: `validacao_v2.json`, `auditoria_final.json`, `ACESSO_FERRAMENTAS.csv`. Arquivo local: {len(rows)} ficheiros inventariados por SHA256; diferenças detetadas = {len(notidentical)}. A proveniência detalhada permanece no arquivo local e não é publicada no GitHub.
'''
(DOC/'RELATORIO_VERIFICACAO.md').write_text(report,encoding='utf-8')
(DOC/'auditoria_final.json').write_text(json.dumps(extra,ensure_ascii=False,indent=2),encoding='utf-8')
gate={'stl':all(x['watertight'] and x['winding'] and x['solidos_conexos']==1 and x['cabe_A1_com_brim_5'] for x in v['meshes']),'sem_colisoes':not v['colisoes_estrutura'] and not v['colisoes_referencias'],'sem_hastes_bloqueadas':not failed,'passagens':all(x['livre'] for x in v['furos']),'step':extra['STEP']['valido'] and extra['STEP']['numero_solidos']==34,'escala':all(x['passa_0p15mm'] for x in extra['dimensoes_exportadas'])}
gate['ferramenta_sem_autobloqueio']=all(x['suporte'] not in x['retirar_antes'] for x in v['acesso_ferramenta'])
print(json.dumps({'gate_digital':gate,'originais':len(rows),'versoes':extra['versoes']},ensure_ascii=False))
assert all(gate.values()),'Nao empacotar sem corrigir os testes digitais falhados.'
if '--zip' in __import__('sys').argv:
    target=R/'RobotFactory_Pico_V2_PROVISORIO.zip'
    # Pacote V2 sem duplicar os volumosos backups, que permanecem na pasta pedida.
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in sorted(R.rglob('*')):
            rel=p.relative_to(R)
            private_or_derived=(
                rel.parts[0]=='00_Originais'
                or rel.as_posix() in {
                    '01_Referencias_e_Medidas/RaF_Lite_2026_Rules.pdf',
                    '01_Referencias_e_Medidas/ORIGENS_E_COPIAS_SHA256.csv',
                    '01_Referencias_e_Medidas/Waveshare_Tracker_dimensoes_oficial.jpg',
                }
                or rel.parts[:2]==('04_Visualizacao','Malhas_Apenas_Visualizacao')
            )
            if not p.is_file() or p==target or private_or_derived or p.suffix=='.blend1' or '.git' in rel.parts: continue
            z.write(p,Path('RobotFactory_Pico')/rel)
    with zipfile.ZipFile(target) as z: assert z.testzip() is None
    print('ZIP_V2_VERIFICADO: '+str(target))
