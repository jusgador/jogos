"""Estúdio de fotos: renderiza peças no Cycles com fundo transparente (raquetes, taças e retratos do menu)."""
from comum import *

MATERIAIS = {                                      # rugosidade, metal, verniz, pele translúcida, luz própria
    'pele': (.62, 0, .05, .12, 0), 'cabelo': (.48, 0, .08, 0, 0), 'tecido': (.85, 0, 0, 0, 0), 'brilho': (.12, 0, 1, 0, 0), 'aro': (.22, 0, 1, 0, 0),
    'metal': (.17, 1, 0, 0, 0), 'luz': (.4, 0, 0, 0, 2.6), 'pedra': (.25, 0, .6, 0, 0), 'gema': (.03, 0, 1, 0, .25), 'fosco': (.9, 0, 0, 0, 0)}


def estudio(px, escala, alvo, frente=(.32, .12, 1.0), ceu=.55, sol=2.6, amostras=48):
    """Monta câmera e luzes; `frente` é a direção de onde a câmera olha, nos eixos do jogo."""
    for nome, (ru, me, ve, su, em) in MATERIAIS.items():
        m = bpy.data.materials.get(nome)
        if m is None:
            continue
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); I = b.inputs
        I['Roughness'].default_value, I['Metallic'].default_value, I['Coat Weight'].default_value = ru, me, ve; I['Coat Roughness'].default_value = .08
        if su:
            I['Subsurface Weight'].default_value = su; I['Subsurface Radius'].default_value = (.05, .02, .012)
        if em:
            a = next(x for x in m.node_tree.nodes if x.type == 'VERTEX_COLOR'); m.node_tree.links.new(a.outputs['Color'], I['Emission Color']); I['Emission Strength'].default_value = em
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x = r.resolution_y = px; s.view_settings.view_transform = 'Standard'
    s.cycles.samples = amostras; s.cycles.use_denoising = True
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices:
            d.use = d.type == 'OPTIX'
        s.cycles.device = 'GPU' if any(d.use for d in p.devices) else 'CPU'
    except Exception:
        s.cycles.device = 'CPU'
    w = bpy.data.worlds.new('estudio'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(x for x in nt.nodes if x.type == 'BACKGROUND')
    tc, sep, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -1; nt.links.new(sep.outputs['Z'], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bg.inputs[0])
    e = ramp.color_ramp.elements; e[0].position, e[0].color = .30, (.10, .12, .20, 1); e[1].position, e[1].color = .85, (.85, .93, 1, 1); k = e.new(.52); k.color = (.42, .50, .66, 1); bg.inputs[1].default_value = ceu

    def area(pos, tam, forca, c):
        l = bpy.data.lights.new('a', 'AREA'); l.size = tam * escala; l.energy = forca * escala * escala; l.color = c; o = bpy.data.objects.new('a', l); s.collection.objects.link(o)
        A = Vector((alvo[0], -alvo[2], alvo[1])); d = Vector((pos[0], -pos[2], pos[1])).normalized(); o.location = A + d * 2.4 * escala; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    area((-1.1, 1.2, 1.3), 1.2, 62 * sol / 2.6, (1, .95, .87)); area((1.5, .5, .9), .8, 24 * sol / 2.6, (.75, .86, 1)); area((.4, 1.0, -1.5), 1.0, 52 * sol / 2.6, (1, 1, 1))
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = escala; cd.clip_start = .001; c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c
    d = Vector((frente[0], -frente[2], frente[1])).normalized(); c.location = Vector((alvo[0], -alvo[2], alvo[1])) + d * 4 * escala; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def foto(px):
    """Renderiza a cena e devolve os pixels (linhas de baixo para cima)."""
    import tempfile
    s = bpy.context.scene; f = os.path.join(tempfile.gettempdir(), f'foto_{os.getpid()}.png'); s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = f
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); b = np.empty(px * px * 4, 'f4'); im.pixels.foreach_get(b); bpy.data.images.remove(im); os.remove(f); return b.reshape(px, px, 4)


def gravar(quadros, colunas, arquivo, qualidade=86):
    """Junta as fotos numa folha só (da esquerda para a direita, de cima para baixo) em WebP."""
    n = len(quadros); L = (n + colunas - 1) // colunas; px = quadros[0].shape[0]; T = np.zeros((L * px, colunas * px, 4), 'f4')
    for i, q in enumerate(quadros):
        l, c = L - 1 - i // colunas, i % colunas; T[l * px:(l + 1) * px, c * px:(c + 1) * px] = q
    im = bpy.data.images.new('folha', T.shape[1], T.shape[0], alpha=True); im.pixels.foreach_set(T.ravel())
    cam = os.path.join(SAIDA, arquivo)
    im.filepath_raw = cam; im.file_format = 'WEBP'; im.save(quality=qualidade); print('IMG', arquivo, T.shape[1], 'x', T.shape[0], round(os.path.getsize(cam) / 1024), 'KB')


def limpar():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
