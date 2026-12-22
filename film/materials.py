"""All materials. Anything that must dissolve for the translucent view goes through see_through()."""
from lib import *
M = {}; XRAY = []   # XRAY: (mix node, strength) switched per frame by animate.py
FINISH = {'cream': ((.91, .845, .755), .27), 'graphite': ((.050, .050, .054), .30), 'green': ((.022, .060, .042), .27)}

class N:
    """Tiny node-graph writer."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s('OutputMaterial'); M[name] = s.m
    def __call__(s, typ, **k):
        n = s.t.nodes.new('ShaderNode' + typ)
        for a, v in k.items():
            if a.startswith('_'): continue
            if hasattr(n, a) and a not in n.inputs: setattr(n, a, v)
        return n
    def set(s, n, **k):
        for a, v in k.items():
            i = n.inputs[a.replace('_', ' ')] if a.replace('_', ' ') in n.inputs else n.inputs[int(a[1:])]
            s.put(i, v)
        return n
    def put(s, i, v):
        if hasattr(v, 'is_output'): s.t.links.new(v, i)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and i.type == 'RGBA': i.default_value = (*v, 1)
        else: i.default_value = v
    def bsdf(s, col, rough=.5, metal=0., **k):
        b = s('BsdfPrincipled'); s.put(b.inputs['Base Color'], col); s.put(b.inputs['Roughness'], rough); s.put(b.inputs['Metallic'], metal)
        for a, v in k.items(): s.put(b.inputs[a.replace('_', ' ')], v)
        return b
    def end(s, sh, vol=None):
        s.t.links.new(sh.outputs[0], s.out.inputs[0])
        if vol: s.t.links.new(vol.outputs[0], s.out.inputs[1])
        return s.m
    def coord(s, kind='Object', scale=(1, 1, 1), rot=(0, 0, 0)):
        c = s('TexCoord'); m = s('Mapping'); s.t.links.new(c.outputs[kind], m.inputs[0]); m.inputs['Scale'].default_value = scale; m.inputs['Rotation'].default_value = rot; return m.outputs[0]
    def noise(s, vec, scale, detail=2., rough=.5, dist=0.):
        n = s('TexNoise'); s.put(n.inputs['Vector'], vec); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist; return n.outputs[0]
    def ramp(s, f, stops, kind='LINEAR'):
        r = s('ValToRGB'); r.color_ramp.interpolation = kind; s.put(r.inputs[0], f); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if isinstance(c, (tuple, list)) else (c, c, c, 1)
        return r.outputs[0]
    def math(s, op, a, b=0., c=0., clampit=False):
        m = s('Math'); m.operation = op; m.use_clamp = clampit; s.put(m.inputs[0], a); s.put(m.inputs[1], b); s.put(m.inputs[2], c); return m.outputs[0]
    def mix(s, f, a, b, kind='MIX'):
        m = s('MixRGB'); m.blend_type = kind; s.put(m.inputs[0], f); s.put(m.inputs[1], a); s.put(m.inputs[2], b); return m.outputs[0]
    def bump(s, h, strength=.1, dist=.001, normal=None):
        b = s('Bump'); s.put(b.inputs['Height'], h); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
        if normal: s.put(b.inputs['Normal'], normal)
        return b.outputs[0]
    def shmix(s, f, a, b):
        m = s('MixShader'); s.put(m.inputs[0], f); s.t.links.new(a.outputs[0], m.inputs[1]); s.t.links.new(b.outputs[0], m.inputs[2]); return m
    def see_through(s, sh, tint=(.55, .75, .9), glow=.05):
        """Mix towards a thin, edge-lit shell. Factor 0 is folded away by Cycles, so it costs nothing when unused."""
        lw = s('LayerWeight'); lw.inputs[0].default_value = .22; tr = s('BsdfTransparent'); em = s('Emission'); em.inputs[0].default_value = (*tint, 1); em.inputs[1].default_value = glow
        gl = s.shmix(s.math('POWER', lw.outputs['Facing'], 2.2), tr, em); m = s('MixShader'); m.inputs[0].default_value = 0.; s.t.links.new(sh.outputs[0], m.inputs[1]); s.t.links.new(gl.outputs[0], m.inputs[2]); XRAY.append((s.m.name, m.name)); m.label = 'XRAY'; return m
    def clear_shadow(s, sh, tint=(1, 1, 1)):
        """Glass that lets light through without caustics: shadow and diffuse rays see tinted transparency."""
        lp = s('LightPath'); tr = s('BsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
        return s.shmix(s.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), sh, tr)

def emit(name, col, k):
    n = N(name); e = n('Emission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k; return n.end(e)

def build():
    M.clear(); XRAY.clear()
    # --- enamel: orange peel about 1.5 mm across, clear coat, faint wipe marks and dust
    n = N('enamel'); co = n.coord(); peel = n.noise(co, 620, 1.5, .4); wav = n.noise(co, 9, 2)
    smear = n.noise(co, 7, 4, .6, .4); dust = n.ramp(n.noise(co, 1500, 0), [(.735, 0.), (.76, 1.)])
    ro = n.math('ADD', n.math('MULTIPLY', smear, .07), .34); rgh = n.math('ADD', ro, n.math('MULTIPLY', dust, .25))
    rgb = n('RGB'); rgb.name = 'FINISH'; rgb.outputs[0].default_value = (*FINISH['cream'][0], 1)
    col = n.mix(n.math('MULTIPLY', dust, .05), rgb.outputs[0], (.5, .45, .4)); col = n.mix(n.math('MULTIPLY', wav, .02), col, (.3, .24, .18))
    nr = n.bump(peel, .055, .0006); b = n.bsdf(col, rgh, 0, Normal=nr, Coat_Weight=.9, Coat_Roughness=n.math('ADD', n.math('MULTIPLY', smear, .06), .045), Coat_IOR=1.5, Specular_IOR_Level=.5)
    b.inputs['Coat Normal'].default_value = (0, 0, 0); n.put(b.inputs['Coat Normal'], n.bump(peel, .035, .0006)); n.end(n.see_through(b))
    # --- metals; grain runs along the given axis
    def brushed(name, col, ro, axis, an=.7, amt=.10):
        n = N(name); sc = [900, 900, 900]; sc['xyz'.index(axis)] = 6; g = n.noise(n.coord(scale=sc), 1, 3, .7)
        tg = n('Tangent'); tg.direction_type = 'RADIAL'; tg.axis = axis.upper()
        cc = n.mix(n.math('MULTIPLY', g, .28), col, tuple(c * .55 for c in col))
        b = n.bsdf(cc, n.math('ADD', n.math('MULTIPLY', g, amt * 2), ro - amt), 1., Anisotropic=an, Normal=n.bump(g, .05, .0002)); n.t.links.new(tg.outputs[0], b.inputs['Tangent']); return n.end(b)
    brushed('bronze_z', (.56, .335, .165), .30, 'z'); brushed('bronze_x', (.56, .335, .165), .30, 'x')
    brushed('steel_x', (.66, .66, .67), .28, 'x'); brushed('steel_z', (.66, .66, .67), .28, 'z')
    n = N('copper'); c = n.noise(n.coord(), 45, 4); n.end(n.bsdf(n.mix(c, (.86, .40, .22), (.58, .23, .11)), n.math('ADD', n.math('MULTIPLY', c, .22), .14), 1.))
    n = N('alu'); n.end(n.bsdf((.78, .79, .80), .34, 1.))
    n = N('chrome'); n.end(n.bsdf((.82, .83, .84), .10, 1.))
    n = N('galv'); c = n('TexVoronoi'); n.put(c.inputs[0], n.coord()); c.inputs['Scale'].default_value = 55; n.end(n.see_through(n.bsdf(n.mix(c.outputs['Color'], (.40, .41, .42), (.52, .53, .54)), .42, .9)))
    n = N('frosted_alu'); co = n.coord(); f = n.ramp(n.noise(co, 60, 6, .7), [(.40, 0.), (.62, 1.)]); fz = n.noise(co, 1400, 3, .8)
    n.end(n.shmix(f, n.bsdf((.70, .71, .72), .3, 1.), n.bsdf((.86, .92, .96), .75, 0, Normal=n.bump(fz, .8, .0012), Subsurface_Weight=.0)))
    # --- plastics, rubber, foam
    n = N('liner'); co = n.coord(); n.end(n.see_through(n.bsdf((.83, .85, .85), n.math('ADD', n.math('MULTIPLY', n.noise(co, 14, 3), .12), .30), 0, Subsurface_Weight=.12, Subsurface_Radius=(1, .9, .8), Subsurface_Scale=.004, Normal=n.bump(n.noise(co, 420, 1), .03, .0005)), glow=.03))
    n = N('white'); n.end(n.bsdf((.80, .82, .82), .38))
    n = N('gasket'); n.end(n.bsdf((.34, .335, .325), .72, 0, Normal=n.bump(n.noise(n.coord(), 700, 2), .1, .0004)))
    n = N('rubber'); n.end(n.bsdf((.022, .021, .020), .62))
    n = N('black_satin'); n.end(n.bsdf((.012, .0115, .011), n.math('ADD', n.math('MULTIPLY', n.noise(n.coord(), 30, 4), .15), .26), 0, Normal=n.bump(n.noise(n.coord(), 900, 1), .05, .0004)))
    n = N('niche'); n.end(n.bsdf((.030, .028, .026), .33, .6))
    n = N('foam'); co = n.coord(); f = n.noise(co, 120, 5, .7); n.end(n.see_through(n.bsdf(n.mix(f, (.80, .62, .33), (.62, .44, .20)), .9, 0, Normal=n.bump(f, .7, .003)), (.9, .7, .4), .02))
    n = N('paint_black'); co = n.coord(); n.end(n.bsdf((.010, .010, .011), .34, 0, Coat_Weight=.3, Coat_Roughness=.2, Normal=n.bump(n.noise(co, 180, 2), .12, .0008)))
    n = N('coil_paint'); n.end(n.bsdf((.16, .155, .15), .32, .7))
    n = N('grey_plastic'); n.end(n.bsdf((.11, .115, .12), .5))
    for k, c in dict(red=(.42, .02, .015), blue=(.02, .07, .32), yellow=(.55, .36, .02), brown=(.10, .045, .02)).items(): n = N('wire_' + k); n.end(n.bsdf(c, .42))
    # --- glass
    def glass(name, col, ro=0., ior=1.5, tint=(1, 1, 1), smudge=0.):
        n = N(name); r = ro
        if smudge: r = n.math('MULTIPLY', n.ramp(n.noise(n.coord(), 11, 5, .65, .8), [(.52, 0.), (.78, 1.)]), smudge)
        b = n('BsdfGlass'); b.inputs['IOR'].default_value = ior; n.put(b.inputs['Color'], col); n.put(b.inputs['Roughness'], r); return n.end(n.clear_shadow(b, tint))
    glass('glass', (.985, .995, .99), 0, 1.5, (.97, .985, .98), .10); glass('shelf_glass', (.90, .975, .945), 0, 1.5, (.90, .95, .93), .09)
    glass('poly', (.965, .985, .99), .05, 1.35, (.90, .93, .94)); glass('water', (1, 1, 1), 0, 1.333, (.96, .98, .98)); glass('ice', (.96, .985, 1), .06, 1.31, (.9, .95, .98), .22)
    glass('brine', (.93, .72, .36), 0, 1.34, (.9, .7, .4)); glass('juice', (.42, .012, .018), 0, 1.34, (.35, .02, .02)); glass('amber', (.90, .46, .09), 0, 1.35, (.8, .45, .12))
    n = N('display_glass'); n.end(n.bsdf((.004, .004, .0045), .045, 0, Coat_Weight=1., Coat_Roughness=.02))
    n = N('frost'); co = n.coord(); n.end(n.bsdf((.84, .91, .95), .7, 0, Normal=n.bump(n.noise(co, 900, 4, .8), .8, .0012)))
    # --- light
    emit('ui', (.86, .93, 1.), 3.2); emit('ui_dim', (.86, .93, 1.), .35); emit('led', (.90, .955, 1.), 0.); emit('niche_led', (.9, .95, 1.), 0.); emit('crack', (.90, .955, 1.), 0.)
    n = N('stream'); e = n('Emission'); e.name = 'STREAM'; e.inputs[0].default_value = (.42, .74, 1., 1); at = n('Attribute'); at.attribute_name = 'flow'
    ph = n('Value'); ph.name = 'PHASE'; w = n.math('FRACT', n.math('SUBTRACT', at.outputs['Fac'], ph.outputs[0])); w = n.math('POWER', w, 2.6); st = n('Value'); st.name = 'STR'; st.outputs[0].default_value = 0
    tr = n('BsdfTransparent'); n.t.links.new(st.outputs[0], e.inputs[1]); vis = n('Value'); vis.name = 'VIS'; vis.outputs[0].default_value = 0; n.end(n.shmix(n.math('MULTIPLY', w, vis.outputs[0]), tr, e))
    # --- studio
    n = N('floor'); co = n.coord(); a = n.noise(co, 2.2, 6, .62, .4); f = n.noise(co, 38, 5, .7)
    ro = n.math('ADD', n.math('ADD', n.math('MULTIPLY', a, .22), n.math('MULTIPLY', f, .10)), .055); n.end(n.bsdf(n.mix(a, (.034, .026, .021), (.056, .044, .036)), ro, 0, Specular_IOR_Level=.62, Normal=n.bump(n.math('ADD', n.math('MULTIPLY', f, .3), a), .10, .004)))
    n = N('wall'); co = n.coord(); a = n.noise(co, 1.6, 7, .65); n.end(n.bsdf(n.mix(a, (.026, .018, .013), (.040, .028, .020)), .85, 0, Normal=n.bump(n.noise(co, 14, 8, .75), .35, .01)))
    return M

def finish(name):
    c, _ = FINISH[name]; M['enamel'].node_tree.nodes['FINISH'].outputs[0].default_value = (*c, 1)

def xray(k):
    for a, b in XRAY: bpy.data.materials[a].node_tree.nodes[b].inputs[0].default_value = k
