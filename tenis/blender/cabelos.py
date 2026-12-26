"""Penteados e acessórios de cabeça, em coordenadas da cabeça (origem na base do pescoço)."""
from comum import *

CC, RC = np.array([0, .28, 0]), (.270, .247, .247)


def polar(x, y, z):
    r = np.sqrt(x * x + (y - .28) ** 2 + z * z) + 1e-9
    return r, np.arccos(np.clip((y - .28) / r, -1, 1)), np.arctan2(x, z)


def redemoinho(dir_):
    c = np.array(dir_, float); c /= np.linalg.norm(c); e1 = np.cross(c, [0, 0, 1.0]); e1 /= np.linalg.norm(e1)
    return c, e1, np.cross(c, e1)


ATRAS, TOPO = redemoinho((.035, .235, -.085)), redemoinho((.0, .24, .03))


def fluxo(x, y, z, eixo=ATRAS, gomos=5.5, giro=.75):
    """Gomos de cabelo que saem do redemoinho: relevo (0 no sulco, 1 no gomo) e o ângulo até ele."""
    c, e1, e2 = eixo; r = np.sqrt(x * x + (y - .28) ** 2 + z * z) + 1e-9
    q = [x / r, (y - .28) / r, z / r]; p = lambda v: sum(q[i] * v[i] for i in range(3))
    al = np.arccos(np.clip(p(c), -1, 1)); ps = np.arctan2(p(e2), p(e1))
    ps = ps + giro * al + .10 * np.sin(ps * 3 + 1) + .07 * np.sin(al * 5)
    return .80 * np.abs(np.sin(ps * gomos)) ** .62 + .20 * np.abs(np.sin(ps * gomos * 2 + al * 1.5)) ** .8, al


def linhaH(ph, frente=.300, nuca=.400):
    ap = np.abs(ph)
    return (frente - .030 * np.exp(-((ap - .56) / .24) ** 2) + .205 * np.exp(-((ap - 1.36) / .28) ** 2) + nuca * suave(ap, 1.45, 2.45)) * math.pi


def linhaF(ph, centro=0.0, risca=.16):
    ap = np.abs(ph)
    return (.305 - .035 * np.exp(-((ph - centro) / risca) ** 2) + .42 * suave(ap, .85, 2.15)) * math.pi


def mechas(x, y, z, lista, k=.010, ponta=None):
    """lista de (pontos, raio); ponta=None: fuso; senão afina do raio até `ponta`."""
    f = None
    for pts, ra in lista:
        fn = (lambda u, ra=ra: .014 + (ra - .014) * math.sin(u * math.pi * .92)) if ponta is None else (lambda u, ra=ra: ra + (ponta - ra) * u ** 1.5)
        e = mecha(x, y, z, pts, fn); f = e if f is None else uniao(f, e, k)
    return f


def sim(pts):
    return [[(-a, b, c) for a, b, c in pts], pts]


