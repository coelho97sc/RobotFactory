"""Blender headless: cena editavel e vistas tecnicas. Nao exporta STL."""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
M=json.loads((ROOT/'02_Projeto_Editavel'/'manifest_v2.json').read_text(encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=.001; scene.unit_settings.length_unit='MILLIMETERS'
collections={}
for name in ['IMPRIMIR_ESTRUTURA','IMPRIMIR_RODAS','REFERENCIAS_NAO_IMPRIMIR','FERRAMENTAS_DE_MODELACAO_NAO_EXPORTAR']:
    col=bpy.data.collections.new(name); scene.collection.children.link(col); collections[name]=col
def material(name,color,metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bsdf=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value=(*color,1); bsdf.inputs['Metallic'].default_value=metal; bsdf.inputs['Roughness'].default_value=.45
    return m
mats={'teal':material('PETG estrutura azul petroleo',(.04,.32,.36)), 'orange':material('PETG suportes laranja',(.9,.32,.075)), 'dark':material('PETG rodas grafite',(.065,.078,.09)), 'pcb':material('REF placa - NAO IMPRIMIR',(.08,.29,.12)), 'yellow':material('REF motor - NAO IMPRIMIR',(.9,.62,.06)), 'ref':material('REF envelope provisório - NAO IMPRIMIR',(.43,.48,.53)), 'battery':material('REF bateria - NAO IMPRIMIR',(.14,.15,.18)), 'metal':material('REF metal - NAO IMPRIMIR',(.5,.52,.56),.5), 'white':material('Fundo',(.86,.89,.9)), 'text':material('Texto',(.025,.07,.1)), 'red':material('Aviso',(.7,.08,.035))}
objs={}; originals={}
def importmesh(name,path,category,mat):
    bpy.ops.wm.stl_import(filepath=path)
    o=bpy.context.object; o.name=name
    for c in list(o.users_collection): c.objects.unlink(o)
    collections[category].objects.link(o); o.data.materials.clear(); o.data.materials.append(mat)
    o['EXPORTAVEL_PARA_IMPRESSAO']=category in ['IMPRIMIR_ESTRUTURA','IMPRIMIR_RODAS']
    o['UNIDADES']='coordenadas em mm; cena scale_length=0.001'
    return o
for p in M['parts']:
    key='dark' if p['category']=='IMPRIMIR_RODAS' else ('orange' if p['name'].startswith(('05_','06_','07_','08_','14_')) else 'teal')
    o=importmesh(p['name'],str(ROOT/p['visual_mesh']),p['category'],mats[key]); objs[p['name']]=o
    o['NOTA_IMPRESSAO']=p['note']; o['STL_INDIVIDUAL']=p['stl']; originals[o.name]=o.location.copy()
for p in M['references']:
    n=p['name']; key='pcb' if ('PCB' in n or 'Pico' in n) else ('yellow' if 'Motor_TT' in n else ('battery' if 'Bateria' in n or 'Borracha' in n else ('metal' if 'Eletro' in n or 'HC_capsula' in n or 'Eixo' in n else 'ref')))
    o=importmesh('REF_'+n,str(ROOT/p['visual_mesh']),'REFERENCIAS_NAO_IMPRIMIR',mats[key]); o['ESTADO_MEDIDAS']=p['status']; objs[o.name]=o
for p in M['keepouts']:
    o=importmesh('TOOL_'+p['nome'],str(ROOT/p['visual_mesh']),'FERRAMENTAS_DE_MODELACAO_NAO_EXPORTAR',mats['red']); o.hide_render=True; o.hide_set(True); o.display_type='WIRE'
    o['CONDICAO']=p['condicao']
for path in ['parametros_v2.json','gerar_robotfactory_v2.py','verificar_v2.py']:
    bpy.data.texts.load(str(ROOT/'02_Projeto_Editavel'/path))
bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,0)); floor=bpy.context.object; floor.name='FERRAMENTA_Fundo'; floor.data.materials.append(mats['white'])
for c in list(floor.users_collection): c.objects.unlink(floor)
collections['FERRAMENTAS_DE_MODELACAO_NAO_EXPORTAR'].objects.link(floor)
world=bpy.data.worlds.new('Estudio'); world.use_nodes=True; scene.world=world
bg=next(n for n in world.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.75,.8,.85,1); bg.inputs[1].default_value=.65
for i,(rot,energy) in enumerate([((25,-35,-30),2.4),((65,25,125),1.4),((15,45,40),1)]):
    d=bpy.data.lights.new('Luz_'+str(i),'SUN'); d.energy=energy; d.angle=.12
    o=bpy.data.objects.new('Luz_'+str(i),d); scene.collection.objects.link(o); o.rotation_euler=[math.radians(a) for a in rot]
camd=bpy.data.cameras.new('Camera'); cam=bpy.data.objects.new('Camera',camd); scene.collection.objects.link(cam); scene.camera=cam; camd.type='ORTHO'; camd.clip_start=.1; camd.clip_end=5000
scene.render.engine='CYCLES'; scene.cycles.samples=24; scene.cycles.use_denoising=True
scene.render.resolution_x=1600; scene.render.resolution_y=1150; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
labels=[]
def camera(pos,target,scale):
    cam.location=pos; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); camd.ortho_scale=scale
