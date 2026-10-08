"""Verificacao reprodutivel CAD + STL. Nao confundir com ensaio fisico."""
import runpy, json, math, itertools, time
from pathlib import Path
import numpy as np
import trimesh
g=runpy.run_path(str(Path(__file__).with_name('gerar_robotfactory_v2.py')))
R=g['ROOT']; P=g['P']; parts=g['PARTS']; refs=g['REFS']; bounds=g['bb']; box=g['box']; cyl=g['cyl']; hole=g['hole']; cq=g['cq']
report={'estado':'PROVISORIO_NAO_LIBERADO_PARA_IMPRESSAO_DEFINITIVA','meshes':[],'colisoes_estrutura':[],'colisoes_referencias':[],'keepouts':[],'furos':[],'raios_opticos':[],'rotacao_rodas':[],'remocao_tampa':[]}
def overlap(a,b,eps=.01):
    x=bounds(a); y=bounds(b)
    return all(min(x[i+3],y[i+3])-max(x[i],y[i])>eps for i in range(3))
def volume(a,b):
    if not overlap(a,b): return 0.
    return max(0,a.intersect(b).Volume())
for (an,a),(bn,b) in itertools.combinations(parts.items(),2):
    v=volume(a['shape'],b['shape'])
    if v>.02: report['colisoes_estrutura'].append({'a':an,'b':bn,'volume_mm3':round(v,4)})
for pn,p in parts.items():
    for rn,r in refs.items():
        v=volume(p['shape'],r['shape'])
        if v>.02: report['colisoes_referencias'].append({'peca':pn,'referencia':rn,'volume_mm3':round(v,4)})
for p in json.loads((R/'02_Projeto_Editavel'/'manifest_v2.json').read_text(encoding='utf-8'))['parts']:
    m=trimesh.load(R/p['stl'],force='mesh'); e=m.extents
    report['meshes'].append({'name':p['name'],'watertight':bool(m.is_watertight),'winding':bool(m.is_winding_consistent),'solidos_conexos':len(m.split()),'volume_mm3':float(m.volume),'erro_volume_relativo':abs(m.volume-p['volume_mm3'])/p['volume_mm3'],'dimensoes_mm':e.tolist(),'cabe_A1_com_brim_5':bool(max(e[:2]+10)<=256 and e[2]<=256),'cabe_220_com_brim_5':bool(max(e[:2]+10)<=220 and e[2]<=250)})
for item in g['KEEPOUTS']:
    collisions=[]
    for name,p in {**parts,**refs}.items():
        if name in item['ignorar']: continue
        v=volume(item['shape'],p['shape'])
        if v>.02: collisions.append({'objeto':name,'volume_mm3':round(v,3)})
    report['keepouts'].append({'nome':item['nome'],'condicao':item['condicao'],'obstaculos':collisions})
# Todas as interfaces de base e deck, testadas com pino de 3.0 em furo 3.4.
for stage,z,base,points in [('base',g['Z'],'01_Chassis',g['base_holes']),('deck',g['deckz'],'02_Deck_Servico',g['deck_holes'])]:
    for x,y,name in points:
        probe=hole(x,y,z-1,7,3.0)
        vs=[volume(probe,parts[n]['shape']) for n in [base,name]]
        report['furos'].append({'interface':stage,'suporte':name,'xy':[x,y],'obstrucao_mm3':max(vs),'livre':max(vs)<.02})
# Verifica folga angular completa por envelope cilindrico varrido, excluindo o eixo.
for side,sgn in [('Esquerda',1),('Direita',-1)]:
    # Cubo e roda com anel ao longo de toda a circunferencia.
    wp=P['rodas']; inner=wp['y_interior']; offset=wp['cubo_altura']-wp['largura']
    env=cyl(wp['diametro_com_borracha']/2,wp['largura'],g['axle_x'],sgn*(inner+offset),g['axle_z'],(0,sgn,0)).fuse(cyl(18,offset,g['axle_x'],sgn*inner,g['axle_z'],(0,sgn,0)))
    hits=[]
    for n,v in parts.items():
        if n.startswith('22_Roda'): continue
        ov=volume(env,v['shape'])
        if ov>.02: hits.append([n,round(ov,3)])
    report['rotacao_rodas'].append({'lado':side,'obstaculos':hits,'metodo':'envelope cilindrico 360 graus, inclui orelhas do cubo'})
# Dez cilindros opticos, raio 0.4 mm: normais ideais, nao cone de visao real.
a=math.radians(P['linha']['angulo']); h=P['linha']['altura_face_ativa']; x=P['linha']['x']
for side,sgn in [('Frente',1),('Tras',-1)]:
    normal=(-sgn*math.sin(a),0,-math.cos(a)); length=h/math.cos(a)
    for yy in [-32,-16,0,16,32]:
        ray=cyl(.4,length-.6,sgn*x+normal[0]*.6,sgn*yy,h+normal[2]*.6,normal)
        hits=[n for n,v in parts.items() if volume(ray,v['shape'])>.001]
        report['raios_opticos'].append({'sensor':side,'Y':sgn*yy,'percurso_mm':length,'X_chao':sgn*(x-h*math.tan(a)),'obstaculos':hits})
cover=parts['21_Carcaca_Tampa']['shape']
for dz in [1,2,4,8,12,20,28,36,45]:
    moved=cover.translate((0,0,dz)); hits=[]
    for n,v in {**parts,**refs}.items():
        if n=='21_Carcaca_Tampa': continue
        if volume(moved,v['shape'])>.02: hits.append(n)
    report['remocao_tampa'].append({'elevacao_mm':dz,'obstaculos':hits})
