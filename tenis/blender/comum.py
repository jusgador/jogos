"""Base dos modelos do Campos Tennis: escultura por campos de distância (SDF), sombra gravada
nos vértices e exportação em GLB. Todas as medidas usam os eixos do jogo: x para o lado,
y para cima e z para a frente; a troca para os eixos do Blender acontece só ao criar a malha."""
import bpy, bmesh, json, math, os, struct, sys
import numpy as np
import openvdb
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SAIDA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'modelos'))
rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)   # começa de uma cena vazia


def cor(h):
    """0xrrggbb (sRGB) -> RGB linear, como o THREE.Color faz."""
    c = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def mistura(a, b, t):
    t = np.clip(np.asarray(t, float), 0, 1)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def suave(x, a=0.0, b=1.0):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- campos de distância ----------
def capsula(x, y, z, a, b, ra, rb=None):
    """Cápsula de a até b com raio variando de ra a rb."""
    rb = ra if rb is None else rb
    ab = [b[i] - a[i] for i in range(3)]
    L = sum(c * c for c in ab) or 1e-9
    t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / L, 0, 1)
    return np.sqrt((x - a[0] - t * ab[0]) ** 2 + (y - a[1] - t * ab[1]) ** 2 + (z - a[2] - t * ab[2]) ** 2) - (ra + (rb - ra) * t)


