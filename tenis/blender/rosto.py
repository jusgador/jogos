"""Rosto para os retratos: as mesmas peças e medidas do buildFace3D do jogo, com um sorriso."""
from comum import *


def rosto(F, C):
    fem, barba = F.get('fem', False), F['estilo'] == 'grisalho'; out = []
    PELE = cor(F['pele']); SOBR = cor(F['cabelo']) * (.62 if F['cabelo'] > 0x900000 else .85)

    def gira(x, z, a):
        c, s = math.cos(a), math.sin(a); return x * c - z * s, x * s + z * c

    def por(f, o, r, tris, c, mat, v=.003):
        out.append(esculpir(lambda x, y, z: f(x - o[0], y - C - o[1], z - o[2]), (o[0] - r, C + o[1] - r, o[2] - r), (o[0] + r, C + o[1] + r, o[2] + r), v, tris, c, mat, 'cabeca'))
    k = (.84, .72) if fem else (1.04, .86); por(lambda x, y, z: elipsoide(x, y, z, (0, 0, 0), (.032 * k[0], .032 * k[1], .0275)), (0, .252, .244), .045, 300, PELE * [1.0, .84, .80], 'pele')
    for s in (-1, 1):
        o = (s * .092, .298, .228); g = s * .22; e = 1.10 if fem else 1.0

        def olho(x, y, z):
            x, z = gira(x, z, g); return capsula(x / e, y / e, z / .65, (0, -.011, 0), (0, .011, 0), .025) * .65
        por(olho, o, .055, 500, cor(0x1c1614), 'brilho')
        for (px, py, pz), ra in (((-.009, .015, .0165), .0098), ((.010, -.012, .0155), .0050)):              # brilhos do olhar
            qx, qz = px * math.cos(g) + pz * math.sin(g), -px * math.sin(g) + pz * math.cos(g); por(lambda x, y, z: elipsoide(x, y, z, (0, 0, 0), (ra, ra, ra * .6)), (o[0] + qx, o[1] + py, o[2] + qz), ra * 1.6, 90, np.ones(3) * .75, 'luz', ra / 4)
        if fem:                                                                                             # cílios
            for a, b in (((.022, .020), (.043, .036)), ((.014, .030), (.028, .050))):
                por(lambda x, y, z: capsula(*[q for q in (x, y, z)], (s * a[0], a[1], .002), (s * b[0], b[1], -.004), .0052, .0016), o, .062, 90, cor(0x1c1614), 'brilho', .0028)
        t = 1.25 if not fem else .85

        def sobrancelha(x, y, z):
            x, z = gira(x, z, g); return mecha(x, y, z, [(-.038, -.005, -.005), (0, .009, .006), (.038, -.005, -.005)], lambda u: (.0075 + .0045 * math.sin(u * math.pi)) * t, 9)
        por(sobrancelha, (s * .094, .370, .224), .060, 300, SOBR, 'cabelo')
    by, bz = (.180, .243) if barba else (.184, .230); L = .030 if barba else .046
    por(lambda x, y, z: mecha(x, y, z, [(-L, .012, -.012), (-L * .5, -.004, 0), (0, -.009, .004), (L * .5, -.004, 0), (L, .012, -.012)], lambda u: .0052 + .0024 * math.sin(u * math.pi), 13), (0, by, bz), .062, 360, cor(0x7a2c28), 'tecido')
    return out