def label(body,x,y,size,color):
    data=bpy.data.curves.new('Legenda','FONT'); data.body=body; data.size=size; data.extrude=0
    o=bpy.data.objects.new('Legenda',data); scene.collection.objects.link(o); o.parent=cam; o.location=(x,y,-420); o.data.materials.append(mats[color]); labels.append(o)
def render(file,title,subtitle,scale):
    for o in labels: bpy.data.objects.remove(o,do_unlink=True)
    labels.clear(); hh=scale*1150/1600
    label(title,-scale/2+14,hh/2-24,9,'text'); label(subtitle,-scale/2+14,hh/2-38,4.8,'red')
    label('ROBOTFACTORY PICO  /  V2 PARAMETRICA PROVISORIA',-scale/2+14,-hh/2+12,4.2,'text')
    scene.render.filepath=str(ROOT/'04_Visualizacao'/file); bpy.ops.render.render(write_still=True)
def refs_visible(value):
    for o in collections['REFERENCIAS_NAO_IMPRIMIR'].objects: o.hide_render=not value; o.hide_set(not value)
def reset():
    for n,p in originals.items(): objs[n].location=p; objs[n].hide_render=False; objs[n].hide_set(False)
reset(); refs_visible(False)
objs['21_Carcaca_Tampa'].hide_render=True
camera((390,-460,310),(6,0,67),395)
render('02_Estrutura_Vazia.png','ESTRUTURA VAZIA / PECAS MECANICAS','Sem motores, placas, sensores, bateria ou iman. Tampa ocultada para mostrar o interior.',395)
reset(); refs_visible(False)
for n,o in objs.items():
    if n not in originals: continue
    if n=='21_Carcaca_Tampa': o.location.z+=130
    elif n=='02_Deck_Servico' or n.startswith(('10_','13_','18_','19_')) or n=='20_Passa_Cabos_Duplo_2': o.location.z+=78
    elif n.startswith(('11','12_')): o.location.z+=30
    elif n.startswith('22_'): o.location.y+=55 if 'Esquerda' in n else -55
    elif n.startswith(('05_','06_')): o.location.x+=32 if 'Frente' in n else -32
    elif n.startswith(('07_','14_')): o.location.x+=44
camera((450,-620,380),(10,0,143),600)
render('03_Explodida_Kit_Imprimivel.png','KIT IMPRIMIVEL / VISTA EXPLODIDA','34 pecas independentes. Referencias comerciais excluidas. Sem escala para montagem.',600)
reset(); refs_visible(True); objs['21_Carcaca_Tampa'].hide_render=True
camera((440,-550,310),(10,0,68),405)
render('04_Montagem_Referencias_NAO_IMPRIMIR.png','MONTAGEM DE ESTUDO / NAO IMPRIMIR','Blocos cinzentos/verdes/amarelos sao componentes comerciais e envelopes provisórios.',405)
reset(); refs_visible(True); objs['21_Carcaca_Tampa'].hide_render=True
camera((0,-700,65),(6,0,54),370)
render('05_Lateral_Sensores_Frente_Tras.png','FRENTE +X A DIREITA / TRASEIRA A ESQUERDA','Dois sensores inclinados longitudinalmente a 45 graus; altura ativa nominal 17 mm.',370)
# Guardar cena em montagem nominal vazia; referencias presentes mas ocultas por defeito.
reset(); refs_visible(False); camera((390,-460,310),(6,0,67),395)
for o in labels: bpy.data.objects.remove(o,do_unlink=True)
labels.clear()
objs['21_Carcaca_Tampa'].hide_render=True; objs['21_Carcaca_Tampa'].hide_set(True)
scene['AVISO']='PROVISORIO: verificar medidas reais antes de imprimir. Somente lista manifest_v2 whitelist permite STL.'
scene['FRENTE']='X positivo'; scene['EXPORTACAO']='STL gerados exclusivamente pelo script CadQuery, nao pela cena Blender.'
for o in bpy.context.selected_objects: o.select_set(False)
objs['01_Chassis'].select_set(True); bpy.context.view_layer.objects.active=objs['01_Chassis']
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_distance=410
            area.spaces.active.region_3d.view_location=(0,0,65)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'02_Projeto_Editavel'/'RobotFactory_Pico_V2.blend'))
print('BLENDER_CONCLUIDO')