def elipsoide(x, y, z, c, r):
    px, py, pz = (x - c[0]), (y - c[1]), (z - c[2])
    k0 = np.sqrt((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2)
    k1 = np.sqrt((px / r[0] ** 2) ** 2 + (py / r[1] ** 2) ** 2 + (pz / r[2] ** 2) ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def uniao(a, b, k=0.0):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def corte(a, b, k=0.0):
    """Interseção (suave) de dois volumes."""
    return -uniao(-a, -b, k)


def curva(pts, n=14):
    """Catmull-Rom pelos pontos dados."""
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    m = len(P) - 3
    for u in np.linspace(0, m - 1e-6, n):
        i = int(u); t = u - i
        a, b, c, d = P[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def perto(x, y, z, mn, mx, f, margem=.036):
    """Avalia f só nos pontos perto da caixa mn-mx; longe dela devolve uma distância grande (as uniões não mudam)."""
    x, y, z = np.broadcast_arrays(x, y, z)
    m = (x > mn[0] - margem) & (x < mx[0] + margem) & (y > mn[1] - margem) & (y < mx[1] + margem) & (z > mn[2] - margem) & (z < mx[2] + margem)
    d = np.full(x.shape, 1.0); d[m] = f(x[m], y[m], z[m])
    return d


def mecha(x, y, z, pts, raio, n=9):
    """Tubo de raio variável ao longo de uma curva."""
    c = curva(pts, n); r = [raio(i / (n - 1)) for i in range(n)]; R = max(r)

    def f(x, y, z):
        d = capsula(x, y, z, c[0], c[1], r[0], r[1])
        for i in range(1, n - 1):
            d = np.minimum(d, capsula(x, y, z, c[i], c[i + 1], r[i], r[i + 1]))
        return d
    return perto(x, y, z, c.min(0) - R, c.max(0) + R, f)


# ---------- malhas ----------
class Peca:
    """Malha com posição, normal e cor por vértice, nos eixos do jogo."""
    def __init__(s, v, f, n, c, mat='tecido', grupo='', peso=None):
        s.v, s.f, s.n, s.mat, s.grupo, s.peso = np.asarray(v, float), [tuple(q) for q in f], np.asarray(n, float), mat, grupo, peso
        s.c = np.broadcast_to(np.asarray(c, float), (len(s.v), 3)).copy()

    @property
    def tris(s):
        return sum(len(q) - 2 for q in s.f)

    def espelho(s, grupo=None, peso=None):
        v = s.v * [-1, 1, 1]; n = s.n * [-1, 1, 1]
        return Peca(v, [q[::-1] for q in s.f], n, s.c, s.mat, grupo or s.grupo, peso or s.peso)


def paraBlender(v):
    v = np.asarray(v)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def doBlender(v):
    v = np.asarray(v)
    return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def reduzir(v, f, alvo):
    """Reduz a malha até perto de `alvo` triângulos."""
    me = bpy.data.meshes.new('t'); me.from_pydata(v.tolist(), [], [list(q) for q in f]); me.update()
    ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    t = ob.modifiers.new('t', 'TRIANGULATE')
    total = sum(len(q) - 2 for q in f)
    if alvo and total > alvo:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = alvo / total
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    vv = np.empty(len(ev.vertices) * 3); ev.vertices.foreach_get('co', vv)
    ff = [tuple(p.vertices) for p in ev.polygons]
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return vv.reshape(-1, 3), ff


def soltas(v, f):
    """Descarta os vértices sem face."""
    usados = np.unique(np.concatenate([np.array(q) for q in f])) if f else np.array([], int)
    novo = -np.ones(len(v), int); novo[usados] = np.arange(len(usados))
    return v[usados], [tuple(int(novo[i]) for i in q) for q in f]


def esculpir(campo, minimo, maximo, voxel, tris, c, mat='tecido', grupo='', peso=None, manter=None):
    """Transforma um campo de distância em malha leve, com as normais tiradas do próprio campo.
    `manter(v)` diz quais vértices interessam: faces só com vértices dispensados saem."""
    mn, mx = np.array(minimo, float), np.array(maximo, float)
    eixos = [np.arange(mn[i], mx[i] + voxel, voxel) for i in range(3)]
    X, Y, Z = np.meshgrid(*eixos, indexing='ij')
    d = campo(X, Y, Z).astype('f4')
    g = openvdb.FloatGrid(float(voxel * 4)); g.copyFromArray(np.clip(d, -voxel * 4, voxel * 4))
    pts, tri, quad = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    v = pts * voxel + mn
    f = [tuple(int(i) for i in q) for q in quad] + [tuple(int(i) for i in q) for q in tri]

    def grad(p):
        e = voxel * 0.6; o = []
        for i in range(3):
            q = p.copy(); q[:, i] += e; r = p.copy(); r[:, i] -= e
            o.append(campo(*q.T) - campo(*r.T))
        n = np.stack(o, 1)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    if manter is not None:
        ok = manter(v); f = [q for q in f if any(ok[i] for i in q)]
    # sentido das faces: para fora
    n = grad(v); q = np.array([t[:3] for t in f])
    fn = np.cross(v[q[:, 1]] - v[q[:, 0]], v[q[:, 2]] - v[q[:, 0]])
    if np.sum(fn * n[q[:, 0]]) < 0:
        f = [t[::-1] for t in f]
    v, f = soltas(v, f)
    v, f = reduzir(v, f, tris)
    cc = c(*v.T) if callable(c) else c
    return Peca(v, f, grad(v), cc, mat, grupo, peso)


def lisa(v, f):
    """Normais suaves pela média das faces."""
    n = np.zeros_like(v)
    for q in f:
        k = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
        for i in q:
            n[i] += k
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def hemisferio(n):
    """Direções com distribuição de cosseno em torno de +z."""
    i = np.arange(n) + 0.5
    r = np.sqrt(i / n); a = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], 1)


def arvore(pecas):
    v, f, k = [], [], 0
    for p in pecas:
        v += p.v.tolist(); f += [[i + k for i in q] for q in p.f]; k += len(p.v)
    return BVHTree.FromPolygons(v, f)


def oclusao(v, n, bvh, alcance, raios=40, folga=0.004):
    """Fração do céu livre em cada ponto (1 = aberto)."""
    H = hemisferio(raios); out = np.empty(len(v))
    t = np.cross(n, np.where(np.abs(n[:, 1:2]) < .9, [[0.0, 1.0, 0.0]], [[1.0, 0.0, 0.0]])); t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(n, t)
    D = (t[:, None] * H[None, :, :1] + b[:, None] * H[None, :, 1:2] + n[:, None] * H[None, :, 2:]).tolist(); O = (v + n * folga).tolist()
    for i in range(len(v)):
        s = 0.0
        for d in D[i]:
            r = bvh.ray_cast(O[i], d, alcance)[3]
            if r is not None:
                s += 1 - r / alcance
        out[i] = 1 - s / raios
    return out


# ---------- objetos do Blender e exportação ----------
_mats = {}


def material(nome):
    if nome not in _mats:
        m = bpy.data.materials.new(nome); _mats[nome] = m
        m.use_nodes = True
        nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
        a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Cor'
        nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = {'pele': .7, 'cabelo': .5, 'brilho': .2}.get(nome, .85)
    return _mats[nome]


def objeto(nome, pecas, esqueleto=None, plano=False):
    """Junta as peças num objeto; um material por nome usado."""
    v, f, n, c, mi, k = [], [], [], [], [], 0
    mats = sorted({p.mat for p in pecas})
    for p in pecas:
        v.append(p.v); n.append(p.n); c.append(p.c)
        f += [[i + k for i in q] for q in p.f]; mi += [mats.index(p.mat)] * len(p.f); k += len(p.v)
    v, n, c = np.vstack(v), np.vstack(n), np.vstack(c)
    me = bpy.data.meshes.new(nome); me.from_pydata(paraBlender(v).tolist(), [], f)
    for m in mats:
        me.materials.append(material(m))
    me.polygons.foreach_set('material_index', mi)
    a = me.color_attributes.new('Cor', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.hstack([np.clip(c, 0, 1), np.ones((k, 1))]).astype('f4').ravel())
    me.color_attributes.active_color = a
    if any(getattr(p, 'uv', None) is not None for p in pecas):
        uv = np.vstack([p.uv if getattr(p, 'uv', None) is not None else np.zeros((len(p.v), 2)) for p in pecas])
        lay = me.uv_layers.new(name='UV'); ix = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', ix); lay.data.foreach_set('uv', uv[ix].ravel())
    me.update()
    if not plano:
        me.polygons.foreach_set('use_smooth', [True] * len(f))
        me.normals_split_custom_set_from_vertices(paraBlender(n).tolist())
    ob = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(ob)
    if esqueleto:
        grupos, k = {}, 0
        for p in pecas:
            w = p.peso(p.v) if callable(p.peso) else {p.peso: np.ones(len(p.v))}
            for osso, val in w.items():
                g = grupos.get(osso) or grupos.setdefault(osso, ob.vertex_groups.new(name=osso))
                for i, x in enumerate(np.broadcast_to(val, len(p.v))):
                    if x > 0.001:
                        g.add([k + i], float(x), 'REPLACE')
            k += len(p.v)
        ob.parent = esqueleto; m = ob.modifiers.new('esq', 'ARMATURE'); m.object = esqueleto
    return ob


def esqueleto(juntas):
    """juntas = {nome: (posição no jogo, pai)}. Todos os ossos apontam para cima, para que a rotação
    de repouso no GLB seja zero e as poses do jogo se apliquem direto."""
    arm = bpy.data.armatures.new('esqueleto'); ob = bpy.data.objects.new('esqueleto', arm)
    bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for nome, (p, pai) in juntas.items():
        b = arm.edit_bones.new(nome); b.head = (p[0], -p[2], p[1]); b.tail = b.head + Vector((0, 0, 0.08)); b.roll = 0
        if pai:
            b.parent = arm.edit_bones[pai]
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob


def compactar(cam):
    """Reescreve o GLB com normais em 8 bits, cores em 16 e pesos em 8 (KHR_mesh_quantization): cerca de metade do tamanho."""
    d = open(cam, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; g = json.loads(d[20:20 + n]); b = d[28 + n:]
    TIPO = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; COMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
    dados = []
    for a in g['accessors']:
        bv = g['bufferViews'][a['bufferView']]; k = COMP[a['type']]
        assert 'byteStride' not in bv or bv['byteStride'] == np.dtype(TIPO[a['componentType']]).itemsize * k
        dados.append(np.frombuffer(b, TIPO[a['componentType']], a['count'] * k, bv.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k))
    passo = {}
    for m in g['meshes']:
        for p in m['primitives']:
            for nome, i in p['attributes'].items():
                a, v = g['accessors'][i], dados[i]
                if i in passo:
                    continue
                if nome == 'NORMAL':
                    v = np.hstack([np.round(np.clip(v, -1, 1) * 127), np.zeros((len(v), 1))]).astype('i1'); a.update(componentType=5120, normalized=True); passo[i] = 4
                elif nome == 'COLOR_0' and a['componentType'] == 5126:
                    v = np.round(np.clip(v, 0, 1) * 65535).astype('<u2')
                    if v.shape[1] == 3:
                        v = np.hstack([v, np.full((len(v), 1), 65535, '<u2')]); a['type'] = 'VEC4'
                    a.update(componentType=5123, normalized=True); passo[i] = 8
                elif nome == 'WEIGHTS_0':
                    w = np.round(v / v.sum(1, keepdims=True) * 255).astype(int); w[np.arange(len(w)), w.argmax(1)] += 255 - w.sum(1)
                    v = w.astype('u1'); a.update(componentType=5121, normalized=True); passo[i] = 4
                else:
                    passo[i] = v.dtype.itemsize * v.shape[1]
                if nome != 'POSITION':
                    a.pop('min', None); a.pop('max', None)
                dados[i] = v
    out, g['bufferViews'] = b'', []
    for i, (a, v) in enumerate(zip(g['accessors'], dados)):
        out += b'\0' * (-len(out) % 4); bv = {'buffer': 0, 'byteOffset': len(out), 'byteLength': v.nbytes}
        if i in passo:
            bv |= {'byteStride': passo[i], 'target': 34962}
        elif a['type'] == 'SCALAR':
            bv['target'] = 34963
        a['bufferView'] = i; a.pop('byteOffset', None); g['bufferViews'].append(bv); out += v.tobytes()
    out += b'\0' * (-len(out) % 4); g['buffers'] = [{'byteLength': len(out)}]
    for k in ('extensionsUsed', 'extensionsRequired'):
        g[k] = sorted(set(g.get(k, [])) | {'KHR_mesh_quantization'})
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(cam, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(out)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(out), b'BIN\0') + out)


def exportar(arquivo, extras=False):
    os.makedirs(SAIDA, exist_ok=True); cam = os.path.join(SAIDA, arquivo)
    bpy.ops.export_scene.gltf(filepath=cam, export_format='GLB', export_yup=True, export_animations=False, export_texcoords=any(m.uv_layers for m in bpy.data.meshes),
                              export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_extras=extras, export_morph=False)
    compactar(cam)
    print('GLB', arquivo, round(os.path.getsize(cam) / 1024), 'KB')


def previa(arquivo, vistas, px=420, escala=2.3, alvo=(0, 1, 0), dist=6, persp=None):
    """Imagem de conferência: uma vista ao lado da outra."""
    s = bpy.context.scene; r = s.render; r.engine = 'BLENDER_EEVEE'; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .7, .95, 1); bg.inputs[1].default_value = .8
    l = bpy.data.lights.new('sol', 'SUN'); l.energy = 3; l.angle = .1; lo = bpy.data.objects.new('sol', l); s.collection.objects.link(lo)
    lo.rotation_euler = Vector((14, -10, 32)).to_track_quat('Z', 'Y').to_euler()
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); s.collection.objects.link(co); s.camera = co
    if persp:
        cd.angle = math.radians(persp)
    else:
        cd.type = 'ORTHO'; cd.ortho_scale = escala
    r.resolution_x = r.resolution_y = px; r.image_settings.file_format = 'PNG'
    A = Vector((alvo[0], -alvo[2], alvo[1])); imgs = []
    for i, (az, el) in enumerate(vistas):
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        co.location = A + d * dist; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        r.filepath = f'{arquivo}_{i}.png'; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(r.filepath); b = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(b); imgs.append(b.reshape(px, px, 4)); os.remove(r.filepath)
    t = np.concatenate(imgs, 1); im = bpy.data.images.new('p', t.shape[1], px); im.pixels.foreach_set(t.ravel().astype('f4'))
    im.filepath_raw = arquivo + '.png'; im.file_format = 'PNG'; im.save()


def argumento(nome):
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    return a[a.index(nome) + 1] if nome in a else None
