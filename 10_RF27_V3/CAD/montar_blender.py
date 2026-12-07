"""Cria RF27_V3.blend a partir dos STL e faz os renders.

Corre com o módulo bpy (pip install bpy) ou dentro do Blender:
    python montar_blender.py            (módulo bpy)
    blender -b -P montar_blender.py     (Blender instalado)
Coleções: IMPRIMIR_ESTRUTURA, IMPRIMIR_RODAS, REFERENCIAS_NAO_IMPRIMIR, PISTA_CONTEXTO.
O Blender serve para ver e apresentar. As medidas mudam-se em parametros_rf27.json.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
MAN = json.loads((RAIZ / "Exportacoes" / "manifest.json").read_text(encoding="utf-8"))
RENDER = "--sem-render" not in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
cena.unit_settings.system = "METRIC"
cena.unit_settings.scale_length = 0.001
cena.unit_settings.length_unit = "MILLIMETERS"

colecoes = {}
for nome in ("IMPRIMIR_ESTRUTURA", "IMPRIMIR_RODAS", "REFERENCIAS_NAO_IMPRIMIR", "PISTA_CONTEXTO"):
    c = bpy.data.collections.new(nome)
    cena.collection.children.link(c)
    colecoes[nome] = c


def material(nome, rgb, rough=0.5, metal=0.0):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1)
    return m


for p in MAN:
    grupo = p["grupo"]
    nome = p["nome"]
    f = RAIZ / grupo / (nome + ".stl")
    bpy.ops.wm.stl_import(filepath=str(f))
    ob = bpy.context.selected_objects[0]
    ob.name = nome
    for c in ob.users_collection:
        c.objects.unlink(ob)
    destino = "PISTA_CONTEXTO" if nome.startswith("PISTA") else grupo
    colecoes[destino].objects.link(ob)
    metal = 0.8 if nome.startswith(("Eletroiman", "Esfera", "PISTA_Chapa")) else 0.0
    ob.data.materials.append(material("mat_" + nome, tuple(p["cor"]), 0.45, metal))
    if grupo == "IMPRIMIR_RODAS":
        ob.hide_render = True        # por omissão mostra as rodas amarelas
        ob.hide_set(True)

# luz e mundo
mundo = bpy.data.worlds.new("Mundo")
cena.world = mundo
mundo.use_nodes = True
mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (0.92, 0.94, 0.97, 1)
mundo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
sol = bpy.data.objects.new("Sol", bpy.data.lights.new("Sol", "SUN"))
sol.data.energy = 3.0
sol.rotation_euler = (math.radians(40), math.radians(15), math.radians(-30))
cena.collection.objects.link(sol)

cam = bpy.data.objects.new("Camara", bpy.data.cameras.new("Camara"))
cam.data.lens = 60
cam.data.clip_start = 1
cam.data.clip_end = 20000
cena.collection.objects.link(cam)
cena.camera = cam


def apontar(origem, alvo):
    cam.location = Vector(origem)
    d = Vector(alvo) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "Exportacoes" / "RF27_V3.blend"))

if RENDER:
    cena.render.engine = "CYCLES"
    cena.cycles.device = "CPU"
    cena.cycles.samples = 48
    cena.cycles.use_denoising = True
    cena.render.resolution_x = 1600
    cena.render.resolution_y = 1000
    cena.render.film_transparent = False
    pasta = RAIZ / "Renders"
    pasta.mkdir(exist_ok=True)

    def mostrar(pista=True, refs=True):
        for ob in colecoes["PISTA_CONTEXTO"].objects:
            ob.hide_render = not pista
        for ob in colecoes["REFERENCIAS_NAO_IMPRIMIR"].objects:
            ob.hide_render = not refs

    vistas = [
        ("01_Perspetiva_na_Pista", (-480, 330, 380), (30, 0, 30), True, True, 40),
        ("02_Perspetiva_Robo", (330, 280, 220), (10, 0, 50), False, True, 55),
        ("03_De_Lado", (0, 520, 60), (5, 0, 55), False, True, 60),
        ("04_De_Cima", (5, 0, 700), (5, 0, 0), False, True, 60),
        ("05_So_Pecas_a_Imprimir", (330, 280, 220), (10, 0, 50), False, False, 55),
        ("06_Por_Baixo", (-260, 200, -220), (5, 0, 20), False, True, 55),
        ("07_Entrada_na_Ranhura", (-120, -340, 170), (95, 0, 30), True, True, 45),
    ]
    for nome, origem, alvo, pista, refs, lente in vistas:
        mostrar(pista, refs)
        cam.data.lens = lente
        apontar(origem, alvo)
        if nome == "04_De_Cima":
            cam.rotation_euler = (0, 0, math.radians(-90))
        cena.render.filepath = str(pasta / (nome + ".png"))
        bpy.ops.render.render(write_still=True)
        print("render", nome)
    mostrar(True, True)
    bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "Exportacoes" / "RF27_V3.blend"))
