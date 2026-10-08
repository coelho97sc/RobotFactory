"""RobotFactory Pico V2. CAD em mm, parametrico por regeneracao CadQuery/OCP.

NAO e validacao fisica. Registo fechado de pecas exportaveis; referencias nunca
passam pelo exportador de impressao. Executar este script, depois verificar_v2.py.
Todos os furos usam coordenadas absolutas, nunca a origem implicita de uma face.
"""
from pathlib import Path
import json, math, time
import cadquery as cq

ROOT=Path(__file__).resolve().parents[1]
P=json.loads(Path(__file__).with_name('parametros_v2.json').read_text(encoding='utf-8'))
OUT=ROOT/'03_STL_Para_Imprimir'; CAD=ROOT/'02_Projeto_Editavel'; VIS=ROOT/'04_Visualizacao'
MESH=VIS/'Malhas_Apenas_Visualizacao'; MESH.mkdir(exist_ok=True)
PARTS={}; REFS={}; JOINTS=[]; HOLES=[]; KEEPOUTS=[]
F=P['fixacoes']; D=F['m3_passagem']; Z=P['chassis']['z']; T=P['chassis']['espessura']; TOP=Z+T

def box(l,w,h,x=0,y=0,z=0):
    return cq.Workplane('XY').box(l,w,h,centered=(True,True,False)).val().translate((x,y,z))
def cyl(r,h,x=0,y=0,z=0,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,cq.Vector(x,y,z),cq.Vector(*axis))
def rounded(l,w,h,x=0,y=0,z=0,r=3):
    return cq.Workplane('XY').box(l,w,h,centered=(True,True,False)).edges('|Z').fillet(r).val().translate((x,y,z))
def union(*shapes):
    result=shapes[0]
    for s in shapes[1:]: result=result.fuse(s)
    return result.clean()
def cut(shape,*tools):
    for s in tools: shape=shape.cut(s)
    return shape.clean()
def hole(x,y,z,h,d=D,axis=(0,0,1)): return cyl(d/2,h,x,y,z,axis)
def nut(x,y,z,depth=2.6,af=5.7,axis='z'):
    s=cq.Workplane('XY').polygon(6,af/math.cos(math.pi/6)).extrude(depth).val()
    if axis=='x': s=s.rotate((0,0,0),(0,1,0),90)
    if axis=='y': s=s.rotate((0,0,0),(1,0,0),-90)
    return s.translate((x,y,z))
def slotx(x,y,z,length,width,height):
    return union(box(length-width,width,height,x,y,z),cyl(width/2,height,x-(length-width)/2,y,z),cyl(width/2,height,x+(length-width)/2,y,z))
def slotz_x(x,y,z,length,width,depth):
    return slotx(0,0,0,length,width,depth).rotate((0,0,0),(0,1,0),90).translate((x,y,z))
def trans(s,angle=0,offset=(0,0,0),axis=(0,0,1)):
    return s.rotate((0,0,0),axis,angle).translate(offset) if angle else s.translate(offset)
def bb(s):
    b=s.BoundingBox(); return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def part(name,s,category='IMPRIMIR_ESTRUTURA',rot=(0,0,0),note='',mass=None):
    assert name not in PARTS
    s=s.clean(); assert s.isValid(), name+' CAD invalido'
    assert len(s.Solids())==1,(name,'tem varios solidos',len(s.Solids()))
    PARTS[name]={'shape':s,'category':category,'rotation':rot,'note':note,'mass_g':mass}
    print('CAD '+name,flush=True); return s
def ref(name,s,status='PROVISORIO',mass=0):
    REFS[name]={'shape':s,'status':status,'mass_g':mass}; return s
def joint(label,names,points,axis=(0,0,1),diam=D,hardware='M3'):
    JOINTS.append({'nome':label,'pecas':names,'pontos':points,'eixo':axis,'diametro':diam,'fixacao':hardware})
def keep(label,s,ignore=(),condition='montado'):
    KEEPOUTS.append({'nome':label,'shape':s,'ignorar':list(ignore),'condicao':condition})
def drilled_pcb(l,w,z,x,y,holepoints,dh=3.2,th=1.6):
    return cut(box(l,w,th,x,y,z),*[hole(px,py,z-1,th+2,dh) for px,py in holepoints])

# Interfaces estruturais partilhadas. O chassis e perfurado apenas no fim.
base_holes=[]; deck_holes=[]
def basebolt(x,y,label): base_holes.append((x,y,label))
def deckbolt(x,y,label): deck_holes.append((x,y,label))

