"""Ferramentas de cenário: lotes de quadriláteros, tubos, sólidos de revolução, relevo, árvores e luz gravada."""
from comum import *

SOL = np.array([14, 32, 10.0]); SOL /= np.linalg.norm(SOL)                                   # o mesmo sol do jogo


class Lote:
    """Quadriláteros soltos (faces planas, sem vértice compartilhado)."""
    def __init__(s):
        s.v, s.c, s.t = [], [], []                                                          # cantos, cor e UV (None = sem textura)

    def quad(s, a, b, c, d, cor_, nu=1, nv=1, uv=None):
        a, b, c, d = [np.array(p, float) for p in (a, b, c, d)]
        for i in range(nu):
            for j in range(nv):
                p = lambda u, w: (a * (1 - u) + b * u) * (1 - w) + (d * (1 - u) + c * u) * w
                s.v.append([p(i / nu, j / nv), p((i + 1) / nu, j / nv), p((i + 1) / nu, (j + 1) / nv), p(i / nu, (j + 1) / nv)]); s.c.append(cor_)
                s.t.append(uv)

    def caixa(s, mn, mx, cor_, passo=None, faces='xXyYzZ', m=None):
        """Caixa alinhada; `passo` divide as faces longas para a sombra gravada ter resolução; `m` transforma os cantos."""
        x0, y0, z0 = mn; x1, y1, z1 = mx
        n = lambda t: max(1, int(round(abs(t) / passo))) if passo else 1
        F = {'x': ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), n(z1 - z0), n(y1 - y0)), 'X': ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), n(z1 - z0), n(y1 - y0)),
             'y': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), n(x1 - x0), n(z1 - z0)), 'Y': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), n(x1 - x0), n(z1 - z0)),
             'z': ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), n(x1 - x0), n(y1 - y0)), 'Z': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), n(x1 - x0), n(y1 - y0))}
        for k in faces:
            a, b, c, d, u, v = F[k]
            if m is not None:
                a, b, c, d = [m(np.array(p, float)) for p in (a, b, c, d)]
            s.quad(a, b, c, d, cor_, u, v)

    def barra(s, a, b, larg, alt, cor_):
        """Barra de seção retangular entre dois pontos."""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); w = (b - a) / L
        u = np.cross([0, 1, 0], w); u = np.array([1.0, 0, 0]) if np.linalg.norm(u) < 1e-3 else u / np.linalg.norm(u); t = np.cross(w, u)
        s.caixa((-larg / 2, -alt / 2, 0), (larg / 2, alt / 2, L), cor_, m=lambda p: a + u * p[0] + t * p[1] + w * p[2])

    def cilindro(s, c, r0, r1, y0, y1, cor_, lados=10, nv=1, topo=True):
        P = lambda i, r, y: (c[0] + math.sin(i / lados * 2 * math.pi) * r, y, c[1] + math.cos(i / lados * 2 * math.pi) * r)
        for i in range(lados):
            s.quad(P(i, r0, y0), P(i + 1, r0, y0), P(i + 1, r1, y1), P(i, r1, y1), cor_, 1, nv)
            if topo:
                s.quad(P(i, r1, y1), P(i + 1, r1, y1), (c[0], y1, c[1]), (c[0], y1, c[1]), cor_)

    def espelho(s, eixo):
        """Acrescenta a cópia espelhada em x (0) ou z (2)."""
        for q, c in list(zip(s.v, s.c)):
            r = [p.copy() for p in q][::-1]
            for p in r:
                p[eixo] *= -1
            s.v.append(r); s.c.append(c); s.t.append(None)

    def junta(s, o):
        s.v += o.v; s.c += o.c; s.t += o.t; return s

    def peca(s, mat):
        v = np.array(s.v).reshape(-1, 3); n = np.cross(v[1::4] - v[0::4], v[3::4] - v[0::4]); n2 = np.cross(v[2::4] - v[1::4], v[3::4] - v[1::4])
        n = np.where(np.linalg.norm(n, axis=1, keepdims=True) > 1e-9, n, n2); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        f = [(k, k + 1, k + 2) if np.allclose(v[k + 2], v[k + 3]) else (k, k + 1, k + 2, k + 3) for k in range(0, len(v), 4)]
        c = np.array([np.broadcast_to(k, (4, 3)) for k in s.c]).reshape(-1, 3)                 # cor por face ou por canto
        q = Peca(v, f, np.repeat(n, 4, 0), c, mat)
        if len(s.t) == len(s.v) and any(t is not None for t in s.t):
            q.uv = np.array([((0, 0),) * 4 if t is None else t for t in s.t], float).reshape(-1, 2)
        return q



