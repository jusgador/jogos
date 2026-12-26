"""Enfeites usados nas raquetes e nas taças."""
from comum import *


def folhinha(p, d, comp, larg, c, mat='brilho'):
    """Folha achatada presa em p, na direção d (louros e coqueiro)."""
    p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); w = np.cross(d, [0, 0, 1.0]); v, f, n = [], [], 5
    for lado in (1, -1):
        b = len(v)
        for i in range(n):
            s = i / (n - 1); k = larg * math.sin(math.pi * min(1, s * .9 + .08)) ** .8; o = p + d * comp * s
            v += [o + [0, 0, lado * .0035], o + w * k, o - w * k]
            if i:
                q = b + 3 * i; g = [(q - 3, q, q + 1, q - 2), (q - 3, q - 1, q + 2, q)]; f += g if lado > 0 else [t[::-1] for t in g]
    v = np.array(v); m = lisa(v, f); m = m if m[0][2] > 0 else -m; f = f if lisa(v, f)[0][2] > 0 else [t[::-1] for t in f]
    return Peca(v, f, m, c, mat)


def estrela(cx, cy, R, n, esp, c, mat, z=0.0, k=.45):
    v, f = [], []; m = 2 * n
    for lado in (1, -1):
        b = len(v); v.append((cx, cy, z + lado * esp)); v += [(cx + math.sin(i / m * 2 * math.pi) * (R if i % 2 == 0 else R * k), cy + math.cos(i / m * 2 * math.pi) * (R if i % 2 == 0 else R * k), z + lado * esp * .15) for i in range(m)]
        f += [(b, b + 1 + (i + 1) % m, b + 1 + i) if lado > 0 else (b, b + 1 + i, b + 1 + (i + 1) % m) for i in range(m)]
    v = np.array(v, float); n_ = lisa(v, f); return Peca(v, f, n_, c, mat)