# Motores TT: berco aparafusado ao chassis pelos extremos, com calcos elastomeros.
m=P['motor']; mx=m['x']; my=m['y']; ml=m['comprimento']; mw=m['largura']; mh=m['altura']; mz=m['z']; axle_x=mx+m['eixo_offset_x']; axle_z=m['eixo_z']
for side,sgn in [('Esquerdo',1),('Direito',-1)]:
    y=sgn*my; name='03_Suporte_Motor_'+side
    inner_l=ml+1.2; inner_w=mw+1.2
    # Envelope exterior continua a ter uma abertura superior, fechada pelo chassis.
    outer=rounded(inner_l+6,inner_w+6,Z-14,mx,y,14,2)
    cavity=box(inner_l,inner_w,Z-16+2,mx,y,16)
    saddle=cut(outer,cavity)
    flanges=[]; pts=[]
    for sx in [-1,1]:
        xx=mx+sx*(ml/2+7)
        flanges.append(rounded(14,16,4,xx,y,Z-4,2))
        pts.append((xx,y)); basebolt(xx,y,name)
    saddle=union(saddle,*flanges)
    # Janela de eixo e janela traseira para fios, sem aprisionar o motor.
    saddle=cut(saddle,hole(axle_x,y-25,axle_z,50,10,(0,1,0)),box(10,12,16,mx-ml/2-2,y,mz+10))
    for xx,yy in pts: saddle=cut(saddle,hole(xx,yy,Z-6,8),nut(xx,yy,Z-4,2.6))
    part(name,saddle,note='Abertura para cima; PETG 5 perimetros; calcos silicone 1 mm inferior e 3 mm superior, ajustar ao TT real.')
    joint('Motor '+side,['01_Chassis',name],[(xx,yy,Z-5) for xx,yy in pts],hardware='2x M3x12 escareado + porca M3 cativa')
    motor=box(ml,mw,mh,mx,y,mz)
    ref('Motor_TT_'+side,motor,mass=50)
    sy=sgn*(my+mw/2)
    shaft=cyl(m['eixo_diametro']/2,m['eixo_comprimento'],axle_x,sy,axle_z,(0,sgn,0))
    # Perfil DD de referencia, nao circular; cortar os dois planos em Z.
    shaft=shaft.intersect(box(20,240,m['eixo_entre_planos'],axle_x,0,axle_z-m['eixo_entre_planos']/2))
    ref('Eixo_DD_'+side,shaft)
    ref('Calco_inferior_motor_'+side,box(55,mw,1,mx,y,16))
    ref('Calco_superior_motor_'+side,box(55,mw,3,mx,y,55))

# Bandeja bateria baixa: retirada para tras entre os motores, depois de soltar correia.
b=P['bateria']; bx=b['x']; bl=b['comprimento']; bw=b['largura']; bz=b['z']; bh=b['altura']
battery=box(bl,bw,bh,bx,0,bz)
tray=rounded(bl+6,bw+10,3,bx,0,bz-3,3)
tray=union(tray,box(bl+6,3,8,bx,bw/2+3.5,bz-1),box(bl+6,3,8,bx,-bw/2-3.5,bz-1),box(3,bw+10,8,bx+bl/2+1.5,0,bz-1))
traypts=[]
for yy in [-bw/2-5,bw/2+5]:
    for xx in [bx-bl/2+6,bx+bl/2-6]:
        tray=union(tray,box(9,5,Z-(bz-3),xx,yy,bz-3),box(14,12,4,xx,yy,Z-4))
        traypts.append((xx,yy)); basebolt(xx,yy,'09_Bandeja_Bateria')
for xx,yy in traypts:
    pocket=nut(0,0,0).rotate((0,0,0),(0,0,1),30).translate((xx,yy,Z-4))
    tray=cut(tray,hole(xx,yy,Z-11,14),pocket,box(5.8,10,2.6,xx,yy+(4 if yy>0 else -4),Z-4))
for xx in [bx-22,bx+22]:
    for yy in [-bw/2-1,bw/2+1]: tray=cut(tray,box(12,2.2,7,xx,yy,bz-5))
part('09_Bandeja_Bateria',tray,note='Imprimir fundo na mesa. 2 correias 10 mm, espuma 1 mm; tirar bateria no sentido -X.')
joint('Bateria',['01_Chassis','09_Bandeja_Bateria'],[(x,y,Z-5) for x,y in traypts],hardware='4x M3x12 escareado + porca cativa de insercao lateral')
ref('Bateria_2S_protegida',battery,mass=105)
ref('Ficha_bateria',box(14,16,10,bx-bl/2-7,0,bz+5))
keep('Extracao_bateria_para_tras',box(bl+180,bw,bh,bx-90,0,bz),('09_Bandeja_Bateria','Bateria_2S_protegida','Ficha_bateria','06_Portasensor_45_Tras','Tracker_PCB_Tras','Ficha_tracker_Tras',*[f'Optica_Tras_{i}' for i in range(5)]),'desligar ficha, abrir correias e retirar cassete IR traseira (4 M3); chassis e guia ficam montados')

# Apoio passivo frontal: patim impresso + pelicula de desgaste PTFE comercial.
caster=union(cyl(10,4,80,0,2),cyl(6,Z-5,80,0,5),rounded(28,22,4,80,0,Z-4,3))
cpts=[(70,0),(90,0)]
for x,y in cpts: caster=cut(caster,hole(x,y,Z-5,7),nut(x,y,Z-4)); basebolt(x,y,'15_Patim')
part('15_Patim',caster,note='Brim 5 mm, patim na mesa. PTFE 2 mm comercial na base; ensaiar atrito e estabilidade.')
joint('Patim',['01_Chassis','15_Patim'],[(x,y,Z-5) for x,y in cpts],hardware='2x M3x12 escareado + porca cativa')
ref('Pastilha_PTFE_comercial',cyl(10,2,80,0,0))