def cabelos(F, C):
    est, H = F['estilo'], cor(F['cabelo']); out = []
    J = lambda f: (lambda x, y, z: f(x, y - C, z))
    fora = lambda v: elipsoide(v[:, 0], v[:, 1] - C, v[:, 2], CC, (.262, .243, .240)) > -.004

    def por(campo, tris, c, mn=(-.37, -.02, -.37), mx=(.37, .66, .34), voxel=.0088, mat='cabelo', manter=fora):
        cc = (lambda x, y, z: c(x, y - C, z)) if callable(c) else c
        out.append(esculpir(J(campo), (mn[0], mn[1] + C, mn[2]), (mx[0], mx[1] + C, mx[2]), voxel, tris, cc, mat, 'cabeca', 'head', manter=manter))

    def tom(g, x, y, z, base=None):
        b = H if base is None else base
        return mistura(mistura(b * .60, b * 1.10, g), b * [1.35, 1.32, 1.25], .45 * suave(y, .40, .56) * g)

    def casco(x, y, z, lim, esp=.021, rel=.018, eixo=ATRAS, gomos=5.5, giro=.75, pontas=.115, nuca=.010):
        g, al = fluxo(x, y, z, eixo, gomos, giro); r, th, ph = polar(x, y, z); ap = np.abs(ph)
        e = esp + rel * g * suave(al, .10, .55) + nuca * suave(ap, 1.2, 2.2) * np.exp(-((th - 1.5) / .5) ** 2) - .006 * np.exp(-((ap - 1.36) / .3) ** 2)
        L = lim(ph) + pontas * (g - .45) * suave(ap, 1.0, 1.7) + .03 * (g - .5)
        return corte(elipsoide(x, y, z, CC, RC) - e, (th - L) * r, .024)

    corFluxo = lambda eixo=ATRAS, gomos=5.5, giro=.75: (lambda x, y, z: tom(fluxo(x, y, z, eixo, gomos, giro)[0], x, y, z))
    sulco = lambda x, z, n: np.abs(np.sin(np.arctan2(x, z) * n)) ** .6

    if est == 'onda':
        topo = [([[-.17, .455, -.05], [-.05, .545, .01], [.09, .540, .03], [.215, .450, -.005]], .046), ([[-.15, .475, .03], [-.02, .560, .09], [.11, .532, .11], [.215, .440, .06]], .045), ([[-.12, .470, .09], [.03, .535, .155], [.15, .492, .160], [.222, .405, .10]], .040)]
        franja = [([[-.115, .478, .125], [-.170, .444, .176], [-.200, .385, .176]], .030), ([[-.065, .496, .150], [-.098, .452, .208], [-.082, .396, .226]], .034), ([[-.005, .506, .160], [.012, .456, .220], [.052, .396, .230]], .037), ([[.055, .500, .150], [.102, .455, .208], [.158, .398, .200]], .035), ([[.115, .480, .125], [.180, .436, .165], [.222, .372, .135]], .030)]
        por(lambda x, y, z: uniao(uniao(casco(x, y, z, linhaH), uniao(mechas(x, y, z, topo), mechas(x, y, z, franja, .009, .007), .010), .014),
                                  mecha(x, y, z, [(.03, .520, -.10), (.045, .560, -.125), (.085, .580, -.135)], lambda u: .022 * (1 - u) + .004, 5), .018), 3600, corFluxo())

    elif est == 'grisalho':
        ondas = [([[-.135, .448, .165], [-.035, .482, .212], [.090, .484, .205], [.195, .438, .135], [.240, .378, .035]], .042), ([[-.145, .475, .115], [-.025, .537, .165], [.105, .534, .145], [.212, .467, .065], [.246, .388, -.025]], .046),
                 ([[-.135, .498, .035], [0, .566, .075], [.132, .545, .045], [.226, .462, -.035]], .046), ([[-.12, .492, -.045], [.01, .553, -.025], [.138, .518, -.055], [.222, .435, -.105]], .042), ([[-.145, .460, .115], [-.208, .428, .075], [-.244, .375, -.01]], .030)]
        cinza = cor(0x9a9ea6)

        def c(x, y, z):
            g = fluxo(x, y, z, ATRAS, 6.5)[0]; ap = np.abs(np.arctan2(x, z)); b = tom(g, x, y, z)
            t = np.exp(-((ap - 1.42) / .48) ** 2) * suave(-y, -.42, -.30) + .16 * np.exp(-((ap - .95) / .3) ** 2) * suave(-y, -.44, -.36) + .30 * suave(ap, 1.9, 2.6) * suave(-y, -.30, -.18)
            return mistura(b, cinza * (.72 + .36 * g[..., None]), np.clip(t, 0, .92))
        por(lambda x, y, z: uniao(casco(x, y, z, lambda p: linhaH(p, .292, .385), .018, .013, gomos=6.5, pontas=.07), mechas(x, y, z, ondas), .012), 3300, c)
        # barba e bigode grisalhos, com vão para a boca
        fio = lambda x, y, z: .0045 * np.abs(np.sin(np.arctan2(x, z) * 16 + y * 22)) ** .7
        arco = [(-.238, .285, .035), (-.215, .180, .125), (-.115, .098, .190), (0, .074, .208), (.115, .098, .190), (.215, .180, .125), (.238, .285, .035)]

        def barba(x, y, z):
            d = uniao(mecha(x, y, z, arco, lambda u: .024 + .034 * math.sin(u * math.pi), 14), elipsoide(x, y, z, (0, .108, .150), (.140, .076, .094)), .03)
            return corte(d - fio(x, y, z), -elipsoide(x, y, z, (0, .183, .285), (.066, .023, .056)), .010)
        cb = lambda a: (lambda x, y, z: mistura(cor(a) * .74, cor(a) * 1.12, np.abs(np.sin(np.arctan2(x, z) * 16 + y * 22)) ** .7))
        por(barba, 1300, cb(0x82868e), (-.29, -.01, -.02), (.29, .33, .29), .0075)
        por(lambda x, y, z: uniao(mecha(x, y, z, [(-.004, .216, .246), (-.062, .212, .238), (-.122, .172, .198)], lambda u: .021 - .012 * u, 7), mecha(x, y, z, [(.004, .216, .246), (.062, .212, .238), (.122, .172, .198)], lambda u: .021 - .012 * u, 7), .006) - fio(x, y, z) * .5, 360, cb(0x9aa0a8), (-.16, .13, .15), (.16, .25, .29), .0055, manter=None)
        # armação dos óculos (as lentes são do jogo)
        def oculos(x, y, z):
            ax = np.abs(x); u, w = math.cos(.12), math.sin(.12); px, pz = ax - .094, z - .258; a, b = px * u - pz * w, px * w + pz * u
            d = np.sqrt((np.sqrt(a * a + (y - .298) ** 2) - .064) ** 2 + b * b) - .0078
            d = np.minimum(d, mecha(ax, y, z, [(.156, .305, .250), (.240, .308, .212), (.272, .302, .08), (.268, .288, -.02)], lambda t: .0066, 9))
            return np.minimum(d, mecha(ax, y, z, [(-.01, .322, .266), (.012, .320, .265), (.034, .312, .260)], lambda t: .0066, 4))
        por(oculos, 900, cor(0x22252e), (-.29, .21, -.04), (.29, .38, .29), .0046, 'brilho', None)

    elif est == 'princesa':
        lados = [q for a, r in (([(.010, .518, .120), (.115, .487, .184), (.210, .420, .147), (.252, .345, .045)], .054), ([(.195, .448, .015), (.262, .265, .005), (.262, .095, -.030), (.300, -.025, -.045), (.262, -.150, -.055)], .060)) for q in [(s, r) for s in sim(a)]]
        tras = [([(bx * .85, .42, -.185 + abs(bx) * .26), (bx * 1.05, .22, -.245 + abs(bx) * .26), (bx * 1.15, .04, -.262 + abs(bx) * .26), (bx * 1.5, -.12 + abs(bx) * .14, -.290 + abs(bx) * .26), (bx * 1.22, -.20 + abs(bx) * .14, -.255 + abs(bx) * .26)], .078) for bx in (-.21, -.105, 0, .105, .21)]

        def f(x, y, z):
            d = casco(x, y, z, linhaF, .024, .010, TOPO, 7, .0, .0, 0)
            m = None
            for i, (pts, ra) in enumerate(tras):
                e = mecha(x, y, z, pts, lambda u: ra * (.86 + .14 * math.cos(u * 6)) * (1 - .55 * u ** 5), 12); m = e if m is None else uniao(m, e, .012)
            for i, (pts, ra) in enumerate(lados):
                m = uniao(m, mecha(x, y, z, pts, lambda u: ra * (.55 + .45 * math.sin(min(u * 1.25, 1) * math.pi * .62)) * (1 - .5 * u ** 5), 12), .010)
            return uniao(d, m, .016) - .0065 * sulco(x, z + .03, 11) * suave(-y, -.44, -.30)
        por(f, 4300, lambda x, y, z: tom(np.where(y > .42, fluxo(x, y, z, TOPO, 7, 0)[0], sulco(x, z + .03, 11)), x, y, z) * (1 + .22 * suave(-y, -.10, .18))[..., None], (-.38, -.28, -.40), (.38, .62, .32), .0100)
        ouro = cor(0xffd24c)

        def arco(a, e=1.165, sobe=0.0):                                                          # tiara apoiada no cabelo, inclinada para a frente
            b = math.radians(43); d = np.array([math.sin(a), math.cos(a) * math.cos(b), math.cos(a) * math.sin(b)])
            return CC + d * np.array(RC) * e + np.array([0, sobe, sobe * .25])

        def tiara(x, y, z):
            d = mecha(x, y, z, [arco(math.radians(k)) for k in range(-72, 73, 18)], lambda u: .0125, 17)
            for g, h, r in ((-27, .048, .015), (-13, .062, .016), (0, .092, .021), (13, .062, .016), (27, .048, .015)):
                p, q = arco(math.radians(g)), arco(math.radians(g), sobe=h)
                d = uniao(d, capsula(x, y, z, p, q, r, .005), .008); d = np.minimum(d, np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) - r * .5)
            return d
        por(tiara, 760, ouro, (-.34, .30, -.02), (.34, .64, .30), .0056, 'metal', None)
        g = arco(0, 1.225, .030)
        por(lambda x, y, z: elipsoide(x, y, z, g, (.016, .021, .013)), 90, cor(0xff3c9a), g - .03, g + .03, .0045, 'brilho', None)

    elif est == 'chanel':
        lados = [(s, .070) for s in sim([(.215, .430, .050), (.268, .280, .035), (.276, .130, .010), (.262, .040, .012)])]
        tras = [([(bx * .9, .40, -.185 + abs(bx) * .26), (bx * 1.08, .20, -.245 + abs(bx) * .26), (bx * 1.16, .05, -.245 + abs(bx) * .26), (bx * 1.05, .00, -.205 + abs(bx) * .22)], .078) for bx in (-.19, -.095, 0, .095, .19)]
        franja = [([[.10, .490, .11], [-.02, .487, .195], [-.13, .425, .205], [-.20, .360, .165]], .040), ([[.12, .488, .11], [.17, .440, .165], [.225, .370, .130]], .034)]

        def f(x, y, z):
            m = None
            for pts, ra in tras + lados:
                e = mecha(x, y, z, pts, lambda u: ra * (.80 + .20 * math.sin(u * math.pi)), 10); m = e if m is None else uniao(m, e, .016)
            d = uniao(casco(x, y, z, lambda p: linhaF(p, .35, .18), .024, .008, TOPO, 7, 0, 0, 0), m, .018)
            return uniao(d, mechas(x, y, z, franja, .010), .012) - .0055 * sulco(x, z + .03, 12) * suave(-y, -.44, -.32)
        por(f, 3500, lambda x, y, z: mistura(tom(np.where(y > .42, fluxo(x, y, z, TOPO, 7, 0)[0], sulco(x, z + .03, 12)), x, y, z), cor(0xe2e4e8), .85 * np.exp(-((x - .115) / .022) ** 2) * suave(y, .36, .46)), (-.38, -.10, -.37), (.38, .60, .30), .0095)
        V = cor(F['viseira'])
        viseira = lambda x, y, z: tira(x, y, z, .432, .14, .016, .046)
        por(viseira, 620, V, (-.32, .36, -.31), (.32, .52, .31), .0068, 'tecido', None)
        por(lambda x, y, z: aba(x, y, z + .040, .428, .14), 420, V * .92, (-.28, .34, .06), (.28, .47, .42), .0062, 'tecido', None)

    elif est in ('curto', 'topete', 'crespo'):
        fr = dict(curto=.300, topete=.302, crespo=.298)[est]
        if est == 'curto':
            L = [([[-.16, .452, .02], [-.155, .497, .12], [-.120, .478, .190]], .034), ([[-.09, .490, .01], [-.07, .532, .13], [-.05, .500, .206]], .038), ([[0, .505, 0], [.015, .546, .13], [.035, .505, .210]], .040), ([[.08, .490, .01], [.10, .528, .125], [.118, .486, .196]], .036), ([[.15, .452, .02], [.168, .490, .11], [.178, .448, .165]], .032),
                 ([[-.13, .490, -.10], [-.10, .540, -.02], [-.12, .525, .07]], .038), ([[-.02, .515, -.11], [0, .562, -.02], [-.01, .550, .08]], .042), ([[.11, .490, -.10], [.11, .540, -.02], [.09, .530, .07]], .038)]
            extra = lambda x, y, z: mechas(x, y, z, L, .009, .010)
        elif est == 'topete':
            L = [([[-.11, .462, .06], [-.105, .530, .125], [-.075, .566, .180]], .036), ([[-.04, .478, .05], [-.02, .564, .125], [0, .606, .185]], .042), ([[.04, .478, .05], [.055, .557, .120], [.080, .588, .172]], .038), ([[.11, .460, .06], [.125, .524, .115], [.145, .552, .150]], .032), ([[-.10, .485, -.06], [-.04, .553, .01], [-.01, .575, .08]], .040), ([[.09, .485, -.06], [.06, .553, .01], [.06, .568, .08]], .040)]
            extra = lambda x, y, z: mechas(x, y, z, L, .009, .010)
        else:
            r = np.random.default_rng(4); P = []
            for i in range(120):                                                                 # cachinhos miúdos espalhados na calota
                th = math.acos(1 - (i + .5) / 120 * .93); ph = i * 2.39996; d = np.array([math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph)])
                if th < linhaH(np.array(math.atan2(d[0], d[2])), .285, .36) - .10:
                    P.append((CC + d * np.array(RC) * 1.045 + r.normal(0, .004, 3), r.uniform(.034, .042)))

            def extra(x, y, z):
                e = None
                for p, ra in P:
                    q = perto(x, y, z, p - ra, p + ra, lambda x, y, z: np.sqrt((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2) - ra); e = q if e is None else uniao(e, q, .006)
                return e

        def c(x, y, z):
            ap = np.abs(np.arctan2(x, z)); g = fluxo(x, y, z, ATRAS, 7.5)[0]; b = tom(g, x, y, z)
            return mistura(b, cor(F['pele']) * .62, .50 * suave(ap, .9, 1.35) * suave(-y, -.36, -.18))           # degradê nas laterais
        por(lambda x, y, z: uniao(casco(x, y, z, lambda p: linhaH(p, fr, .36), .014, .007, gomos=7.5, pontas=.03, nuca=.002), extra(x, y, z), .008), 3600 if est == 'crespo' else 3000, c)

    elif est in ('faixaLongo', 'faixaCurto'):
        longo = est == 'faixaLongo'
        topo = [([[-.15, .430, .165], [-.135, .530, .05], [-.17, .480, -.10]], .046), ([[-.05, .450, .195], [-.02, .566, .06], [-.05, .525, -.12]], .050), ([[.05, .450, .195], [.07, .562, .06], [.08, .520, -.12]], .048), ([[.15, .430, .165], [.155, .528, .05], [.18, .475, -.10]], .044)]
        nuca = [([(bx * .92, .36, -.185 + abs(bx) * .34), (bx * 1.08, .21, -.255 + abs(bx) * .34), (bx * 1.25, .075, -.285 + abs(bx) * .30)], .050) for bx in (-.225, -.135, -.045, .045, .135, .225)] if longo else []

        def f(x, y, z):
            d = uniao(casco(x, y, z, lambda p: linhaH(p, .300, .42 if longo else .40), .020, .016, gomos=6, pontas=.12 if longo else .08), mechas(x, y, z, topo), .012)
            return uniao(d, mechas(x, y, z, nuca, .008, .008), .012) if longo else d
        por(f, 3500, corFluxo(ATRAS, 6), (-.38, -.02, -.38), (.38, .64, .32))
        B = cor(F['faixaCabeca'])

        faixa = lambda x, y, z: tira(x, y, z, .440, .13, .013, .042)
        por(faixa, 640, B, (-.33, .34, -.32), (.33, .50, .32), .0070, 'tecido', None)
        nx = lambda s: [(0, .468, -.250), (s * .050, .345, -.312), (s * .092, .240, -.310)]
        por(lambda x, y, z: uniao(elipsoide(x, y, z, (0, .470, -.252), (.034, .028, .024)), np.minimum(mecha(x, y, z, nx(1), lambda u: .015 + .007 * u, 7), mecha(x, y, z, nx(-1), lambda u: .015 + .007 * u, 7)), .012), 360, B * .93, (-.14, .19, -.35), (.14, .49, -.25), .0062, 'tecido', None)

    elif est == 'cachos':
        r = np.random.default_rng(11); P = []
        for i in range(150):
            th = math.acos(1 - (i + .5) / 150 * 1.42); ph = i * 2.39996; d = np.array([math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph)])
            a = math.atan2(d[0], d[2]); lim = float(linhaH(np.array(a), .300, .44)) + (.10 if abs(a) > 1 else -.05)
            if th < lim:
                e = 1.16 + .10 * (abs(a) > 1.1) + .05 * math.sin(i * 1.7); P.append((CC + d * np.array(RC) * e, r.uniform(.050, .066), r.uniform(0, 6)))

        def f(x, y, z):
            e = casco(x, y, z, lambda p: linhaH(p, .305, .42), .030, 0, nuca=.02, pontas=0)
            for p, ra, k in P:                                                                  # cada cacho é uma bolinha com sulco em espiral
                def cacho(x, y, z):
                    dx, dy, dz = x - p[0], y - p[1], z - p[2]
                    return np.sqrt(dx * dx + dy * dy + dz * dz) - ra + .007 * np.sin(np.arctan2(dx, dz + 1e-6) + dy * 95 + k)
                e = uniao(e, perto(x, y, z, p - ra, p + ra, cacho), .007)
            return e
        por(f, 4600, lambda x, y, z: mistura(H * .72, H * [1.35, 1.30, 1.22], suave(elipsoide(x, y, z, CC, RC), .035, .085)), (-.42, .02, -.42), (.42, .70, .36), .0095)

    elif est == 'bone':
        por(lambda x, y, z: casco(x, y, z, lambda p: linhaH(p, .20, .34), .014, .008, gomos=8, pontas=.02, nuca=.002), 1500, corFluxo(ATRAS, 8))
        B = cor(F['camisa']) * 1.15

        def copa(x, y, z):
            h = y - .400 + z * .16; d = elipsoide(x, y, z, (0, .335, -.006), (.300, .262, .285)); g = np.abs(np.sin(np.arctan2(x, z) * 3)) ** .25
            return corte(d + .004 * (1 - g), -h, .008)
        por(copa, 900, B, (-.33, .30, -.33), (.33, .64, .32), .0085, 'tecido', None)
        por(lambda x, y, z: aba(x, y, z, .418, .16), 420, B * .85, (-.30, .30, .10), (.30, .47, .48), .0062, 'tecido', None)
        ouro = cor(0xffd23a)
        por(lambda x, y, z: np.minimum(elipsoide(x, y, z, (0, .470, .262), (.040, .026, .012)), elipsoide(x, y, z, (0, .600, -.006), (.020, .012, .020))), 220, ouro, (-.06, .43, -.04), (.06, .62, .29), .0055, 'metal', None)
    return out


def tira(x, y, z, alt, incl, frente, lados):
    """Faixa em volta da cabeça: rente à testa e por cima do cabelo dos lados e atrás."""
    ap = np.abs(np.arctan2(x, z)); o = frente + (lados - frente) * suave(ap, .55, 1.25)
    return corte(np.abs(elipsoide(x, y, z, CC, RC) - o) - .0095, np.abs(y - alt + z * incl) - .027, .006)


def aba(x, y, z, alt, incl):
    """Aba curva de boné e viseira."""
    planta = np.maximum(np.sqrt((x / 1.02) ** 2 + ((z - .165) / 1.12) ** 2) - .235, .275 - np.sqrt((x / 1.05) ** 2 + (z / .97) ** 2))
    alto = np.abs(y - alt + .012 + z * incl - .02 + 1.1 * x * x + .10 * np.maximum(z - .25, 0)) - .0065
    return corte(planta, alto, .005)
