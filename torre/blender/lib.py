"""Pequena biblioteca de modelagem procedural.

Tudo é escrito em coordenadas do jogo: x = esquerda, y = cima, z = frente.
A conversão para o Blender (x, -z, y) acontece só na hora de criar a malha,
de modo que o exportador glTF devolve exatamente as coordenadas do jogo.
"""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, Euler, noise
from mathutils.bvhtree import BVHTree


def lin(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def R(rx=0, ry=0, rz=0):
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'YXZ').to_matrix().to_4x4()


def S(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))


class Part:
    """Uma peça móvel: uma malha só, com um pivô."""

    def __init__(self, name, pivot=(0, 0, 0)):
        self.name, self.pivot = name, Vector(pivot)
        self.v, self.f, self.c, self.s = [], [], [], []
        self.stack = [Matrix.Identity(4)]
        self.jit = 0.05

    # ---- pilha de transformações
    def push(self, m):
        self.stack.append(self.stack[-1] @ m)
        return self

    def pop(self):
        self.stack.pop()

    # ---- entrada bruta
    def add(self, verts, faces, col, rough=0.85, smooth=False, m=None, jitter=None):
        mm = self.stack[-1] if m is None else self.stack[-1] @ m
        o = len(self.v)
        self.v += [mm @ Vector(p) for p in verts]
        k = 1 + random.uniform(-1, 1) * (self.jit if jitter is None else jitter)
        multi = isinstance(col, list)
        base = None if multi else [x * k for x in lin(col)] + [rough]
        for i, f in enumerate(faces):
            self.f.append([o + a for a in f])
            self.c.append([x * k for x in lin(col[i])] + [rough] if multi else base)
            self.s.append(smooth)
        return self

    # ---- primitivas
    def box(self, sx, sy, sz, pos=(0, 0, 0), rot=(0, 0, 0), col='#888888', r=0.85, bev=None, top=(1, 1), sh=(0, 0)):
        """Caixa chanfrada; top = escala da face de cima, sh = deslocamento dela."""
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        if bev is None:
            bev = min(sx, sy, sz) * 0.12
        b = min(bev, hx * .9, hy * .9, hz * .9)
        V, idx = [], {}
        for ix in (-1, 1):
            for iy in (-1, 1):
                for iz in (-1, 1):
                    for ax in range(3):
                        p = [ix * (hx - (b if ax != 0 else 0)), iy * (hy - (b if ax != 1 else 0)), iz * (hz - (b if ax != 2 else 0))]
                        t = (p[1] + hy) / (2 * hy)
                        p[0] = p[0] * (1 + (top[0] - 1) * t) + sh[0] * t
                        p[2] = p[2] * (1 + (top[1] - 1) * t) + sh[1] * t
                        idx[(ix, iy, iz, ax)] = len(V)
                        V.append(p)
        F = []
        for ax in range(3):
            o1, o2 = [a for a in range(3) if a != ax]
            for s in (-1, 1):
                q = []
                for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k = [0, 0, 0]
                    k[ax], k[o1], k[o2] = s, a, c
                    q.append(idx[(*k, ax)])
                F.append(q)
            for a in (-1, 1):
                for c in (-1, 1):
                    k = [0, 0, 0]
                    k[o1], k[o2] = a, c
                    k0, k1 = k[:], k[:]
                    k0[ax], k1[ax] = -1, 1
                    F.append([idx[(*k0, o1)], idx[(*k1, o1)], idx[(*k1, o2)], idx[(*k0, o2)]])
        for ix in (-1, 1):
            for iy in (-1, 1):
                for iz in (-1, 1):
                    F.append([idx[(ix, iy, iz, a)] for a in range(3)])
        return self.add(V, F, col, r, False, T(*pos) @ R(*rot))

    def loft(self, rings, col, r=0.85, smooth=True, caps=True, m=None):
        """Liga anéis com o mesmo número de pontos. col pode ser uma lista por segmento."""
        n = len(rings[0])
        V = [p for ring in rings for p in ring]
        F, C = [], []
        for i in range(len(rings) - 1):
            for j in range(n):
                F.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
                C.append(col[i] if isinstance(col, list) else col)
        if caps:
            F.append(list(range(n))[::-1]); C.append(C[0])
            F.append([(len(rings) - 1) * n + j for j in range(n)]); C.append(C[-2])
        return self.add(V, F, C, r, smooth, m)

    def tube(self, p0, p1, r0, r1=None, seg=8, col='#888888', r=0.85, smooth=True):
        r1 = r0 if r1 is None else r1
        a, b = Vector(p0), Vector(p1)
        d = (b - a)
        L = d.length
        q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4() if L > 1e-6 else Matrix.Identity(4)
        rings = []
        for z, rr in ((0, r0), (L, r1)):
            rings.append([(math.cos(2 * math.pi * k / seg) * rr, math.sin(2 * math.pi * k / seg) * rr, z) for k in range(seg)])
        return self.loft(rings, col, r, smooth, True, T(*a) @ q)

    def lathe(self, prof, seg=16, col='#888888', r=0.85, smooth=True, m=None, arc=None):
        """Revolução em torno de y; prof = [(raio, y)]."""
        rings = [[(math.sin(2 * math.pi * k / seg) * max(rr, 1e-3), y, math.cos(2 * math.pi * k / seg) * max(rr, 1e-3)) for k in range(seg)] for rr, y in prof]
        return self.loft(rings, col, r, smooth, True, m)

    def sph(self, rx, ry, rz, pos=(0, 0, 0), seg=10, rows=6, col='#888888', r=0.85, rot=(0, 0, 0), lump=0, lo=-90, hi=90, smooth=True, fr=1.0):
        prof = [(math.cos(math.radians(lo + (hi - lo) * i / rows)), math.sin(math.radians(lo + (hi - lo) * i / rows))) for i in range(rows + 1)]
        rings = []
        off = Vector((random.uniform(0, 99),) * 3)
        for rr, y in prof:
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                p = Vector((math.sin(a) * max(rr, .004), y, math.cos(a) * max(rr, .004)))
                g = 1 + (noise.noise(p * fr * 1.7 + off) * lump if lump else 0)
                ring.append((p.x * rx * g, p.y * ry * g, p.z * rz * g))
            rings.append(ring)
        return self.loft(rings, col, r, smooth, True, T(*pos) @ R(*rot))

    def ext(self, prof, width, pos=(0, 0, 0), rot=(0, 0, 0), col='#888888', r=0.85, w2=None, bev=0.0):
        """Extruda um perfil (z, y) ao longo de x, centrado."""
        w2 = width if w2 is None else w2
        h = width / 2
        if bev:
            cz = sum(p[0] for p in prof) / len(prof); cy = sum(p[1] for p in prof) / len(prof)
            def ins(p):
                d = Vector((p[0] - cz, p[1] - cy)); L = d.length
                d *= max(0, (L - bev)) / L
                return (cz + d.x, cy + d.y)
            rings = [[(-h, ins(p)[1], ins(p)[0]) for p in prof], [(-h + bev, p[1], p[0]) for p in prof],
                     [(h - bev, p[1], p[0]) for p in prof], [(h, ins(p)[1], ins(p)[0]) for p in prof]]
        else:
            rings = [[(-h, y, z) for z, y in prof], [(h, y, z) for z, y in prof]]
        return self.loft(rings, col, r, False, True, T(*pos) @ R(*rot))

    def plate(self, pts, th, pos=(0, 0, 0), rot=(0, 0, 0), col='#ffffff', r=0.85):
        """Polígono (x, y) com espessura em z: estrelas, cruzes, placas."""
        return self.loft([[(x, y, -th / 2) for x, y in pts], [(x, y, th / 2) for x, y in pts]], col, r, False, True, T(*pos) @ R(*rot))

    def star(self, rad, pos, rot=(0, 0, 0), col='#e8e6da'):
        # em cinco losangos convexos, para a triangulação não errar
        for i in range(5):
            a = math.radians(90 + 72 * i)
            p = [(0, 0)] + [(math.cos(a + d) * q, math.sin(a + d) * q) for d, q in ((-math.pi / 5, rad * .4), (0, rad), (math.pi / 5, rad * .4))]
            self.plate(p, .03, pos, rot, col)
        return self

    def cross(self, s, pos, rot=(0, 0, 0)):
        for w, l, c, t in ((.36, 1, '#e4e2d8', .02), (.2, 1, '#1c1c1c', .035)):
            for q in ((w, l), (l, w)):
                self.box(q[0] * s, q[1] * s, t, pos, rot, c, bev=.001)
        return self

    def sandbag(self, pos, ry=0, s=1.0, col='#b09a6c'):
        c = random.choice([col, '#a8925f', '#b8a378', '#9f8b60'])
        L, h, w = .62 * s, .24 * s, .36 * s
        rings = []
        for t, k in ((-.5, .35), (-.4, .82), (0, 1), (.4, .82), (.5, .35)):
            rings.append([(t * L, math.sin(a) * h / 2 * k + h / 2, math.cos(a) * w / 2 * k) for a in [2 * math.pi * j / 6 for j in range(6)]])
        return self.loft(rings, c, .95, True, True, T(*pos) @ R(0, ry + random.uniform(-6, 6), 0))

    def bagring(self, rad, rows, a0=0, a1=360, y=0, s=1.0, rz=None):
        """Parapeito de sacos de areia em arco; ângulo 0 aponta para a frente."""
        rz = rz or rad
        L = math.radians(a1 - a0) * (rad + rz) / 2
        n = max(2, int(L / (.6 * s)))
        for k in range(rows):
            for i in range(n):
                a = math.radians(a0 + (a1 - a0) * (i + (.5 if k % 2 else 0) + .25) / n)
                self.sandbag((math.sin(a) * rad, y + k * .2 * s, math.cos(a) * rz), math.degrees(a), s)
        return self