def tubo(pts, raio, lados, c, n=None, mat='estadio', fecha=False):
    """Tubo liso por uma curva; `raio` e `c` podem variar com u (0 a 1)."""
    P = curva(pts, n) if n else np.array(pts, float); N = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    r0 = np.array([1.0, 0, 0]) if abs(T[0][0]) < .9 else np.array([0, 0, 1.0]); v, nn, cc = [], [], []
    for i in range(N):
        a = r0 - T[i] * (r0 @ T[i]); a /= np.linalg.norm(a); b = np.cross(T[i], a); r0 = a; u = i / (N - 1)
        for k in range(lados):
            t = k / lados * 2 * math.pi; d = a * math.cos(t) + b * math.sin(t); v.append(P[i] + d * (raio(u) if callable(raio) else raio)); nn.append(d); cc.append(c(u) if callable(c) else c)
    f = [(i * lados + k, i * lados + (k + 1) % lados, (i + 1) * lados + (k + 1) % lados, (i + 1) * lados + k) for i in range(N - 1) for k in range(lados)]
    if fecha:
        f += [tuple(range(lados))[::-1], tuple((N - 1) * lados + k for k in range(lados))]
    return Peca(np.array(v), f, np.array(nn), np.array(cc), mat)


def revolucao(perfil, segs, centro=(0, 0, 0), mat='estadio', lobos=0, amp=0.0):
    """Sólido de revolução: perfil = [(raio, y, cor)]; `lobos` ondula o contorno."""
    v, c, L = [], [], len(perfil)
    for r, y, k in perfil:
        for i in range(segs):
            a = i / segs * 2 * math.pi; q = r * (1 + amp * math.cos(a * lobos)); v.append((centro[0] + math.sin(a) * q, centro[1] + y, centro[2] + math.cos(a) * q)); c.append(k)
    f = [(j * segs + i, j * segs + (i + 1) % segs, (j + 1) * segs + (i + 1) % segs, (j + 1) * segs + i) for j in range(L - 1) for i in range(segs)]
    v = np.array(v); return Peca(v, f, lisa(v, f), np.array(c), mat)


def relevo(xs, zs, h, c, mat='estadio'):
    """Terreno: h(x, z) dá a altura e c(x, y, z, ny) a cor."""
    X, Z = np.meshgrid(xs, zs, indexing='ij'); Y = h(X, Z); e = .5
    n = np.stack([h(X - e, Z) - h(X + e, Z), np.full(X.shape, 2 * e), h(X, Z - e) - h(X, Z + e)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    I = lambda i, j: i * len(zs) + j
    f = [(I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)) for i in range(len(xs) - 1) for j in range(len(zs) - 1)]
    return Peca(np.stack([X, Y, Z], -1).reshape(-1, 3), f, n.reshape(-1, 3), c(X, Y, Z, n[..., 1]).reshape(-1, 3), mat)


def mover(p, d, k=1.0, giro=0.0):
    """Cópia deslocada, escalada e girada em torno de y."""
    c, s = math.cos(giro), math.sin(giro); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    q = Peca(p.v * k @ R.T + np.array(d, float), p.f, p.n @ R.T, p.c, p.mat); q.uv = getattr(p, 'uv', None); return q


def iluminar(pecas, alcance=3.0, raios=18, sombra=.70, amb=.58, extra=(), chao=None):
    """Sombra ambiente e sol gravados na cor dos vértices."""
    E = list(pecas) + list(extra)
    if chao is not None:
        E.append(Peca([(-400, chao, 400), (400, chao, 400), (400, chao, -400), (-400, chao, -400)], [(0, 1, 2, 3)], [(0, 1, 0)] * 4, np.ones(3)))
    bvh = arvore(E); sol = Vector(SOL); frio = np.array([.88, .95, 1.10])
    for p in pecas:
        ao = oclusao(p.v, p.n, bvh, alcance, raios, .03)
        s = np.array([1.0 if (n @ SOL) <= 0 or bvh.ray_cast(Vector(a + n * .05), sol, 120)[0] is None else 0.0 for a, n in zip(p.v, p.n)])
        p.c = p.c * (1 - amb * (1 - ao))[:, None] * np.where(s[:, None] > 0, 1.0, sombra * frio)


def copa(claro=0x5fb04e, escuro=0x1f6b37, tris=130, semente=0, mat='estadio'):
    """Copa de árvore arredondada, com centro na origem e raio perto de 1."""
    r = np.random.default_rng(semente); b = [((0, 0, 0), (1, .88, 1))]
    for k in range(4):
        a = k * 1.7 + r.uniform(0, 1); b.append(((math.cos(a) * .55, r.uniform(-.3, .25), math.sin(a) * .55), (r.uniform(.5, .68),) * 3))

    def f(x, y, z):
        d = None
        for c, e in b:
            q = elipsoide(x, y, z, c, e); d = q if d is None else uniao(d, q, .14)
        return d
    return esculpir(f, (-1.5, -1.2, -1.5), (1.5, 1.2, 1.5), .10, tris, lambda x, y, z: mistura(cor(escuro), cor(claro), suave(y, -.8, .8)), mat)