# Sensores: duas copias simetricas, inclinacao +45/-45 sobre Y.
s=P['linha']; angle=s['angulo']; sx=s['x']; sh=s['altura_face_ativa']; sl=s['comprimento_y']; sw=s['largura_x']; hp=s['furos_passo_y']
def optical(solid): return trans(solid,angle,(sx,0,sh),(0,1,0))
for side,sgn in [('Frente',1),('Tras',-1)]:
    rotate=lambda shape: trans(shape,0 if sgn==1 else 180)
    railname='05_Guia_Linha_'+side; pname='06_Portasensor_45_'+side
    rails=[]; pts=[]
    for yy in [-46,46]:
        r=union(box(22,9,4,101,yy,Z-4),box(6,9,30,110,yy,28),box(18,9,7,103,yy,50))
        r=cut(r,slotz_x(106,yy,36,20,D,9),hole(94,yy,Z-10,14),nut(94,yy,Z-4))
        r=cut(r,box(9,5.8,2.6,90,yy,Z-4))
        rails.append(r); pts.append((sgn*94,sgn*yy)); basebolt(sgn*94,sgn*yy,railname)
    # Travessa superior une as guias sem passar no caminho optico.
    rail=union(*rails,box(6,92,4,110,0,50))
    part(railname,rotate(rail),rot=(90,0,0),note='Guia vertical, quatro M3 com anilhas; curso ±4 mm. Imprimir de lado com suporte so na travessa se necessario.')
    joint('Guia '+side,['01_Chassis',railname],[(x,y,Z-5) for x,y in pts],hardware='2x M3x12 escareado + porca cativa de insercao lateral')
    fx=s['furos_offset_x_ativo']; pcx=s['centro_pcb_offset_x_ativo']
    local=box(sw,96,3,pcx,0,9)
    for yy in [-hp/2,hp/2]:
        local=union(local,cyl(3,3.4,fx,yy,5.6))
        local=cut(local,hole(fx,yy,5,9,2.8),nut(fx,yy,9.7,2.3,5.2))
    # Janela da ficha no lado inativo. Mantem nervuras laterais.
    local=cut(local,box(14,20,9,pcx,0,7))
    carrier=optical(local)
    for yy in [-46,46]:
        ear=box(6,8,16,116,yy,28)
        for zz in [32,40]: ear=cut(ear,hole(111,yy,zz,9,D,(1,0,0)),nut(116.4,yy,zz,2.6,5.7,'x'))
        carrier=union(carrier,ear)
    part(pname,rotate(carrier),rot=(0,-angle if sgn==1 else angle,0),note='Face plana traseira na mesa; suporte local nos pequenos ressaltos. Porcas M2.5; passo dos furos ainda a medir.')
    joint('Altura sensor '+side,[railname,pname],[(sgn*106,sgn*yy,zz) for yy in [-46,46] for zz in [32,40]],axis=(sgn,0,0),hardware='4x M3x16 + porca cativa + anilhas')
    pcb=box(sw,sl,1.6,pcx,0,4)
    for yy in [-hp/2,hp/2]: pcb=cut(pcb,hole(fx,yy,3,4,3))
    # Os componentes ativos estao no lado oposto ao suporte.
    active=[box(6,8,4,0,yy,0) for yy in [-32,-16,0,16,32]]
    ref('Tracker_PCB_'+side,rotate(optical(pcb)),status='NOMINAL_FABRICANTE; FUROS_PROVISORIOS',mass=7)
    for i,a in enumerate(active): ref('Optica_'+side+'_'+str(i),rotate(optical(a)))
    ref('Ficha_tracker_'+side,rotate(optical(box(8,18,8,pcx,0,5.6))))
    keep('Troca_tracker_'+side,rotate(optical(box(sw+1,sl+1,8,0,0,-8))),('Tracker_PCB_'+side,),'soltar os 2 parafusos da placa; desligar a ficha')

# Nose estrutural. A face real do iman fica livre; apenas a armação e impressa.
mag=P['magneto']; face=mag['face_x']; magnet_back=face-mag['comprimento']; frame_front=magnet_back-2; frame_back=frame_front-4
nose=union(box(frame_front-89,7,4,(frame_front+89)/2,54,Z-4),box(frame_front-89,7,4,(frame_front+89)/2,-54,Z-4),box(6,7,Z-15,frame_front-3,54,15),box(6,7,Z-15,frame_front-3,-54,15),box(4,115,30,frame_front-2,0,15))
nose=cut(nose,slotz_x(frame_back-1,0,mag['z'],mag['curso_vertical']+4.6,4.6,6),box(8,5,12,frame_front-2,14,29))
npts=[(94,-54),(94,54)]
for xx,yy in npts: nose=cut(nose,hole(xx,yy,Z-5,7),nut(xx,yy,Z-4)); basebolt(xx,yy,'07_Suporte_Eletroiman')
part('07_Suporte_Eletroiman',nose,rot=(0,90,0),note='Face traseira da travessa na mesa; suporte nas orelhas. M4 a confirmar; anilha termica silicone/fibra 2 mm, sem encostar corpo quente ao PETG.')
joint('Nose',['01_Chassis','07_Suporte_Eletroiman'],[(x,y,Z-5) for x,y in npts],hardware='2x M3x12 escareado + porca cativa')
ref('Eletroiman_P20_15',cyl(mag['diametro']/2,mag['comprimento'],magnet_back,0,mag['z'],(1,0,0)),mass=40)
ref('Anilha_termica_magneto',cut(cyl(5,2,frame_front,0,mag['z'],(1,0,0)),hole(frame_front-1,0,mag['z'],4,4.6,(1,0,0))))
keep('Face_iman_contacto',box(2,20,20,face+1,0,mag['z']-10),(),'caixa encosta pela frente; centro de chapa a medir')

