"""blender -b blender/modelos.blend --python blender/render.py -- sheet saida.png colunas nome...
   blender -b blender/modelos.blend --python blender/render.py -- icons pasta nome[:giro[:zoom]]..."""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
mode, out = a[0], os.path.abspath(a[1])
sc = bpy.context.scene
sc.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} or True)
try: sc.eevee.taa_render_samples = 24
except Exception: pass
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.62, .72, .85, 1); bg.inputs[1].default_value = .75
def sun(rot, e, col):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = .05
    o = bpy.data.objects.new('s', l); o.rotation_euler = [math.radians(r) for r in rot]; sc.collection.objects.link(o)
sun((48, 0, 38), 3.6, (1, .93, .82)); sun((60, 0, -140), 1.1, (.7, .82, 1))
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.clip_end = 2000
def kids(n): return list(bpy.data.objects[n].children)
def bounds(obs):
    P = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
def look(ctr, yaw, pitch, d=300):
    y, p = math.radians(yaw), math.radians(pitch)
    v = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    cam.location = Vector(ctr) + v * d; cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
roots = [o for o in bpy.data.objects if o.type == 'EMPTY']
for r in roots:
    for k in r.children: k.hide_render = True
    r.location = (0, 0, 0)
if mode == 'sheet':
    cols, names = int(a[2]), a[3:]
    rows = math.ceil(len(names) / cols)
    for i, n in enumerate(names):
        n, _, yaw = n.partition(':')
        r = bpy.data.objects[n]; bpy.context.view_layer.update()
        lo, hi = bounds(kids(n)); s = 1.0 / max(max(hi[i] - lo[i] for i in range(3)), .01) * 1.5
        ry = math.radians(float(yaw or 0))
        r.rotation_euler = (0, 0, ry); r.scale = (s, s, s); bpy.context.view_layer.update()
        lo, hi = bounds(kids(n)); c = [(lo[i] + hi[i]) / 2 for i in range(3)]
        # grade no plano da câmera
        X, Y = (i % cols) * 1.75, -(i // cols) * 1.5
        yw, pt = math.radians(35), math.radians(28)
        rt = Vector((math.cos(yw), math.sin(yw), 0)); up = Vector((-math.sin(yw) * math.sin(pt), math.cos(yw) * math.sin(pt), math.cos(pt)))
        r.location = rt * X + up * Y - Vector(c)
        for k in kids(n): k.hide_render = False
    ctr = rt * ((cols - 1) * 1.75 / 2) + up * (-(rows - 1) * 1.5 / 2)
    look(ctr, 35, 28); sc.render.resolution_x = cols * 420; sc.render.resolution_y = rows * 360; cd.ortho_scale = cols * 1.75
    sc.render.film_transparent = False; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
else:
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.quality = 88
    for spec in a[2:]:
        n, yaw, zoom, name = (spec.split(':') + ['', '', ''])[:4]
        for k in kids(n): k.hide_render = False
        bpy.context.view_layer.update()
        lo, hi = bounds(kids(n)); c = [(lo[i] + hi[i]) / 2 for i in range(3)]; d = (Vector(hi) - Vector(lo)).length
        look(c, float(yaw or 35), 22); cd.ortho_scale = d * .86 / float(zoom or 1)
        sc.render.filepath = os.path.join(out, (name or n) + '.webp'); bpy.ops.render.render(write_still=True)
        for k in kids(n): k.hide_render = True
