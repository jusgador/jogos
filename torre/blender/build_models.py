"""blender --background --factory-startup --python blender/build_models.py -- [nomes] [--no-icons]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import infantry, vehicles, structures

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(ROOT, 'src', 'assets')
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
make_material()
random.seed(1)
models = infantry.all_infantry() + vehicles.all_vehicles() + structures.all_structures()
roots, stats = {}, {}
sc = bpy.context.scene
for m in models:
    c = bpy.data.collections.new(m.name)
    sc.collection.children.link(c)
    roots[m.name] = build(m, c)
    stats[m.name] = sum(sum(len(f) - 2 for f in p.f) for p in m.parts)
print('MODELOS', len(models), 'TRIS', sum(stats.values()), stats, round(time.time() - t0, 1), 's')

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'models.glb'), export_format='GLB', use_selection=True,
                          export_yup=True, export_apply=False, export_animations=False, export_texcoords=False,
                          export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_skins=False, export_morph=False)
print('GLB', os.path.getsize(os.path.join(OUT, 'models.glb')))

# espaça os modelos lado a lado no .blend, para quem quiser abrir e editar
x = 0
for i, m in enumerate(models):
    roots[m.name].location = ((i % 8) * 24, (i // 8) * 40, 0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blender', 'modelos.blend'), compress=True)