# Dois microswitches, carris longitudinais para ajustar curso do contacto.
for side,yy in [('Esquerdo',33),('Direito',-33)]:
    name='14_Suporte_Microswitch_'+side
    plate=box(15,16,3,face-9.5,yy,38)
    # parede em X apoia na travessa do nariz; dois M3 independentes da fixacao do iman
    plate=union(plate,box(4,16,16,frame_front+2,yy,25))
    for dy in [-5,5]:
        plate=cut(plate,hole(frame_back-1,yy+dy,31,10,D,(1,0,0)),nut(frame_front+1.4,yy+dy,31,2.6,5.7,'x'))
        PARTS['07_Suporte_Eletroiman']['shape']=cut(PARTS['07_Suporte_Eletroiman']['shape'],hole(frame_back-1,yy+dy,31,6,D,(1,0,0)))
    for dy in [-5,5]: plate=cut(plate,slotx(face-9,yy+dy,37,12,2.4,5))
    part(name,plate,note='Ajustar alavanca para atuar 0.5-1 mm antes da face do iman e permitir recuo. Medir microswitch real.')
    ref('Microswitch_'+side,box(12,14,10,face-9,yy,41),mass=5)
    # Alavanca mostrada comprimida, nao obstrui o plano de contacto.
    ref('Alavanca_comprimida_'+side,box(9,3,1,face-4.5,yy,45))
    joint('Contacto '+side,['07_Suporte_Eletroiman',name],[(frame_back-1,yy+dy,31) for dy in [-5,5]],axis=(1,0,0),hardware='2x M3x12 + porca cativa; 2x M2x12 na placa')

# HC-SR04: suporte vazio em U, abaixo do deck superior e acima da caixa.
hc=P['hc_sr04']; hx=106; hz=87
holder=union(box(14,54,4,103,0,TOP),box(4,54,37,hx,0,TOP),box(9,5,14,105,-24,TOP),box(9,5,14,105,24,TOP))
holder=cut(holder,box(8,34,14,hx,0,hz-7))
hpts=[(99,-23),(99,23)]
for xx,yy in hpts:
    holder=cut(holder,hole(xx,yy,TOP-1,6),hole(xx,yy,TOP+4,40,6.4))
    basebolt(xx,yy,'08_Suporte_HC_SR04')
for yy in [-hc['furos_y']/2,hc['furos_y']/2]:
    for zz in [hz-hc['furos_z']/2,hz+hc['furos_z']/2]: holder=cut(holder,hole(hx-3,yy,zz,6,2.4,(1,0,0)))
part('08_Suporte_HC_SR04',holder,rot=(0,-90,0),note='Deitar face traseira na mesa. Placa real 3 mm a frente com distanciadores M2; medir furos.')
joint('HC base',['01_Chassis','08_Suporte_HC_SR04'],[(x,y,Z-1) for x,y in hpts],hardware='2x M3x10 + anilhamento 1 mm + porca na base')
hcpcb=box(1.6,hc['largura_y'],hc['altura_z'],111,0,hz-10)
for yy in [-hc['furos_y']/2,hc['furos_y']/2]:
    for zz in [hz-hc['furos_z']/2,hz+hc['furos_z']/2]: hcpcb=cut(hcpcb,hole(109,yy,zz,4,2.2,(1,0,0)))
ref('HC_SR04_PCB',hcpcb,mass=8)
for yy in [-13,13]: ref('HC_capsula_'+str(yy),cyl(8,12,111.8,yy,hz,(1,0,0)))
ref('Ficha_HC_SR04',box(9,12,6,115.5,0,73))

