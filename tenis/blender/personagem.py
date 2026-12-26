"""Gera um personagem: corpo, roupa, tênis e cabelo com esqueleto, a partir da ficha dele em fichas.py.
Uso: blender -b --python personagem.py -- --quem leonardo             (modelo)
     blender -b --python personagem.py -- --quem leonardo --retrato   (foto do menu)
As juntas são as mesmas do buildCharacter do jogo. Olhos, sobrancelhas, nariz, boca, lentes, munhequeira e raquete
continuam sendo montados pelo jogo. As duas mãos são fechadas, para o backhand de duas mãos."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *
from fichas import FICHAS
from cabelos import cabelos

QUEM = argumento('--quem') or 'leonardo'
F = FICHAS[QUEM]
FEM, JUIZ = F.get('fem', False), F.get('juiz', False)
REGATA = FEM or F.get('regata', False)
PELE, CAMISA, SHORTS, TRIM = cor(F['pele']), cor(F['camisa']), cor(F['shorts']), cor(F['trim'])
BRANCO, DETALHE = cor(0xf7f8fa), cor(F.get('detalhe', F['camisa']))        # detalhe = cor de faixas, tênis e meias

T, C, Q = 0.84, 1.36, 0.78                                                # alturas de tronco, cabeça e quadril
OX = 0.194 if FEM else 0.24                                               # ombro
OY, CY, MY = T + 0.432, T + 0.177, T - 0.068                              # alturas de ombro, cotovelo e mão
PX, PY, JY = 0.106 if FEM else 0.104, 0.74, 0.39                          # perna (x), quadril da perna e joelho
GB, GP = (0.84, 0.95) if FEM else (1.0, 1.0)                              # grossura de braços e pernas
JUNTAS = {'hips': ((0, Q, 0), None), 'torso': ((0, T, 0), 'hips'), 'head': ((0, C, 0), 'torso')}
for l, s in (('r', -1), ('l', 1)):
    JUNTAS |= {l + 'Sh': ((s * OX, OY, 0), 'torso'), l + 'El': ((s * OX, CY, 0), l + 'Sh'), l + 'Hand': ((s * OX, MY, 0), l + 'El'),
               l + 'Hip': ((s * PX, PY, 0), 'hips'), l + 'Knee': ((s * PX, JY, 0), l + 'Hip')}
pecas = []


def por(p):
    pecas.append(p); return p


def par(p, g, osso):
    """Peça do lado esquerdo e o espelho dela no direito."""
    por(p); por(p.espelho(g + '_r', osso('r') if callable(osso) else 'r' + osso))


# ---------- tronco ----------
if FEM:
    YS, AS, BS = [-.09, -.05, 0, .06, .14, .24, .35, .43, .47, .50, .54], [.200, .192, .184, .180, .168, .163, .178, .172, .145, .105, .075], [.160, .153, .146, .141, .130, .127, .138, .128, .108, .088, .070]
else:
    YS, AS, BS = [-.09, -.05, 0, .10, .25, .36, .43, .47, .50, .54], [.236, .231, .224, .214, .215, .222, .212, .182, .135, .085], [.193, .188, .180, .171, .170, .172, .156, .126, .100, .078]
OMBRO = ((0, .468, -.006), (.160, .428, -.004), .052, .052) if FEM else ((0, .468, -.006), (.214, .424, -.002), .060, .074)


def tronco(x, y, z, folga=0.0):
    y = y - T
    a, b = np.interp(y, YS, AS), np.interp(y, YS, BS)
    z = z - 0.006
    r = (np.abs(x / a) ** 2.35 + np.abs(z / b) ** 2.35) ** (1 / 2.35)
    d = (r - 1) * np.minimum(a, b)
    ang = np.arctan2(x, z)
    d = d + 0.0042 * np.sin(ang * 7 + y * 14) * suave(-y, -.24, .02)                      # dobras perto da barra
    d = d + 0.0035 * np.sin((y - np.abs(x) * .8) * 60) * np.exp(-((np.abs(x) - .17) / .05) ** 2) * suave(-y, -.40, -.30) * suave(y, .10, .2)
    d = corte(d, np.maximum(-(y + (.045 if FEM else .070)), y - .53), .014)
    for s in (-1, 1):
        a, b, ra, rb = OMBRO
        d = uniao(d, capsula(x, y, z, a, (s * b[0], b[1], b[2]), ra, rb), .055)
    return d - folga


LIM = (-.30, .74, -.24), (.30, 1.42, .24)
if REGATA:
    def cavas(x, y, z):
        """Decote e cavas da regata (positivo = pele à mostra)."""
        y = y - T; ax = np.abs(x)
        cava = np.sqrt(((y - .425) / 1.15) ** 2 + z ** 2) - (.090 if FEM else .098)
        lim = .118 if FEM else .150
        dec = np.sqrt((x / .95) ** 2 + ((y - .545) / 1.05) ** 2) - np.where(z > 0, .108, .090)
        return np.minimum(np.maximum(cava, lim - ax), dec)
    camisa = lambda x, y, z, o=0.0: corte(tronco(x, y, z, .004 + o), -cavas(x, y, z), .004)
    por(esculpir(camisa, *LIM, .0085, 1000, CAMISA, grupo='tronco', peso='torso'))
    por(esculpir(lambda x, y, z: np.maximum(tronco(x, y, z, -.004), T + .27 - y), (-.30, T + .24, -.24), (.30, 1.42, .24), .0095, 420, PELE, 'pele', 'tronco', 'torso'))

    def borda(x, y, z, e=.004):
        """Distância até a borda medida ao longo do tecido: dá um viés de largura constante."""
        g = lambda f: np.stack([f(x + e, y, z) - f(x - e, y, z), f(x, y + e, z) - f(x, y - e, z), f(x, y, z + e) - f(x, y, z - e)]) / (2 * e)
        c, n = g(cavas), g(tronco); n = n / np.maximum(np.sqrt((n * n).sum(0)), 1e-6)
        t = c - n * (c * n).sum(0); return cavas(x, y, z) / np.maximum(np.sqrt((t * t).sum(0)), .12)
    vies = lambda x, y, z: corte(tronco(x, y, z, .0085), np.abs(borda(x, y, z) + .006) - .0080, .003)        # viés das cavas e do decote
    por(esculpir(lambda x, y, z: np.maximum(vies(x, y, z), T + .28 - y), (-.27, T + .26, -.22), (.27, 1.40, .22), .0062, 620, TRIM, grupo='tronco', peso='torso'))
else:
    camisa = tronco
    por(esculpir(tronco, *LIM, .009, 900, CAMISA, grupo='tronco', peso='torso'))
if not FEM:
    por(esculpir(lambda x, y, z: corte(tronco(x, y, z, .0075 if REGATA else .0035), np.abs(y - (T - .055)) - .010, .004), (-.28, .75, -.24), (.28, .82, .24), .0065, 200, CAMISA * .82, grupo='tronco', peso='torso'))   # barra

if not REGATA:
    if F.get('gola', 'polo') == 'polo':
        def gola(x, y, z):
            y = y - T; yy = y - (.505 - z * .22)
            r = np.sqrt((x / 1.06) ** 2 + ((z + .002) / .94) ** 2)
            d = np.sqrt((r - .092) ** 2 + (yy / 1.7) ** 2) - .0145                            # pé da gola
            for s in (-1, 1):                                                                # pontas
                d = uniao(d, capsula(x, y, z, (s * .030, .492, .100), (s * .080, .452, .137), .021, .011), .014)
            return d
        por(esculpir(gola, (-.14, 1.24, -.14), (.14, 1.41, .19), .006, 460, TRIM, grupo='tronco', peso='torso'))
        frente = lambda x, y, z: corte(corte(tronco(x, y, z, .005), np.abs(x) - .021, .004), np.maximum(-(y - T - .345), y - T - .475), .004)
        por(esculpir(lambda x, y, z: np.maximum(frente(x, y, z), .03 - z), (-.05, 1.16, .02), (.05, 1.34, .22), .005, 60, TRIM, grupo='tronco', peso='torso'))
        for yb in (.445, .405, .365):                                                         # botões
            zb = np.linspace(.10, .22, 200); i = np.argmin(np.abs(tronco(np.zeros(200), np.full(200, T + yb), zb)))
            por(esculpir(lambda x, y, z: elipsoide(x, y, z, (0, T + yb, zb[i] + .006), (.0085, .0085, .005)), (-.014, T + yb - .014, zb[i] - .006), (.014, T + yb + .014, zb[i] + .016), .0024, 20, CAMISA * .6, grupo='tronco', peso='torso'))
    else:                                                                                     # gola careca
        por(esculpir(lambda x, y, z: np.sqrt((np.sqrt((x / 1.08) ** 2 + ((z + .002) / .96) ** 2) - .092) ** 2 + ((y - T - .502 + z * .22) / 1.3) ** 2) - .0135, (-.13, 1.28, -.13), (.13, 1.41, .13), .006, 300, TRIM, grupo='tronco', peso='torso'))
if F.get('faixa'):                                                                             # faixa horizontal no peito
    y0, y1, c = F['faixa']
    por(esculpir(lambda x, y, z: corte(camisa(x, y, z, .0035) if REGATA else tronco(x, y, z, .0035), np.maximum(y0 - (y - T), y - T - y1), .003), (-.27, T + y0 - .02, -.22), (.27, T + y1 + .02, .22), .0065, 260, cor(c), grupo='tronco', peso='torso'))

# nome nas costas: é o lado que a câmera mostra durante a partida
if F.get('nome'):
    bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = F['nome']; t.data.size = .125; t.data.align_x = 'CENTER'; t.data.space_character = 1.12; t.data.offset = .0035
    t.data.resolution_u = 3 if len(F['nome']) < 5 else 2; bpy.context.view_layer.update()
    k = min(1.0, (.245 if FEM else .315) / t.dimensions.x); t.data.size *= k; bpy.ops.object.convert(target='MESH'); t = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for k in np.arange(-.18, .181, .03):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k, 0, 0), plane_no=(1, 0, 0))
    tv = np.array([v.co[:] for v in bm.verts]); tf = [tuple(v.index for v in q.verts) for q in bm.faces]
    bm.free(); bpy.data.objects.remove(t)
    lv = np.stack([-tv[:, 0], T + (.165 if FEM else .285) + tv[:, 1], np.full(len(tv), -.30)], 1)
    for _ in range(60):                                                                       # encosta nas costas
        lv[:, 2] += np.clip(tronco(*lv.T, .008 if REGATA else .004), -.02, .02) * .8
    ln = lv * [1, 0, 1]; ln = ln / np.linalg.norm(ln, axis=1, keepdims=True)
    q = np.array([a[:3] for a in tf]); s = np.sum(np.cross(lv[q[:, 1]] - lv[q[:, 0]], lv[q[:, 2]] - lv[q[:, 0]]) * ln[q[:, 0]])
    por(Peca(lv, tf if s > 0 else [a[::-1] for a in tf], ln, cor(F.get('corNome', 0xf7f8fa)), 'tecido', 'letra', 'torso'))

# ---------- braços ----------
EIXO = np.array([0, math.cos(-.45), math.sin(-.45)])                                          # cabo da raquete na mão


def braco(x, y, z):
    """Braço esquerdo com a mão fechada em volta do cabo; o direito é o espelho."""
    x = x - OX
    topo = 0 if REGATA else -.02
    d = capsula(x, y, z, (0, OY + topo, 0), (0, CY, 0), .058 * GB, .049 * GB)
    if REGATA:                                                                                # ombro à mostra
        d = uniao(d, elipsoide(x, y, z, (-.004, OY - .004, 0), (.064 * GB, .070 * GB, .066 * GB)), .02)
    d = uniao(d, elipsoide(x, y, z, (.004, OY - .13, .010), (.053 * GB, .085, .056 * GB)), .03)
    d = uniao(d, capsula(x, y, z, (0, CY, 0), (0, MY + .012, 0), .049 * GB, .037 * GB), .02)
    d = uniao(d, elipsoide(x, y, z, (.004, CY - .062, .006), (.050 * GB, .078, .051 * GB)), .03)
    y = y - MY; c = np.array([0, -.035, .010]) - EIXO * .052
    px, py, pz = x - c[0], y - c[1], z - c[2]
    h = py * EIXO[1] + pz * EIXO[2]
    r = np.sqrt(px * px + (py - h * EIXO[1]) ** 2 + (pz - h * EIXO[2]) ** 2); g = .93 if FEM else 1
    m = elipsoide(x, y, z, (.010, -.034, -.004), (.031 * g, .046, .040 * g))
    for o, rd in ((-.040, .0150), (-.0145, .0160), (.011, .0160), (.036, .0148)):              # dedos em volta do cabo
        m = uniao(m, np.sqrt((r - .0335) ** 2 + (h - o) ** 2) - rd * g, .0055)
    m = uniao(m, capsula(x, y, z, (-.012, -.030, .030), (-.034, -.066, .062), .0165 * g, .0140 * g), .010)
    return uniao(d, m, .020)


def pesoBraco(l):
    def w(v):
        k = suave(-v[:, 1], -(CY + .045), -(CY - .045)); p = suave(-v[:, 1], -(MY + .022), -(MY - .022))
        return {l + 'Sh': 1 - k, l + 'El': k * (1 - p), l + 'Hand': k * p}
    return w


par(esculpir(braco, (OX - .10, .62, -.10), (OX + .10, OY + .08, .12), .0062, 1050, PELE, 'pele', 'braco_l', pesoBraco('l')), 'braco', pesoBraco)

if not REGATA:
    def manga(x, y, z, folga=0.0):                                                            # gira inteira com o ombro
        x = x - OX; y = y - OY
        r = np.sqrt((x - .004) ** 2 + z ** 2); raio = np.interp(y, [-.135, -.06, 0], [.086, .078, .070])
        d = np.where(y > -.004, np.sqrt((x - .004) ** 2 + y ** 2 + z ** 2) - .070, r - raio)
        d = d + .0028 * np.sin(np.arctan2(x, z) * 5 + y * 30) * suave(-y, .02, .12)
        return corte(corte(d - folga, -(y + .128), .006), -np.maximum(r - (raio - .013), y + .060), .004)
    par(esculpir(manga, (.14, 1.12, -.11), (.36, 1.37, .11), .0068, 300, cor(F.get('mangas', F['camisa'])), grupo='braco_l', peso='lSh'), 'braco', 'Sh')
    for a, b in ((-.126, -.104), (-.090, -.080)):
        par(esculpir(lambda x, y, z: corte(manga(x, y, z, .0035), np.maximum(-(y - OY - a), y - OY - b), .003), (.14, 1.13, -.11), (.36, 1.21, .11), .0052, 110, TRIM, grupo='braco_l', peso='lSh'), 'braco', 'Sh')


# ---------- shorts, saia e pernas ----------
def shorts(x, y, z, folga=0.0, barra=.495):
    e = .90 if FEM else 1
    a = np.interp(y, [.66, .74, .82, .88], [.215, .214, .203, .192]) * e; b = np.interp(y, [.66, .74, .82, .88], [.165, .172, .165, .155]) * e
    d = (np.sqrt((x / a) ** 2 + ((z + .004) / b) ** 2) - 1) * np.minimum(a, b)
    d = corte(d, np.maximum(y - .87, .69 - y), .03)
    vaos = 1e3
    for s in (-1, 1):
        r = np.sqrt((x - s * np.interp(y, [.49, .74], [.113, .102])) ** 2 + (z / 1.08) ** 2); rr = np.interp(y, [.49, .60, .76], [.107, .1045, .108]) * e
        p = r - rr + .0040 * np.sin(np.arctan2(x - s * .11, z) * 5 + s) * suave(-y, -.66, -.50)
        d = uniao(d, corte(p, np.maximum(y - .78, barra - y), .006), .022)
        vaos = np.minimum(vaos, np.maximum(r - (rr - .014), y - barra - .05))
    return corte(d - folga, -vaos, .004)


def pesoShorts(v):
    k = suave(-v[:, 1], -.80, -.665); r = suave(-v[:, 0], -.022, .022)
    return {'hips': 1 - k, 'rHip': k * r, 'lHip': k * (1 - r)}


if FEM:
    por(esculpir(lambda x, y, z: shorts(x, y, z, -.012, .62), (-.24, .60, -.20), (.24, .88, .20), .008, 420, SHORTS * .86, grupo='tronco', peso=pesoShorts))
    PR, LI, SG = 18, 6, 72                                                                    # saia plissada, com avesso
    def folha(d, tom):
        v, n = [], []
        for j in range(LI + 1):
            t = j / LI; rb = .186 + (.292 - .186) * t ** .92; am = .002 + .020 * t
            for i in range(SG):
                a = i / SG * 2 * math.pi; w = math.cos(a * PR); r = rb + am * (abs(w) ** .7 * (1 if w > 0 else -1)) + d
                v.append((math.cos(a) * r * 1.03, Q + .045 - .262 * t, math.sin(a) * r * .92)); n.append(tom * (.80 + .20 * (w + 1) / 2) if t > .1 else tom)
        f = [(j * SG + i, j * SG + (i + 1) % SG, (j + 1) * SG + (i + 1) % SG, (j + 1) * SG + i) for j in range(LI) for i in range(SG)]
        v = np.array(v); m = lisa(v, f)
        if np.sum(m * v * [1, 0, 1]) * (1 if d >= 0 else -1) < 0:
            f = [q[::-1] for q in f]; m = -m
        return v, f, m, np.array(n)[:, None] * SHORTS
    def pesoSaia(v):
        k = .42 * suave(-v[:, 1], -.76, -.56); r = suave(-v[:, 0], -.10, .10); return {'hips': 1 - k, 'rHip': k * r, 'lHip': k * (1 - r)}
    for d, tom in ((0.0, 1.0), (-.006, .55)):
        v, f, m, c = folha(d, tom); por(Peca(v, f, m, c, 'tecido', 'tronco', pesoSaia))
    por(esculpir(lambda x, y, z: corte((np.sqrt((x / 1.03) ** 2 + (z / .92) ** 2) - .201), np.abs(y - Q - .040) - .019, .007), (-.22, Q + .01, -.20), (.22, Q + .07, .20), .0065, 260, DETALHE, grupo='tronco', peso='hips'))
else:
    por(esculpir((lambda x, y, z: shorts(x, y, z, -.014, .60)) if JUIZ else shorts, (-.27, .47, -.22), (.27, .90, .22), .0072, 1000, SHORTS, grupo='tronco', peso=pesoShorts))
    if not JUIZ:
        m = esculpir(lambda x, y, z: corte(shorts(x, y, z, .0035), np.maximum(np.abs(z + .006) - .017, .12 - x), .003), (.12, .48, -.04), (.27, .88, .04), .0055, 70, DETALHE if F['shorts'] != F.get('detalhe', F['camisa']) else TRIM, grupo='tronco', peso=pesoShorts)
        por(m); por(m.espelho())


def perna(x, y, z, folga=0.0):
    x = x - PX
    d = capsula(x, y, z, (0, .64, 0), (0, JY, 0), .069 * GP, .056 * GP)
    d = uniao(d, elipsoide(x, y, z, (0, .400, .012), (.050 * GP, .046, .052 * GP)), .02)
    d = uniao(d, capsula(x, y, z, (0, JY, 0), (0, .17, -.004), .054 * GP, .043 * GP), .02)
    return uniao(d, elipsoide(x, y, z, (.002, .285, -.016), (.050 * GP, .085, .049 * GP)), .03) - folga


def pesoPerna(l):
    def w(v):
        k = suave(-v[:, 1], -(JY + .05), -(JY - .05)); return {l + 'Hip': 1 - k, l + 'Knee': k}
    return w


if JUIZ:                                                                                      # calça comprida
    par(esculpir(lambda x, y, z: uniao(perna(x, y, z, .014), corte(np.sqrt((x - PX) ** 2 + z ** 2) - .062, np.maximum(y - .34, .085 - y), .01), .03), (.02, .06, -.11), (.20, .68, .11), .0075, 520, SHORTS, grupo='perna_l', peso=pesoPerna('l')), 'perna', pesoPerna)
else:
    par(esculpir(perna, (.02, .13, -.10), (.19, .66, .10), .0075, 460, PELE, 'pele', 'perna_l', pesoPerna('l')), 'perna', pesoPerna)

    def meia(x, y, z, folga=0.0):
        x = x - PX; r = np.sqrt(x * x + (z + .006) ** 2); rr = np.interp(y, [.05, .12, .22], [.047, .0475, .0555]) * (.97 if FEM else 1)
        return corte(r - rr + .0016 * np.cos(y * 520) * suave(y, .165, .172) - folga, np.maximum(y - (.19 if FEM else .222), .05 - y), .007)
    par(esculpir(meia, (.03, .04, -.08), (.18, .24, .08), .0052, 260, BRANCO, grupo='perna_l', peso='lKnee'), 'perna', 'Knee')
    par(esculpir(lambda x, y, z: corte(meia(x, y, z, .003), np.abs(y - .150) - .0075, .003), (.03, .13, -.08), (.18, .17, .08), .0048, 90, DETALHE, grupo='perna_l', peso='lKnee'), 'perna', 'Knee')


# ---------- tênis ----------
def pegada(x, z, folga=0.0):
    a = np.clip((z + .040) / .150, 0, 1)
    return np.sqrt((x - .004 * a) ** 2 + (z - (-.040 + .150 * a)) ** 2) - (.060 + .015 * suave(a)) - folga


def chapa(x, y, z, y0, y1, folga, r=.006):
    return corte(pegada(x, z, folga), np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2, r)


def cabedal(x, y, z, folga=0.0):
    x = x - PX; z = z - .012
    d = capsula(x, y * 1.02, z, (0, .052, -.042), (.003, .038, .100), .061, .056)
    d = uniao(d, capsula(x, y, z, (0, .060, -.034), (0, .108, -.026), .056, .054), .025)
    d = uniao(d, capsula(x, y, z, (0, .085, .020), (0, .126, .006), .036, .026), .02)          # língua
    d = corte(d, y - .128, .012)
    boca = np.maximum(np.sqrt(x * x + (z + .018) ** 2) - .043, .100 - y)
    return corte(corte(d - folga, -boca, .006), .020 - y, .004)


lz = lambda f: (lambda x, y, z: f(x - PX, y, z - .012))
CORT = cor(F.get('tenis', 0xf7f8fa)); PONTA = CORT * .84
for campo, tr, c in (
        (lz(lambda x, y, z: chapa(x, y, z, .001, .016, .006)), 110, cor(0x2b3346)),
        (lz(lambda x, y, z: chapa(x, y - .012 * suave(z, .06, .17), z, .014, .040, .004, .010)), 200, BRANCO),
        (cabedal, 560, CORT),
        (lambda x, y, z: corte(cabedal(x, y, z, .0035), np.maximum(z + .062 + (y - .06) * .5, y - .106), .004), 110, DETALHE),
        (lambda x, y, z: corte(cabedal(x, y, z, .0032), np.maximum(np.abs(z - .035 + (y - .06) * .75) - .0125, np.maximum(y - .083, .036 - np.abs(x - PX))), .003), 90, DETALHE),
        (lambda x, y, z: corte(cabedal(x, y, z, .0030), np.maximum(.118 - z - (y - .04) * .2, y - .064), .004), 100, PONTA)):
    par(esculpir(campo, (.01, -.01, -.13), (.20, .15, .21), .0058, tr, c, grupo='perna_l', peso='lKnee'), 'perna', 'Knee')
for yl, zl in ((.104, .050), (.094, .068), (.084, .087)):                                     # cadarço
    par(esculpir(lambda x, y, z: mecha(x, y, z, [(PX - .030, yl - .014, zl - .004), (PX, yl + .002, zl + .004), (PX + .030, yl - .014, zl - .004)], lambda u: .0062, 5), (.06, .055, .02), (.15, .125, .12), .0038, 44, DETALHE, grupo='perna_l', peso='lKnee'), 'perna', 'Knee')


# ---------- cabeça ----------
def raioCabeca(t):
    return np.cos(-math.pi / 2 + t * math.pi) * .255 + np.where((t > 0) & (t < 1), np.exp(-((t - .36) / .16) ** 2) * .015 - np.exp(-((t - .78) / .22) ** 2) * .005, 0)


U, V = 30, 20                                                                                 # mesma superfície do vinylHeadGeo: o rosto do jogo encaixa
hv = [(0, .035, 0)]
for j in range(1, V):
    tt = j / V
    for i in range(U):
        p = i / U * 2 * math.pi; r = float(raioCabeca(np.array(tt))); hv.append((math.sin(p) * r * 1.03, .28 + math.sin(-math.pi / 2 + tt * math.pi) * .245, math.cos(p) * r * .94))
hv.append((0, .525, 0)); hv = np.array(hv); hf = []
for i in range(U):
    k = (i + 1) % U; hf.append((0, 1 + k, 1 + i)); b = 1 + (V - 2) * U; hf.append((len(hv) - 1, b + i, b + k))
    for j in range(V - 2):
        a = 1 + j * U; hf.append((a + i, a + k, a + U + k, a + U + i))
hv[:, 1] += C
n = lisa(hv, hf)
if np.sum(n * (hv - [0, C + .28, 0])) < 0:
    hf = [q[::-1] for q in hf]; n = -n
rosado = np.exp(-(((np.abs(hv[:, 0]) - .155) / .060) ** 2 + ((hv[:, 1] - C - .222) / .050) ** 2)) * (hv[:, 2] > 0)
por(Peca(hv, hf, n, mistura(PELE, PELE * [1.03, .74, .70], rosado * .5), 'pele', 'cabeca', 'head'))
por(esculpir(lambda x, y, z: capsula(x, y - C, z, (0, -.05, -.004), (0, .07, -.004), .070 * (.9 if FEM else 1), .068 * (.9 if FEM else 1)), (-.09, 1.26, -.09), (.09, 1.44, .09), .009, 90, PELE, 'pele', 'cabeca', 'head'))


def orelha(x, y, z):
    x, y = x - .262, y - C - .272; z = z + .008
    c, s = math.cos(.38), math.sin(.38); x, z = x * c - z * s, x * s + z * c                  # abre para a frente
    d = elipsoide(x, y, z, (0, 0, 0), (.026, .058, .046))
    return uniao(corte(d, -elipsoide(x, y, z, (.024, .004, .006), (.020, .036, .027)), .010), elipsoide(x, y, z, (.012, -.008, .020), (.011, .014, .009)), .008)


m = esculpir(orelha, (.21, 1.55, -.08), (.32, 1.71, .07), .0052, 200, lambda x, y, z: mistura(PELE, PELE * [1.02, .76, .70], np.exp(-(((y - C - .275) / .035) ** 2 + ((z - .004) / .03) ** 2)) * .7), 'pele', 'cabeca', 'head'); por(m); por(m.espelho())
for p in cabelos(F, C):
    por(p)

# ---------- sombra gravada nos vértices ----------
vizinhos = {'tronco': ('tronco', 'cabeca'), 'cabeca': ('cabeca',), 'braco_l': ('braco_l',), 'braco_r': ('braco_r',), 'perna_l': ('perna_l', 'tronco'), 'perna_r': ('perna_r', 'tronco')}
for g, viz in vizinhos.items():
    b = arvore([p for p in pecas if p.grupo in viz])
    for p in pecas:
        if p.grupo == g:
            ao = oclusao(p.v, p.n, b, .13 if p.mat != 'cabelo' else .07, 28)
            tom = np.array([1.0, .80, .74]) if p.mat == 'pele' else np.array([1.0, 1.0, 1.0])  # na pele a sombra puxa para o quente
            k = (1 - ao)[:, None] * {'cabelo': .85, 'pele': .45 if g == 'cabeca' else .7}.get(p.mat, .72)
            p.c = p.c * (1 - k * (1.0 - .25 * (tom - .74) / .26 * (p.mat == 'pele')))

if '--retrato' in sys.argv:                                    # só a foto para o menu: busto com o rosto, que no jogo é montado à parte
    from estudio import *
    from rosto import rosto
    objeto('busto', pecas + rosto(F, C)); estudio(224, .90 if F['estilo'] in ('princesa', 'cachos') else .82, (0, C + (.23 if FEM else .25), 0), (.30, .06, 1.0), ceu=.7, amostras=64)
    gravar([foto(224)], 1, f'retrato_{QUEM}.webp', 88); sys.stdout.flush(); os._exit(0)

objeto(QUEM, pecas, esqueleto(JUNTAS))
print('TRIS', QUEM, sum(p.tris for p in pecas), {m: sum(p.tris for p in pecas if p.mat == m) for m in sorted({p.mat for p in pecas})})
exportar(QUEM + '.glb')
if argumento('--imagem'):
    previa(argumento('--imagem'), [(20, 8), (90, 5), (180, 12)], px=380, escala=2.15, alvo=(0, 1.0, 0))