class Model:
    def __init__(self, name, ground=True, ao=1.4, mud=None):
        self.name, self.ground, self.aod, self.mud = name, ground, ao, mud
        self.parts = []

    def part(self, name, pivot=(0, 0, 0)):
        p = Part(name, pivot)
        self.parts.append(p)
        return p


def hemi(n):
    out = []
    for i in range(n):
        u, a = (i + .5) / n, i * 2.399963
        rr = math.sqrt(u)
        out.append(Vector((rr * math.cos(a), rr * math.sin(a), math.sqrt(1 - u))))
    return out


HEMI = hemi(20)


def to_b(p):
    return Vector((p.x, -p.z, p.y))


def build(model, coll):
    """Cria os objetos no Blender com oclusão ambiente gravada nas cores."""
    root = bpy.data.objects.new(model.name, None)
    coll.objects.link(root)
    AV, AF, made = [], [], []
    for p in model.parts:
        me = bpy.data.meshes.new(f'{model.name}.{p.name}')
        me.from_pydata([to_b(v) for v in p.v], [], p.f)
        me.validate(clean_customdata=False)
        if len(me.polygons) != len(p.f):
            raise RuntimeError(f'{me.name}: faces degeneradas')
        me.polygons.foreach_set('use_smooth', p.s)
        cols = p.c
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(f'{model.name}.{p.name}', me)
        ob.parent = root
        off = to_b(p.pivot)
        ob.location = off
        coll.objects.link(ob)
        o = len(AV)
        AV += [v.co + off for v in me.vertices]
        AF += [[o + i for i in f.vertices] for f in me.polygons]
        made.append((me, off, cols))
    if model.ground:
        o = len(AV)
        g = 60
        AV += [Vector((-g, -g, -.02)), Vector((g, -g, -.02)), Vector((g, g, -.02)), Vector((-g, g, -.02))]
        AF.append([o, o + 1, o + 2, o + 3])
    tree = BVHTree.FromPolygons(AV, AF)
    mud = lin(model.mud[0]) if model.mud else None
    for me, off, cols in made:
        me.set_sharp_from_angle(angle=math.radians(38))
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        buf = np.empty(len(me.loops) * 4, dtype=np.float32)
        cache = {}
        for f in me.polygons:
            n = f.normal
            tq = Vector((0, 0, 1)).rotation_difference(n)
            ctr = f.center
            base = cols[f.index]
            for li in f.loop_indices:
                vi = me.loops[li].vertex_index
                co = me.vertices[vi].co
                key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                a = cache.get(key)
                if a is None:
                    p = co.lerp(ctr, .06) + off + n * .012
                    occ = 0
                    for d in HEMI:
                        hit = tree.ray_cast(p, tq @ d, model.aod)
                        if hit[0] is not None:
                            occ += 1 - (hit[3] / model.aod) * .75
                    a = cache[key] = 1 - occ / len(HEMI)
                k = .30 + .70 * a ** .9
                c = [base[0] * k, base[1] * k * (.985 + .015 * a), base[2] * k * (.97 + .03 * a)]
                if mud:
                    h = (co + off).z
                    w = max(0, 1 - h / model.mud[1]) ** 1.3 * .65
                    c = [c[i] * (1 - w) + mud[i] * k * w for i in range(3)]
                buf[li * 4:li * 4 + 4] = [min(1, c[0]), min(1, c[1]), min(1, c[2]), base[3]]
        ca.data.foreach_set('color', buf)
        me.color_attributes.active_color = ca
        me.color_attributes.render_color_index = 0
        me.materials.append(bpy.data.materials['Pintura'])
    return root


def make_material():
    m = bpy.data.materials.new('Pintura')
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    at = nt.nodes.new('ShaderNodeVertexColor')
    at.layer_name = 'Col'
    nt.links.new(at.outputs['Color'], bs.inputs['Base Color'])
    nt.links.new(at.outputs['Alpha'], bs.inputs['Roughness'])
    return m