# Bandejas de potencia, tres conversores distintos. PCB sobe 4 mm em espaçadores.
def universal(name,x,y,z,l,w,h,base='chassis',mass=20,lmargin=8):
    mountz=z
    z=z+4  # espaco real para porcas M2 e pontas dos M2x12 por baixo da bandeja
    tray=rounded(l+lmargin,w+16,3,x,y,z,3)
    pts=[(x+dx,y+dy) for dx in [-l/2+6,l/2-6] for dy in [-w/2-4,w/2+4]]
    for xx,yy in pts:
        tray=union(tray,cyl(3.5,4.1,xx,yy,mountz))
        tray=cut(tray,hole(xx,yy,mountz-1,9))
        (basebolt if base=='chassis' else deckbolt)(xx,yy,name)
    # Slots de interface M2. Parafusos / espacadores comerciais sao referencia BOM.
    for yy in [y-w/2+5,y+w/2-5]: tray=cut(tray,slotx(x,yy,z-1,l-6,2.4,5))
    part(name,tray,rot=(180,0,0),note='Superficie plana superior na mesa, pes para cima. Placa em 4 nylon M2 de 4 mm; porcas M2 no vao de 4 mm sob bandeja, montar antes de prender bandeja.')
    pcpts=[(x+dx,y+dy) for dx in [-l/2+5,l/2-5] for dy in [-w/2+5,w/2-5]]
    ref(name+'_PCB_REF',drilled_pcb(l,w,z+7,x,y,pcpts,2.4),mass=mass)
    ref(name+'_COMPONENTES_REF',box(l-8,w-8,h-1.6,x,y,z+8.6))
    # Fichas e curvatura: alimentacao sai longitudinalmente, cabos acima dos modulos.
    for sign in [-1,1]:
        ref(name+'_FICHA_'+str(sign),box(7,w-12,8,x+sign*(l/2-3.5),y,z+8.6))
    joint(name,[('01_Chassis' if base=='chassis' else '02_Deck_Servico'),name],[(xx,yy,mountz-4) for xx,yy in pts],hardware='4x M3x12 + anilhamento 1 mm + porca M3 cativa; 4x M2x12 + nylon 4 mm + porca M2 (PCB provisoria)')
    return tray
cv=P['conversores']
for name,x,y in [('11A_Bandeja_Buck_Motores',-52,-42),('11B_Bandeja_Buck_5V',-52,42),('11C_Bandeja_Boost_12V',24,-42)]:
    universal(name,x,y,TOP,cv['comprimento'],cv['largura'],cv['altura'])
    keep('Curva_cabos_'+name,box(50,18,8,x,y,TOP+cv['altura']+12),(), 'reserva superior para raios de curva aproximados; medir fichas reais')

# MDD3A em suporte de quatro bosses com o padrao dimensional do fabricante.
md=P['mdd3a']; dx=24; dy=42; l=md['comprimento']; w=md['largura']
driver=rounded(l+8,w+8,3,dx,dy,TOP,3)
dp=[(dx+xx,dy+yy) for xx in [-md['furos_x']/2,md['furos_x']/2] for yy in [-md['furos_y']/2,md['furos_y']/2]]
for xx,yy in dp:
    driver=union(driver,cyl(3.5,4,xx,yy,TOP+3))
    driver=cut(driver,hole(xx,yy,TOP-1,10),nut(xx,yy,TOP))
for xx in [dx-l/2+4,dx+l/2-4]:
    yy=dy+w/2+4.5
    driver=union(driver,box(10,10,3,xx,yy,TOP)); driver=cut(driver,hole(xx,yy,TOP-1,5)); basebolt(xx,yy,'12_Suporte_MDD3A')
part('12_Suporte_MDD3A',driver,note='Placa a 4 mm da base. Furos fabricante 43.18 x 36.58; confirmar variante/altura de soldas.')
ref('Cytron_MDD3A_PCB',drilled_pcb(l,w,TOP+7,dx,dy,dp),status='PLANTA_E_FUROS_DESENHO_FABRICANTE',mass=15)
ref('Cytron_MDD3A_componentes',box(l-8,w-8,md['altura']-1.6,dx,dy,TOP+8.6))
ref('MDD3A_bornes',box(12,w-9,10,dx+l/2-6,dy,TOP+8.6))
joint('MDD placa',['12_Suporte_MDD3A'],[(x,y,TOP-1) for x,y in dp],hardware='4x M3x12 + porca cativa; 2x M3x8 + anilhamento 1 mm + porca para bandeja')
universal('11D_Bandeja_MOSFET_Diodo',77,-36,TOP,26,26,12,mass=8)

# Painel lateral de potencia: encaixes da chave e porta-fusivel a confirmar.
panel=union(box(33,4,27,70.5,74,TOP),box(33,12,3,70.5,70,TOP))
panel=cut(panel,box(13,8,19,62,74,TOP+6),hole(79,70,TOP+16,10,12,(0,1,0)))
for xx in [58,84]: panel=cut(panel,hole(xx,68,TOP-1,5)); basebolt(xx,68,'17_Painel_Interruptor_Fusivel')
part('17_Painel_Interruptor_Fusivel',panel,rot=(90,0,0),note='Medir recorte real do interruptor e diametro do porta-fusivel; lado +Y acessivel.')
ref('Interruptor_principal',box(12,12,18,62,70,TOP+6),mass=4)
ref('Porta_fusivel',cyl(5.5,18,79,62,TOP+16,(0,1,0)),mass=5)
ref('Distribuicao_conectores',box(18,22,14,78,27,TOP+4),mass=5)
universal('11E_Bandeja_Distribuicao',78,27,TOP,18,22,14,mass=0)
# A referencia generica duplicada e removida; conserva apenas a PCB e componentes.
REFS.pop('Distribuicao_conectores')

# Deck e quatro espaçadores maciços com parafuso passante: 42 mm entre pisos.
deckz=P['deck']['z']; deckt=P['deck']['espessura']; logicz=deckz+deckt
columnpoints=[(x,y) for x in [-92,92] for y in [-68,68]]
for i,(x,y) in enumerate(columnpoints,1):
    col=cut(cyl(4.5,deckz-TOP,x,y,TOP),hole(x,y,TOP-1,deckz-TOP+2))
    name=f'16_Espacador_{i:02}'
    part(name,col,note=f'Altura {deckz-TOP:g} mm; M3x55 passante, anilhas e porca cativa no chassis.')
    basebolt(x,y,name); deckbolt(x,y,name)
    joint('Coluna '+str(i),['01_Chassis',name,'02_Deck_Servico'],[(x,y,Z-1)],hardware='1x M3x55 + porca + 2 anilhas')

