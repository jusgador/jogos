"""Leonardo: corpo, roupa, tênis e cabelo com esqueleto. As juntas são as mesmas do buildCharacter do jogo.
Olhos, sobrancelhas, boca, munhequeira e raquete continuam sendo montados pelo jogo."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import *

PELE, CABELO, CAMISA, SHORTS, BRANCO = cor(0xf2c48d), cor(0xa0682f), cor(0x2f7bff), cor(0xf7f8fa), cor(0xf7f8fa)
Q, T, C = 0.78, 0.84, 1.36                 # alturas de quadril, tronco e cabeça
OX, OY, CY, MY = 0.24, T + 0.432, T + 0.177, T - 0.068   # ombro (x, y), cotovelo e mão
PX, PY, JY = 0.104, 0.74, 0.39             # perna (x), quadril da perna e joelho
JUNTAS = {'hips': ((0, Q, 0), None), 'torso': ((0, T, 0), 'hips'), 'head': ((0, C, 0), 'torso')}
for l, s in (('r', -1), ('l', 1)):
    JUNTAS |= {l + 'Sh': ((s * OX, OY, 0), 'torso'), l + 'El': ((s * OX, CY, 0), l + 'Sh'), l + 'Hand': ((s * OX, MY, 0), l + 'El'),
               l + 'Hip': ((s * PX, PY, 0), 'hips'), l + 'Knee': ((s * PX, JY, 0), l + 'Hip')}

pecas = []


def por(p):
    pecas.append(p); return p


# ---------- tronco ----------
YS = [-.09, -.05, 0, .10, .25, .36, .43, .47, .50, .54]
AS = [.236, .231, .224, .214, .215, .222, .212, .182, .135, .085]
BS = [.193, .188, .180, .171, .170, .172, .156, .126, .100, .078]


def tronco(x, y, z, folga=0.0):
    y = y - T
    a, b = np.interp(y, YS, AS), np.interp(y, YS, BS)
    z = z - 0.006
    r = (np.abs(x / a) ** 2.35 + np.abs(z / b) ** 2.35) ** (1 / 2.35)
    d = (r - 1) * np.minimum(a, b)
    ang = np.arctan2(x, z)
    d = d + 0.0042 * np.sin(ang * 7 + y * 14) * suave(-y, -.24, .02)                      # dobras perto da barra
    d = d + 0.0035 * np.sin((y - np.abs(x) * .8) * 60) * np.exp(-((np.abs(x) - .17) / .05) ** 2) * suave(-y, -.40, -.30) * suave(y, .10, .2)
    d = corte(d, np.maximum(-(y + .070), y - .53), .014)
    for s in (-1, 1):
        d = uniao(d, capsula(x, y, z, (0, .468, -.006), (s * .214, .424, -.002), .060, .074), .055)
    return d - folga


por(esculpir(tronco, (-.30, .74, -.24), (.30, 1.42, .24), .009, 900, CAMISA, grupo='tronco', peso='torso'))
# barra pespontada
por(esculpir(lambda x, y, z: corte(tronco(x, y, z, .0035), np.abs(y - (T - .055)) - .010, .004), (-.28, .75, -.24), (.28, .82, .24), .0065, 200, CAMISA * .82, grupo='tronco', peso='torso'))


def gola(x, y, z):
    y = y - T
    yy = y - (.505 - z * .22)
    r = np.sqrt((x / 1.06) ** 2 + ((z + .002) / .94) ** 2)
    d = np.sqrt((r - .092) ** 2 + (yy / 1.7) ** 2) - .0145                                # pé da gola
    for s in (-1, 1):                                                                    # pontas
        d = uniao(d, capsula(x, y, z, (s * .030, .492, .100), (s * .080, .452, .137), .021, .011), .014)
    return d


por(esculpir(gola, (-.14, 1.24, -.14), (.14, 1.41, .19), .006, 460, BRANCO, grupo='tronco', peso='torso'))
frente = lambda x, y, z: corte(corte(tronco(x, y, z, .005), np.abs(x) - .021, .004), np.maximum(-(y - T - .345), y - T - .475), .004)
por(esculpir(lambda x, y, z: np.maximum(frente(x, y, z), .03 - z), (-.05, 1.16, .02), (.05, 1.34, .22), .005, 60, BRANCO, grupo='tronco', peso='torso'))
for yb in (.445, .405, .365):                                                             # botões
    zb = np.linspace(.10, .22, 200); i = np.argmin(np.abs(tronco(np.zeros(200), np.full(200, T + yb), zb)))
    por(esculpir(lambda x, y, z: elipsoide(x, y, z, (0, T + yb, zb[i] + .006), (.0085, .0085, .005)), (-.014, T + yb - .014, zb[i] - .006), (.014, T + yb + .014, zb[i] + .016), .0024, 20, CAMISA * .6, grupo='tronco', peso='torso'))

# nome nas costas: é o lado que a câmera mostra durante a partida
bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = 'LEO'; t.data.size = .125; t.data.align_x = 'CENTER'; t.data.space_character = 1.12; t.data.offset = .0035
t.data.resolution_u = 3; bpy.ops.object.convert(target='MESH'); t = bpy.context.object
bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
for k in np.arange(-.15, .151, .03):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(k, 0, 0), plane_no=(1, 0, 0))
bm.verts.ensure_lookup_table(); tv = np.array([v.co[:] for v in bm.verts]); tf = [tuple(v.index for v in q.verts) for q in bm.faces]
bm.free(); bpy.data.objects.remove(t)
lv = np.stack([-tv[:, 0], T + .285 + tv[:, 1], np.full(len(tv), -.30)], 1)
for _ in range(60):                                                                       # encosta nas costas
    lv[:, 2] += np.clip(tronco(*lv.T, .004), -.02, .02) * .8
ln = lv * [1, 0, 1]; ln = ln / np.linalg.norm(ln, axis=1, keepdims=True)
q = np.array([a[:3] for a in tf]); s = np.sum(np.cross(lv[q[:, 1]] - lv[q[:, 0]], lv[q[:, 2]] - lv[q[:, 0]]) * ln[q[:, 0]])
por(Peca(lv, tf if s > 0 else [a[::-1] for a in tf], ln, BRANCO, 'tecido', 'letra', 'torso'))


# ---------- braços ----------
def braco(x, y, z, s):
    x = (x - s * OX) * s                                                                  # x > 0 = para fora
    d = capsula(x, y, z, (0, OY - .02, 0), (0, CY, 0), .058, .049)
    d = uniao(d, elipsoide(x, y, z, (.004, OY - .13, .010), (.053, .085, .056)), .03)
    d = uniao(d, capsula(x, y, z, (0, CY, 0), (0, MY + .012, 0), .049, .037), .02)
    d = uniao(d, elipsoide(x, y, z, (.004, CY - .062, .006), (.050, .078, .051)), .03)
    return x, d


def maoLivre(x, y, z):
    s = 1; x, d = braco(x, y, z, s); y = y - MY
    m = elipsoide(x, y, z, (-.002, -.040, .002), (.027, .050, .043))
    for i, zf in enumerate((-.031, -.011, .010, .030)):
        c = (.100, .116, .120, .108)[i]
        m = uniao(m, uniao(capsula(x, y, z, (-.001, -.062, zf * .95), (-.006, -c + .022, zf * 1.05), .0128, .0122), capsula(x, y, z, (-.006, -c + .022, zf * 1.05), (-.020, -c, zf), .0122, .0112), .004), .007)
    m = uniao(m, uniao(capsula(x, y, z, (-.004, -.022, .026), (-.012, -.052, .056), .0165, .0145), capsula(x, y, z, (-.012, -.052, .056), (-.018, -.078, .062), .0145, .0125), .006), .014)
    return uniao(d, m, .022)


EIXO = np.array([0, math.cos(-.45), math.sin(-.45)])                                      # cabo da raquete na mão


def maoRaquete(x, y, z):
    xo, d = braco(x, y, z, -1); y = y - MY
    c = np.array([0, -.035, .010]) - EIXO * .052
    px, py, pz = xo - c[0], y - c[1], z - c[2]
    h = py * EIXO[1] + pz * EIXO[2]
    ry, rz = py - h * EIXO[1], pz - h * EIXO[2]
    r = np.sqrt(px * px + ry * ry + rz * rz)
    m = elipsoide(xo, y, z, (.010, -.034, -.004), (.031, .046, .040))
    for k, o in enumerate((-.040, -.0145, .011, .036)):                                    # dedos em volta do cabo
        m = uniao(m, np.sqrt((r - .0335) ** 2 + (h - o) ** 2) - (.0150, .0160, .0160, .0148)[k], .0055)
    m = uniao(m, capsula(xo, y, z, (-.012, -.030, .030), (-.034, -.066, .062), .0165, .0140), .010)
    return uniao(d, m, .020)


def pesoBraco(l):
    def w(v):
        k = suave(-v[:, 1], -(CY + .045), -(CY - .045)); return {l + 'Sh': 1 - k, l + 'El': k}
    return w


pele = lambda x, y, z: mistura(PELE, PELE * [1.02, .80, .74], .55 * suave(-y, -(MY - .060), -(MY - .115)))
por(esculpir(maoLivre, (.15, .62, -.10), (.33, 1.29, .10), .0062, 1050, pele, 'pele', 'braco_l', pesoBraco('l')))
por(esculpir(maoRaquete, (-.33, .62, -.10), (-.15, 1.29, .12), .0062, 1000, PELE, 'pele', 'braco_r', pesoBraco('r')))


def manga(x, y, z, folga=0.0):                                                            # gira inteira com o ombro
    x = x - OX; y = y - OY
    r = np.sqrt((x - .004) ** 2 + z ** 2)
    raio = np.interp(y, [-.135, -.06, 0], [.086, .078, .070])
    d = np.where(y > -.004, np.sqrt((x - .004) ** 2 + y ** 2 + z ** 2) - .070, r - raio)
    d = d + .0028 * np.sin(np.arctan2(x, z) * 5 + y * 30) * suave(-y, .02, .12)
    dentro = np.maximum(r - (raio - .013), y + .060)
    return corte(corte(d - folga, -(y + .128), .006), -dentro, .004)


m = esculpir(manga, (.14, 1.12, -.11), (.36, 1.37, .11), .0068, 300, CAMISA, grupo='braco_l', peso='lSh'); por(m); por(m.espelho('braco_r', 'rSh'))
faixa = lambda a, b, o: (lambda x, y, z: corte(manga(x, y, z, o), np.maximum(-(y - OY - a), y - OY - b), .003))
for a, b in ((-.126, -.104), (-.090, -.080)):
    m = esculpir(faixa(a, b, .0035), (.14, 1.13, -.11), (.36, 1.21, .11), .0052, 110, BRANCO, grupo='braco_l', peso='lSh'); por(m); por(m.espelho('braco_r', 'rSh'))


# ---------- shorts e pernas ----------
def shorts(x, y, z, folga=0.0):
    a = np.interp(y, [.66, .74, .82, .88], [.215, .214, .203, .192]); b = np.interp(y, [.66, .74, .82, .88], [.165, .172, .165, .155])
    d = (np.sqrt((x / a) ** 2 + ((z + .004) / b) ** 2) - 1) * np.minimum(a, b)
    d = corte(d, np.maximum(y - .87, .69 - y), .03)
    vaos = 1e3
    for s in (-1, 1):
        r = np.sqrt((x - s * np.interp(y, [.49, .74], [.113, .102])) ** 2 + (z / 1.08) ** 2); rr = np.interp(y, [.49, .60, .76], [.107, .1045, .108])
        ang = np.arctan2(x - s * .11, z)
        p = r - rr + .0040 * np.sin(ang * 5 + s) * suave(-y, -.66, -.50)
        d = uniao(d, corte(p, np.maximum(y - .78, .495 - y), .006), .022)
        vaos = np.minimum(vaos, np.maximum(r - (rr - .014), y - .545))
    return corte(d - folga, -vaos, .004)


def pesoShorts(v):
    k = suave(-v[:, 1], -.80, -.665); r = suave(-v[:, 0], -.022, .022)
    return {'hips': 1 - k, 'rHip': k * r, 'lHip': k * (1 - r)}


por(esculpir(shorts, (-.27, .47, -.22), (.27, .90, .22), .0072, 1000, SHORTS, grupo='tronco', peso=pesoShorts))
m = esculpir(lambda x, y, z: corte(shorts(x, y, z, .0035), np.maximum(np.abs(z + .006) - .017, .12 - x), .003), (.12, .48, -.04), (.27, .88, .04), .0055, 70, CAMISA, grupo='tronco', peso=pesoShorts)
por(m); por(m.espelho())


def perna(x, y, z):
    x = x - PX
    d = capsula(x, y, z, (0, .64, 0), (0, JY, 0), .069, .056)
    d = uniao(d, elipsoide(x, y, z, (0, .400, .012), (.050, .046, .052)), .02)
    d = uniao(d, capsula(x, y, z, (0, JY, 0), (0, .17, -.004), .054, .043), .02)
    return uniao(d, elipsoide(x, y, z, (.002, .285, -.016), (.050, .085, .049)), .03)


def pesoPerna(l):
    def w(v):
        k = suave(-v[:, 1], -(JY + .05), -(JY - .05)); return {l + 'Hip': 1 - k, l + 'Knee': k}
    return w


m = esculpir(perna, (.02, .13, -.10), (.19, .66, .10), .0075, 460, PELE, 'pele', 'perna_l', pesoPerna('l')); por(m); por(m.espelho('perna_r', pesoPerna('r')))


def meia(x, y, z, folga=0.0):
    x = x - PX; r = np.sqrt(x * x + (z + .006) ** 2); rr = np.interp(y, [.05, .12, .22], [.047, .0475, .0555])
    d = r - rr + .0016 * np.cos(y * 520) * suave(y, .165, .172)                            # punho canelado
    return corte(d - folga, np.maximum(y - .222, .05 - y), .007)


m = esculpir(meia, (.03, .04, -.08), (.18, .24, .08), .0052, 260, BRANCO, grupo='perna_l', peso='lKnee'); por(m); por(m.espelho('perna_r', 'rKnee'))
m = esculpir(lambda x, y, z: corte(meia(x, y, z, .003), np.abs(y - .150) - .0075, .003), (.03, .13, -.08), (.18, .17, .08), .0048, 90, CAMISA, grupo='perna_l', peso='lKnee'); por(m); por(m.espelho('perna_r', 'rKnee'))


# ---------- tênis ----------
def pegada(x, z, folga=0.0):
    a = np.clip((z + .040) / .150, 0, 1)
    return np.sqrt((x - .004 * a) ** 2 + (z - (-.040 + .150 * a)) ** 2) - (.060 + .015 * suave(a)) - folga


def chapa(x, y, z, y0, y1, folga, r=.006):
    d = np.maximum(pegada(x, z, folga), np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2)
    return corte(pegada(x, z, folga), np.abs(y - (y0 + y1) / 2) - (y1 - y0) / 2, r)


def cabedal(x, y, z, folga=0.0):
    x = x - PX; z = z - .012
    d = capsula(x, y * 1.02, z, (0, .052, -.042), (.003, .038, .100), .061, .056)
    d = uniao(d, capsula(x, y, z, (0, .060, -.034), (0, .108, -.026), .056, .054), .025)
    d = uniao(d, capsula(x, y, z, (0, .085, .020), (0, .126, .006), .036, .026), .02)       # língua
    d = corte(d, y - .128, .012)
    boca = np.maximum(np.sqrt(x * x + (z + .018) ** 2) - .043, .100 - y)
    return corte(corte(d - folga, -boca, .006), .020 - y, .004)


lz = lambda f: (lambda x, y, z: f(x - PX, y, z - .012))
CINZA = cor(0xdfe4ec)
for campo, tr, c in (
        (lz(lambda x, y, z: chapa(x, y, z, .001, .016, .006)), 110, cor(0x2b3346)),
        (lz(lambda x, y, z: chapa(x, y - .012 * suave(z, .06, .17), z, .014, .040, .004, .010)), 200, BRANCO),
        (cabedal, 560, BRANCO),
        (lambda x, y, z: corte(cabedal(x, y, z, .0035), np.maximum(z + .062 + (y - .06) * .5, y - .106), .004), 110, CAMISA),
        (lambda x, y, z: corte(cabedal(x, y, z, .0032), np.maximum(np.abs(z - .035 + (y - .06) * .75) - .0125, np.maximum(y - .083, .036 - np.abs(x - PX))), .003), 90, CAMISA),
        (lambda x, y, z: corte(cabedal(x, y, z, .0030), np.maximum(.118 - z - (y - .04) * .2, y - .064), .004), 100, CINZA)):
    m = esculpir(campo, (.01, -.01, -.13), (.20, .15, .21), .0058, tr, c, grupo='perna_l', peso='lKnee'); por(m); por(m.espelho('perna_r', 'rKnee'))
for yl, zl in ((.104, .050), (.094, .068), (.084, .087)):                                  # cadarço
    m = esculpir(lambda x, y, z: mecha(x, y, z, [(PX - .030, yl - .014, zl - .004), (PX, yl + .002, zl + .004), (PX + .030, yl - .014, zl - .004)], lambda u: .0062, 5), (.06, .055, .02), (.15, .125, .12), .0038, 44, CAMISA, grupo='perna_l', peso='lKnee'); por(m); por(m.espelho('perna_r', 'rKnee'))


# ---------- cabeça ----------
def raioCabeca(t):
    return np.cos(-math.pi / 2 + t * math.pi) * .255 + np.where((t > 0) & (t < 1), np.exp(-((t - .36) / .16) ** 2) * .015 - np.exp(-((t - .78) / .22) ** 2) * .005, 0)


U, V = 30, 20                                                                              # mesma superfície do vinylHeadGeo: o rosto do jogo encaixa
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
por(esculpir(lambda x, y, z: capsula(x, y - C, z, (0, -.05, -.004), (0, .07, -.004), .070, .068), (-.09, 1.26, -.09), (.09, 1.44, .09), .009, 90, PELE, 'pele', 'cabeca', 'head'))


def orelha(x, y, z):
    x, y = x - .262, y - C - .272; z = z + .008
    c, s = math.cos(.38), math.sin(.38); x, z = x * c - z * s, x * s + z * c                 # abre para a frente
    d = elipsoide(x, y, z, (0, 0, 0), (.026, .058, .046))
    return uniao(corte(d, -elipsoide(x, y, z, (.024, .004, .006), (.020, .036, .027)), .010), elipsoide(x, y, z, (.012, -.008, .020), (.011, .014, .009)), .008)


m = esculpir(orelha, (.21, 1.55, -.08), (.32, 1.71, .07), .0052, 200, lambda x, y, z: mistura(PELE, PELE * [1.02, .76, .70], np.exp(-(((y - C - .275) / .035) ** 2 + ((z - .004) / .03) ** 2)) * .7), 'pele', 'cabeca', 'head'); por(m); por(m.espelho())

# ---------- cabelo ----------
CC = np.array([0, .28, 0]); RC = (.270, .247, .247)
crista = np.array([.035, .235, -.085]); crista /= np.linalg.norm(crista)                   # redemoinho no alto, atrás
e1 = np.cross(crista, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(crista, e1)


def fluxo(x, y, z):
    """Gomos de cabelo que saem do redemoinho: devolve o relevo (0 no sulco, 1 no gomo) e o ângulo até o redemoinho."""
    r = np.sqrt(x * x + (y - .28) ** 2 + z * z) + 1e-9
    q = [x / r, (y - .28) / r, z / r]
    al = np.arccos(np.clip(sum(q[i] * crista[i] for i in range(3)), -1, 1))
    ps = np.arctan2(sum(q[i] * e2[i] for i in range(3)), sum(q[i] * e1[i] for i in range(3)))
    ps = ps + .75 * al + .10 * np.sin(ps * 3 + 1) + .07 * np.sin(al * 5)
    g = np.abs(np.sin(ps * 5.5)) ** .62; h = np.abs(np.sin(ps * 11 + al * 1.5)) ** .8
    return .80 * g + .20 * h, al


def linhaCabelo(ph):
    ap = np.abs(ph)
    return (.300 - .030 * np.exp(-((ap - .56) / .24) ** 2) + .205 * np.exp(-((ap - 1.36) / .28) ** 2) + .400 * suave(ap, 1.45, 2.45)) * math.pi


topo = [([[-.17, .455, -.05], [-.05, .545, .01], [.09, .540, .03], [.215, .450, -.005]], .046), ([[-.15, .475, .03], [-.02, .560, .09], [.11, .532, .11], [.215, .440, .06]], .045), ([[-.12, .470, .09], [.03, .535, .155], [.15, .492, .160], [.222, .405, .10]], .040)]
franja = [([[-.115, .478, .125], [-.170, .444, .176], [-.200, .385, .176]], .030), ([[-.065, .496, .150], [-.098, .452, .208], [-.082, .396, .226]], .034), ([[-.005, .506, .160], [.012, .456, .220], [.052, .396, .230]], .037),
          ([[.055, .500, .150], [.102, .455, .208], [.158, .398, .200]], .035), ([[.115, .480, .125], [.180, .436, .165], [.222, .372, .135]], .030)]


def cabelo(x, y, z):
    y = y - C
    g, al = fluxo(x, y, z)
    r = np.sqrt(x * x + (y - .28) ** 2 + z * z) + 1e-9
    th = np.arccos(np.clip((y - .28) / r, -1, 1)); ph = np.arctan2(x, z); ap = np.abs(ph)
    nuca = suave(ap, 1.2, 2.2)
    esp = .021 + .018 * g * suave(al, .10, .55) + .010 * nuca * np.exp(-((th - 1.5) / .5) ** 2) - .006 * np.exp(-((ap - 1.36) / .3) ** 2)
    lim = linhaCabelo(ph) + .115 * (g - .45) * suave(ap, 1.0, 1.7) + .03 * (g - .5)
    d = corte(elipsoide(x, y, z, CC, RC) - esp, (th - lim) * r, .024)
    f = None
    for pts, ra in topo:
        e = mecha(x, y, z, pts, lambda u: .014 + (ra - .014) * math.sin(u * math.pi * .92)); f = e if f is None else uniao(f, e, .010)
    for pts, ra in franja:
        f = uniao(f, mecha(x, y, z, pts, lambda u: ra + (.007 - ra) * u ** 1.5), .009)
    d = uniao(d, f, .014)
    return uniao(d, mecha(x, y, z, [(.03, .520, -.10), (.045, .560, -.125), (.085, .580, -.135)], lambda u: .022 * (1 - u) + .004, 5), .018)   # topete do redemoinho


def corCabelo(x, y, z):
    g, _ = fluxo(x, y - C, z)
    return mistura(mistura(CABELO * .60, CABELO * 1.10, g), CABELO * [1.35, 1.32, 1.25], .45 * suave(y - C, .40, .56) * g)


dentroCabeca = lambda v: elipsoide(v[:, 0], v[:, 1] - C, v[:, 2], CC, (.262, .243, .240)) > -.004
por(esculpir(cabelo, (-.36, 1.36, -.36), (.36, 2.00, .33), .0088, 3600, corCabelo, 'cabelo', 'cabeca', 'head', manter=dentroCabeca))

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

esq = esqueleto(JUNTAS)
objeto('leonardo', pecas, esq)
print('TRIS', sum(p.tris for p in pecas), 'VERTS', sum(len(p.v) for p in pecas), {m: sum(p.tris for p in pecas if p.mat == m) for m in ('pele', 'tecido', 'cabelo')})
if argumento('--previa') != 'so':
    exportar('leonardo.glb')
if argumento('--imagem'):
    previa(argumento('--imagem'), [(20, 8), (90, 5), (180, 12), (215, 20)], escala=2.15, alvo=(0, 1.0, 0))