# Envelope do robo inclui pneus e componentes; caixa transportada nao incluida.
allbounds=np.array([bounds(v['shape']) for v in [*parts.values(),*refs.values()]])
lo=allbounds[:,:3].min(axis=0); hi=allbounds[:,3:].max(axis=0)
report['envelope_robo_mm']=(hi-lo).tolist(); report['limite_300_geometria_nominal']=bool(max(hi-lo)<=300)
report['parafusos_estrutura']=[]; report['acesso_ferramenta']=[]
for stage,base,points in [('base','01_Chassis',g['base_holes']),('deck','02_Deck_Servico',g['deck_holes'])]:
    for x,y,n in points:
        lower=n.startswith(('03_','05_','09_','15_','07_'))
        column=n.startswith('16_')
        if column and stage=='deck': continue
        zbase=g['TOP'] if stage=='base' else g['logicz']
        if column: head=g['logicz']+1; length=55
        elif lower: head=g['TOP']; length=12
        elif n.startswith(('11','13_','18_','20_')): head=zbase+8; length=12
        elif n.startswith('08_'): head=zbase+5; length=10
        else: head=zbase+4; length=8
        shaft=hole(x,y,head-length,length-(1.5 if lower else 0),3.0)
        blocked=[]
        for nn,p in parts.items():
            v=volume(shaft,p['shape'])
            if v>.02: blocked.append([nn,round(v,3)])
        report['parafusos_estrutura'].append({'suporte':n,'xy':[x,y],'comprimento_mm':length,'tipo_cabeca':'escareada' if lower else 'cilindrica + anilha 1.0 mm','obstrucao_haste':blocked})
        tool=cyl(2.5,60,x,y,head+(0.1 if lower else 3.1))
        hits=[nn for nn,p in parts.items() if volume(tool,p['shape'])>.02]
        # A lista nao e ocultada: explicita o que retirar antes de apertar.
        report['acesso_ferramenta'].append({'suporte':n,'xy':[x,y],'ferramenta_diam_mm':5,'profundidade_mm':60,'retirar_antes':hits,'metodo':'cilindro vertical; referencias eletricas desconhecidas requerem confirmacao fisica'})
report['parafusos_m3_sem_obstrucao']=all(not a['obstrucao_haste'] for a in report['parafusos_estrutura'])
# Caixa no plano de contacto: volume completo e tamanho maximo tolerado.
crate=box(63,94.5,68.25,P['magneto']['face_x']+31.5,0,0)
report['contacto_caixa']={'obstaculos':[n for n,v in parts.items() if volume(crate,v['shape'])>.02],'posicao_face_x':P['magneto']['face_x'],'nota':'microswitches mostrados comprimidos; tolerancia de altura da chapa nao especificada, precisa medicao'}
report['distancia_optica_curso_mm']=[(h-4)/math.cos(a),(h+4)/math.cos(a)]
report['apertura']={'min_mm':130*.95,'nose_largura_mm':115,'folga_total_mm':130*.95-115,'caixa_largura_max_mm':90*1.05,'HC_fundo_mm':g['hz']-10,'caixa_altura_max_mm':65*1.05,'nota':'Apenas nariz cabe na abertura; chassis/rodas ficam fora. Profundidade de recolha real por ensaiar.'}
# Massa calculada de impressos com fator de preenchimento efetivo explicito, nao FEA.
masses=[]
for n,v in parts.items(): masses.append((n,v['shape'].Volume()*1.27/1000*.70,v['shape'].Center().toTuple()))
for n,v in refs.items():
    if v['mass_g']: masses.append((n,v['mass_g'],v['shape'].Center().toTuple()))
total=sum(v[1] for v in masses); com=np.sum([np.array(v[2])*v[1] for v in masses],axis=0)/total
report['estabilidade_estimativa']={'massa_g':total,'CG_mm':com.tolist(),'premissas':'PETG 1.27 g/cm3; volume CAD x 70% efetivo; massas comerciais estimadas; sem cablagem nem caixa. NAO valida estabilidade dinamica.','apoios_xy':[[g['axle_x'],-101],[g['axle_x'],101],[80,0]],'CG_longitudinal_dentro':bool(g['axle_x']<com[0]<80)}
report['limites_validacao']=['Conectores e componentes desconhecidos sao envelopes; verificar com componentes comprados.','Nao executado fatiador nem teste de impressao; manifold e dimensao nao bastam para validar fabricacao.','Nao ensaiadas rigidez, fadiga, calor, aderencia, leitura IR inclinada e massa da caixa.','Furos de sensores/shield, eixos TT, magneto e bateria permanecem provisórios.','Acesso de ferramenta verificado separadamente por cilindros no relatorio de interfaces; confirmar comprimentos reais.']
out=R/'05_Montagem_e_Verificacao'/'validacao_v2.json'; out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
for key in ['colisoes_estrutura','colisoes_referencias','keepouts','rotacao_rodas','remocao_tampa']:
    print(key+': '+json.dumps(report[key],ensure_ascii=False),flush=True)
print('Furos bloqueados: '+json.dumps([a for a in report['furos'] if not a['livre']]))
print('Malhas falhadas: '+json.dumps([a for a in report['meshes'] if not(a['watertight'] and a['winding'] and a['solidos_conexos']==1)]))
print('Envelope: '+str(report['envelope_robo_mm']))
print('Parafusos bloqueados: '+json.dumps([s for s in report['parafusos_estrutura'] if s['obstrucao_haste']]))