# Shield especifico: furos editaveis, sem apresentar passo desconhecido como exacto.
sp=P['shield']; lx=-34; ly=0
shield=rounded(66,66,3,lx,ly,logicz,3)
gp=[(lx+x,y) for x in [-sp['furos_x']/2,sp['furos_x']/2] for y in [-sp['furos_y']/2,sp['furos_y']/2]]
for x,y in gp:
    shield=union(shield,cyl(3.5,4,x,y,logicz+3)); shield=cut(shield,hole(x,y,logicz-1,10,2.4),nut(x,y,logicz,1.8,4.4))
for x in [lx-28,lx+28]:
    for y in [-29,29]: shield=cut(shield,hole(x,y,logicz-1,5)); deckbolt(x,y,'10_Suporte_Pico_Shield')
part('10_Suporte_Pico_Shield',shield,note='Passo dos furos 49 x 49 PROVISORIO. 4x M2x10 + porcas M2; Pico sobre headers do shield.')
ref('Grove_Shield_PCB',drilled_pcb(56,56,logicz+7,lx,0,gp,2.4),status='56x56_NOMINAL; FUROS_PROVISORIOS',mass=15)
for y in [-22,22]: ref('Grove_fichas_'+str(y),box(48,10,10,lx,y,logicz+8.6))
for y in [-10,10]: ref('Header_Pico_'+str(y),box(48,3,11,lx,y,logicz+8.6))
ref('Pico_PCB',box(51,21,1,lx,0,logicz+19.6),status='51x21_FABRICANTE',mass=4)
ref('Pico_componentes',box(47,16,3,lx,0,logicz+20.6))
ref('Ficha_USB_ligada',box(25,12,8,lx-35,0,logicz+19.6))
keep('Acesso_USB_Pico',box(52,16,12,-86,0,logicz+18),('Ficha_USB_ligada',),'USB traseiro; ajustar orientacao exacta do shield')
keep('Acesso_BOOTSEL',box(12,12,25,lx-16,0,logicz+24),(),'pelo orificio no tecto')
adc=P['interface_adc']
universal('13_Bandeja_Interface_ADC',43,0,logicz,adc['comprimento'],adc['largura'],adc['altura'],'deck',12)
universal('18_Bandeja_Buzzer',-79,36,logicz,18,18,12,'deck',4,lmargin=6)
# VS1838B em suporte elevado, janela aberta na tampa.
ir=union(box(16,12,3,82,42,logicz),box(3,12,19,87,42,logicz))
ir=cut(ir,box(5,6,8,87,42,logicz+10),hole(79,42,logicz-1,5))
part('19_Suporte_VS1838B',ir,rot=(0,-90,0),note='Abertura 6 x 8 provisoria; retencao por pequena brida, pernas protegidas por tubo isolante.')
deckbolt(79,42,'19_Suporte_VS1838B')
ref('VS1838B',box(2,5.5,7,87,42,logicz+10.5),mass=1)

# Guia dupla aberta para potencia e sinais: fixacao M3, bridas separadas.
for idx,(x,y,z,stage) in enumerate([(0,0,TOP,'chassis'),(0,-47,logicz,'deck')],1):
    guide=box(22,13,3,x,y,z)
    guide=union(guide,box(22,2,7,x,y-5.5,z),box(22,2,7,x,y+5.5,z),box(22,2,7,x,y,z))
    guide=cut(guide,hole(x-8,y,z-1,9),hole(x+8,y,z-1,9))
    name=f'20_Passa_Cabos_Duplo_{idx}'
    part(name,guide,note='Canais separados; fixar chicotes com bridas, sem apertar isolamento.')
    for xx in [x-8,x+8]: (basebolt if stage=='chassis' else deckbolt)(xx,y,name)

# Chassis/Deck por ultimo: todos os furos de montagem correspondem ao mesmo registo.
ch=rounded(P['chassis']['comprimento'],P['chassis']['largura'],T,0,0,Z,P['chassis']['raio_canto'])
# Nervuras inferiores centrais e perimetrais; nao invadem os berços ou bateria.
ch=union(ch,box(162,3,3,0,-43,Z-3),box(162,3,3,0,43,Z-3))
for x,y,label in base_holes:
    ch=cut(ch,hole(x,y,Z-5,T+7))
    # Porca na base para suportes acima; abaixo os berços ja possuem porca.
    if label not in ['09_Bandeja_Bateria','15_Patim','07_Suporte_Eletroiman'] and not label.startswith(('03_','05_')):
        ch=cut(ch,nut(x,y,Z,2.6))
    else:
        ch=cut(ch,cq.Solid.makeCone(D/2,3.2,1.5,cq.Vector(x,y,TOP-1.5),cq.Vector(0,0,1)))
# Folga para a extremidade dos quatro M3 da placa MDD; porcas no suporte, nao no chassis.
for x,y in dp: ch=cut(ch,hole(x,y,Z-1,T+2,6.5))
# Passagens separadas; dimensoes nao invadem interfaces.
for x,y in [(64,0),(-82,0)]: ch=cut(ch,slotx(x,y,Z-5,16,9,T+7))
part('01_Chassis',ch,rot=(180,0,0),note='Face superior lisa na mesa, nervuras para cima. PETG 5 perimetros, 35% gyroid, 5 camadas topo/fundo.')
deck=rounded(P['deck']['comprimento'],P['deck']['largura'],deckt,0,0,deckz,6)
for x,y,label in deck_holes:
    deck=cut(deck,hole(x,y,deckz-1,deckt+2))
    if not label.startswith('16_'): deck=cut(deck,nut(x,y,deckz,2.6))
for x,y in [(-82,0),(0,-28),(0,28),(76,-35)]: deck=cut(deck,slotx(x,y,deckz-1,16,9,deckt+2))
for x,y in gp: deck=cut(deck,hole(x,y,deckz-1,6,5))

# Carcaca removivel: aberturas para USB, BOOTSEL, VS1838B e ventilacao.
coverpts=[(x,y) for x in [-81,81] for y in [-61,61]]
coverh=P['tampa']['altura']
cover=rounded(188,138,coverh,0,0,logicz,5)
cover=cut(cover,rounded(183.2,133.2,coverh-1.4,0,0,logicz-1,3))
for x,y in coverpts:
    cover=union(cover,cyl(4.5,8,x,y,logicz))
    # bosses ligam as paredes, mas nao preenchem todo o interior
    cover=union(cover,box(8,8,8,x,y+(3 if y>0 else -3),logicz))
    cover=cut(cover,hole(x,y,logicz-1,10),hole(x,y,logicz+8,coverh,7))
    deck=cut(deck,hole(x,y,deckz-1,6),nut(x,y,deckz,2.6))
cover=cut(cover,box(12,28,22,-93,0,logicz+12),box(20,20,8,-50,0,logicz+coverh-6),box(12,20,19,93,42,logicz+6))
for x,y in columnpoints: cover=cut(cover,hole(x,y,logicz-1,7,8))
# Aberturas de manutencao do seletor/ligacoes laterais, e grelhas.
for syy in [-1,1]:
    cover=cut(cover,box(60,10,18,-28,syy*69,logicz+8))
    for xx in [20,32,44,56]: cover=cut(cover,box(5,10,18,xx,syy*69,logicz+7))
for xx in [8,20,32,44,56]: cover=cut(cover,rounded(5,34,8,xx,0,logicz+coverh-5,2))
part('02_Deck_Servico',deck,note='Face superior na mesa, porcas cativas para cima; colocar porcas antes de instalar o deck.')
part('21_Carcaca_Tampa',cover,rot=(180,0,0),note='Tecto na mesa, interior aberto para cima. Suporte nos bosses inferiores; remover pelos grandes acessos. 4x M3x16 pelo topo dos bosses, ferramenta pelos poços de 7 mm.')
joint('Tampa',['02_Deck_Servico','21_Carcaca_Tampa'],[(x,y,deckz-1) for x,y in coverpts],hardware='4x M3x16 + porca cativa no deck; ferramenta Ø5 pelos poços Ø7')
keep('Extracao_vertical_tampa',box(188,138,45,0,0,logicz+coverh+.1),(),'subir tampa 45 mm depois de retirar 4 parafusos')

# Rodas independentes, cubo DD com aperto tangencial M3, sem parafuso a furar eixo.
r=P['rodas']; rad=r['diametro_impresso']/2; rim_start=r['cubo_altura']-r['largura']
assert rim_start>=9, 'Cubo curto: porca M3 precisa de espaco livre antes do aro.'
def wheel(clearance):
    wh=union(cyl(rad,r['largura'],0,0,rim_start),cyl(10,rim_start+1),box(10,16,rim_start,9,0,0))
    for zz in [rim_start+2,rim_start+8]:
        groove=cut(cyl(rad+1,4.2,0,0,zz),cyl(rad-2,4.4,0,0,zz-.1))
        wh=cut(wh,groove)
    for i in range(8):
        a=2*math.pi*i/8; wh=cut(wh,cyl(7.5,r['largura']+2,21*math.cos(a),21*math.sin(a),rim_start-1))
    dd=cyl((m['eixo_diametro']+clearance)/2,r['encaixe_profundidade']+1,0,0,-1)
    dd=dd.intersect(box(12,m['eixo_entre_planos']+clearance,r['encaixe_profundidade']+2,0,0,-1))
    wh=cut(wh,dd,box(16,.8,rim_start+.1,7,0,-.1),hole(10,-10,rim_start/2,20,D,(0,1,0)),nut(10,5.4,rim_start/2,2.6,5.7,'y'))
    return wh
wh=wheel(r['folga_diametral'])
for side,sgn in [('Esquerda',1),('Direita',-1)]:
    ws=trans(wh,-90*sgn,(axle_x,sgn*r['y_interior'],axle_z),(1,0,0))
    part('22_Roda_'+side,ws,'IMPRIMIR_RODAS',rot=(90*sgn+180,0,0),note='Face exterior plana na mesa, cubo para cima. Cubo DD provisório; primeiro teste de cubo. 1x M3x20 + porca M3. 2 aneis borracha Ø4 secção por roda, diametro instalado 72.')
    # Pneu simplificado como anel cilindrico no envelope maximo; nao imprimivel.
    for zi in [rim_start+4,rim_start+10]:
        rubber=cut(cyl(r['diametro_com_borracha']/2,4,0,0,zi-2),cyl(rad-2,4.2,0,0,zi-2.1))
        ref('Borracha_'+side+'_'+str(zi),trans(rubber,-90*sgn,(axle_x,sgn*r['y_interior'],axle_z),(1,0,0)),mass=3)

# Testes de encaixe separados do kit: tres cubos para folgas diferentes.
TESTS={}
for c in [.15,.25,.35]:
    hub=union(cyl(10,12),box(10,16,10,9,0,0))
    dd=cyl((m['eixo_diametro']+c)/2,14,0,0,-1).intersect(box(12,m['eixo_entre_planos']+c,14,0,0,-1))
    hub=cut(hub,dd,box(16,.8,10.1,7,0,-.1),hole(10,-10,5,20,D,(0,1,0)),nut(10,5.4,5,2.6,5.7,'y'))
    TESTS['Teste_Cubo_DD_folga_'+str(c).replace('.','p')]=hub
coupon=rounded(54,22,5,0,0,0,2)
for x,d in [(-18,3.2),(-6,3.4),(6,3.6),(18,2.4)]: coupon=cut(coupon,hole(x,0,-1,7,d))
for x,af in [(-12,5.5),(0,5.7),(12,5.9)]: coupon=cut(coupon,nut(x,7,2.4,3,af))
TESTS['Teste_Furos_e_Porcas_M3']=coupon

# Exportacao de uma whitelist explicita. Nao existe funcao 'exportar toda a cena'.
ALLOWLIST=sorted(PARTS)
assert all(not k.startswith(('REF','Motor_TT','Pico','Tracker','Bateria_2S')) for k in ALLOWLIST)
assembly=cq.Assembly(name='RobotFactory_Pico_V2_ESTRUTURA_APENAS')
manifest={'revisao':P['revisao'],'unidade_STL':'mm numericos','whitelist_imprimivel':ALLOWLIST,'parts':[],'references':[],'joints':JOINTS,'keepouts':[]}
for name in ALLOWLIST:
    item=PARTS[name]; shape=item['shape']; printing=shape
    for a,axis in zip(item['rotation'],[(1,0,0),(0,1,0),(0,0,1)]):
        if a: printing=printing.rotate((0,0,0),axis,a)
    bounds=bb(printing); printing=printing.translate((-bounds[0],-bounds[1],-bounds[2]))
    cq.exporters.export(printing,str(OUT/(name+'.stl')),tolerance=.045,angularTolerance=.12)
    cq.exporters.export(shape,str(MESH/(name+'.stl')),tolerance=.08,angularTolerance=.15)
    cq.exporters.export(shape,str(CAD/(name+'.step')))
    assembly.add(shape,name=name,color=cq.Color(.08,.38,.43) if item['category']=='IMPRIMIR_ESTRUTURA' else cq.Color(.16,.18,.22))
    manifest['parts'].append({'name':name,'category':item['category'],'stl':str((OUT/(name+'.stl')).relative_to(ROOT)).replace('\\','/'),'visual_mesh':str((MESH/(name+'.stl')).relative_to(ROOT)).replace('\\','/'),'step':str((CAD/(name+'.step')).relative_to(ROOT)).replace('\\','/'),'bounds_assembly':bb(shape),'bounds_print':bb(printing),'volume_mm3':shape.Volume(),'mass_g':item['mass_g'],'note':item['note'],'print_rotation_deg':item['rotation']})
    print('EXPORT '+name,flush=True)
assembly.export(str(CAD/'RobotFactory_Pico_V2_Estrutura.step'))
for name,item in REFS.items():
    cq.exporters.export(item['shape'],str(MESH/('REF_'+name+'.stl')),tolerance=.1,angularTolerance=.2)
    manifest['references'].append({'name':name,'category':'REFERENCIAS_NAO_IMPRIMIR','visual_mesh':str((MESH/('REF_'+name+'.stl')).relative_to(ROOT)).replace('\\','/'),'bounds':bb(item['shape']),'status':item['status'],'mass_g':item['mass_g']})
for name,shape in TESTS.items():
    assert shape.isValid() and len(shape.Solids())==1
    cq.exporters.export(shape,str(ROOT/'06_Testes_de_Encaixe'/(name+'.stl')),tolerance=.04,angularTolerance=.12)
for item in KEEPOUTS:
    name=item['nome']; path=MESH/('TOOL_'+name+'.stl')
    cq.exporters.export(item['shape'],str(path),tolerance=.1)
    manifest['keepouts'].append({k:v for k,v in item.items() if k!='shape'}|{'visual_mesh':str(path.relative_to(ROOT)).replace('\\','/')})
(CAD/'manifest_v2.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'CONCLUIDO: {len(PARTS)} pecas, {len(REFS)} referencias EXCLUIDAS da impressao.',flush=True)
