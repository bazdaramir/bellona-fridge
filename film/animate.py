"""One state function drives everything: apply(state) poses parts, lights and camera; run(clip) bakes it and renders."""
from lib import *
import lib, materials, light
from materials import M
from interior import S1, S2, S3
OPEN = math.radians(125); FINAL = 22.
LOOKS = ['front', 'tq', 'side', 'open', 'macro', 'handle', 'hinge', 'display', 'explode', 'end']
# exploded layout: distance along the depth axis, front to back, in the order the parts really stack
EX = {'xL': (-.16, -1.72, 0), 'xR': (.16, -1.72, 0), 'xU': (0, -1.42, 0), 'xD': (0, -1.42, 0), 'shelf1': (0, -.98, 0), 'shelf2': (0, -.98, 0), 'shelf3': (0, -.98, 0), 'crisper': (0, -1.06, 0), 'duct': (0, -.60, 0), 'liner': (0, -.18, 0), 'freezer': (0, -.18, 0), 'foam': (0, .42, 0), 'evap': (0, .86, 0), 'fan': (0, .86, 0), 'comp': (0, 1.06, 0), 'shell': (0, 1.80, 0), 'coil': (0, 2.14, 0), 'base': (0, .42, 0)}
ORDER = ['xL', 'xR', 'xU', 'xD', 'crisper', 'shelf1', 'shelf2', 'shelf3', 'duct', 'coil', 'shell', 'comp', 'evap', 'fan', 'liner', 'freezer', 'foam', 'base']
FMT = {'desktop': (1920, 1080), 'mobile': (900, 1600)}
BASE = dict(yaw=0., dL=0., dR=0., dU=0., dD=0., ex=0., fmt='desktop', xray=0., fan=0., inside=0., fz=0., key=1., edge=.8, rim=1., wall=1., cardT=1., cardF=0., disp=1., niche=1., crack=0., stream=0., phase=0., mist=0., dens=0., ice=-1, slide=1., num=1, cam=None)

def heavy(t):
    """A heavy door: the seal lets go, it gathers speed, coasts, and settles without a bounce."""
    t = clamp(t); a = t ** 2.2 / (t ** 2.2 + .55 * (1 - t) ** 1.9 + 1e-9); return a
def exvec(k, fmt):
    v = Vector(EX[k]); return Vector((v.x * 1.0, v.y * .74, v.y * .56)) if fmt == 'mobile' else v
def exk(k, e):
    """Stagger: outer layers leave first, and come home last."""
    i = ORDER.index(k) / (len(ORDER) - 1) * .32; t = clamp((e - i) / .68); return t * t * t * (t * (6 * t - 15) + 10)

def prepare():
    sc = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); sc.collection.objects.link(o); sc.camera = o; o.rotation_mode = 'QUATERNION'; c.dof.use_dof = True; c.sensor_width = 36; c.clip_start = .02; c.dof.aperture_blades = 9; sc.render.fps = 24
    streams('streamA', None, 'desktop'); streams('streamXd', 1, 'desktop'); streams('streamXm', 1, 'mobile'); apply(dict(BASE, cam=cam_front('desktop')))

def streams(name, ex, fmt):
    """Tubes along the real loop: coil fins, fan, duct, vents, shelves, down the door side, back under the crispers."""
    V, F, A = [], [], []; off = lambda k: exvec(k, fmt) if ex else Vector(); r = random.Random(5)
    for i in range(26):
        u = r.uniform(-1, 1); q = r.uniform(-1, 1); z = r.choice((1.006, 1.246, 1.486, 1.661)); zs = {1.006: 1.00, 1.246: 1.215, 1.486: 1.44, 1.661: 1.70}[z] + q * .016
        P = [Vector((u * .24, .205, .50)) + off('evap'), Vector((u * .22, .205 + q * .02, .62)) + off('evap'), Vector((u * .10, .21, .755)) + off('evap'), Vector((u * .045, .232, .835 + q * .04)) + off('fan'), Vector((u * .06, .300, .93)) + off('foam') * .6 + off('fan') * .4, Vector((u * .08, .305, z - .05)) + off('foam'), Vector((u * .075, .255, z)) + off('duct'), Vector((u * .20, .12, zs)) + off('shelf2'), Vector((u * .33, -.08, zs - .004)) + off('shelf2'), Vector((u * .37, -.188 + q * .010, zs - .06)) + off('shelf2'), Vector((u * .37, -.200 + q * .012, lerp(zs, .86, .55))) + off('shelf2'), Vector((u * .36, -.195, .875)) + off('crisper')]
        P += [Vector((u * .35, -.215, .80)) + off('crisper'), Vector((u * .34, -.10, .79)) + off('crisper') * .6] if not ex else []
        pts = []; Q = [P[0], *P, P[-1]]
        for j in range(1, len(Q) - 2):
            for k in range(8): t = k / 8; a, b, c, d = Q[j - 1:j + 3]; pts.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        L = [0.]
        for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
        ph = r.random(); n0 = len(V); rad = r.uniform(.0011, .0022) * (1.7 if ex else 1); rep = L[-1] / (.85 if not ex else 1.3)
        for j, p in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized(); s = d.orthogonal().normalized(); w = d.cross(s); e = math.sin(PI * j / (len(pts) - 1)) ** .4 + .02
            for k in range(6): a = PI * k / 3; V.append(p + (s * math.cos(a) + w * math.sin(a)) * rad * e); A.append(L[j] / L[-1] * rep + ph)
        F += [(n0 + j * 6 + k, n0 + j * 6 + (k + 1) % 6, n0 + (j + 1) * 6 + (k + 1) % 6, n0 + (j + 1) * 6 + k) for j in range(len(pts) - 1) for k in range(6)]
    o = mesh(name, V, F, M['stream'], 'machine', wn=False); a = o.data.attributes.new('flow', 'FLOAT', 'POINT'); a.data.foreach_set('value', A); o.visible_shadow = False; o.hide_render = True

# ---------- cameras: dict(loc, at, lens, f, focus, shift) ----------
def cam_front(fmt):
    """The fixed camera of the working states: high enough to look into the open drawer, held level and shifted so every upright stays upright."""
    d = fmt == 'desktop'; z = 2.5; return dict(loc=(0, -7.9, z), at=(0, 0, z), lens=66 if d else 88, f=8, focus=(0, -.37, z), sx=0, sy=(.896 - z) / 4.113 if d else (.939 - z) / 3.085)
def set_cam(c):
    o = bpy.context.scene.camera; d = o.data; o.location = c['loc']; q = (Vector(c['at']) - Vector(c['loc'])).to_track_quat('-Z', 'Y')
    if o.rotation_quaternion.dot(q) < 0: q.negate()
    o.rotation_quaternion = q; d.lens = c['lens']; d.dof.aperture_fstop = c['f']; d.shift_x = c.get('sx', 0); d.shift_y = c.get('sy', 0); d.dof.focus_distance = (Vector(c.get('focus') or c['at']) - Vector(c['loc'])).length - (0 if c.get('focus') else .35)

def apply(s, frame=None):
    G = lib.GROUPS; K = []
    def rot(n, z=0., y=0.): G[n].rotation_euler = (0, y, z); K.append((G[n], 'rotation_euler'))
    rot('machine', math.radians(s['yaw'])); a, b = OPEN * s['dL'], OPEN * s['dR']; rot('doorL', -a); rot('doorR', b); rot('flap', (PI / 2) * smooth(s['dL'], 0, .13))
    for k in EX: G[k].location = Vector(G[k]['rest']) + exvec(k, s['fmt']) * exk(k, s['ex']); K.append((G[k], 'location'))
    for k, v, d in (('drawerU', 'dU', .345), ('drawerD', 'dD', .30)): G[k].location = Vector(G[k]['rest']) + Vector((0, -d * s[v], 0)); K.append((G[k], 'location'))
    rot('fanb', 0, s['fan']); rot('cfan', 0, s['fan'] * 1.4)
    if s['cam']: set_cam(s['cam']); c = bpy.context.scene.camera; K += [(c, 'location'), (c, 'rotation_quaternion'), (c.data, 'lens'), (c.data, 'shift_x'), (c.data, 'shift_y'), (c.data.dof, 'focus_distance')]
    if frame is not None:
        for o, p in K: o.keyframe_insert(p, frame=frame)
    ice(s['ice'], frame); levels(s)

ICE = None
def ice(i, frame):
    """Cube poses from the rigid-body solve; hidden in the chute until they drop."""
    global ICE
    if i < 0 and frame is None:
        for k in range(7): bpy.data.objects['drop%d' % k].hide_render = True
        return
    if i < 0: return
    ICE = ICE or json.load(open(os.path.join(ROOT, 'assets', 'ice.json')))['frames']; p = Vector((-.2425, -.326, 1.0866)) - Vector(lib.GROUPS['doorL']['pivot'])
    for k, c in enumerate(ICE[min(i, len(ICE) - 1)]):
        o = bpy.data.objects['drop%d' % k]; o.location = p + Vector(c[:3]); q = Quaternion(c[3:]);  q = -q if o.rotation_quaternion.dot(q) < 0 else q; o.rotation_quaternion = q
        if frame is not None: o.keyframe_insert('location', frame=frame); o.keyframe_insert('rotation_quaternion', frame=frame)

def levels(s):
    for o in bpy.data.objects:
        if o.name.startswith('ui_'): o.hide_render = not s['num']
    for k in range(7): bpy.data.objects['drop%d' % k].hide_render = s['ice'] < 1
    for n, z in (('edgeL', 1.25), ('edgeR', 1.25), ('cardT', 1.95)): light.LIGHTS[n][0].location.z = z + 2.9 * (1 - s['slide'])
    L = light.LIGHTS; E = lambda n, k: (setattr(L[n][0].data, 'energy', L[n][1] * k), setattr(L[n][0], 'hide_render', k < 1e-4))
    for n in ('in-1', 'in1', 'intop', 'spill'): E(n, s['inside'])
    E('infz', s['fz']); E('drawglow', s['fz']); E('inniche', s['niche']); E('dispglow', s['disp']); E('key', s['key']); E('cardT', s['cardT']); E('cardF', s['cardF']); E('edgeL', s['edge']); E('edgeR', s['edge']); E('rim', s['rim']); E('rim2', s['rim']); E('top', s['key']); E('wallglow', s['wall'])
    em = lambda n, k: setattr(M[n].node_tree.nodes['Emission'].inputs[1], 'default_value', k)
    [setattr(bpy.data.objects[n], 'hide_render', s['crack'] < .001) for n in ('crackv', 'crackh')]; em('led', 7 * max(s['inside'], s['fz'])); em('niche_led', 6 * s['niche']); em('ui', 3.2 * s['disp']); em('ui_dim', .35 * s['disp']); em('crack', 9 * s['crack'])
    nt = M['stream'].node_tree.nodes; nt['VIS'].outputs[0].default_value = .8; nt['STR'].outputs[0].default_value = 2.4 * s['stream']; nt['PHASE'].outputs[0].default_value = s['phase']
    on = s['stream'] > .002; x = s['ex'] > .3
    for n, v in (('streamA', on and not x), ('streamXd', on and x and s['fmt'] == 'desktop'), ('streamXm', on and x and s['fmt'] == 'mobile')): bpy.data.objects[n].hide_render = not v
    materials.xray(s['xray']); light.set_mist(s['mist'], s['dens'])

def world(p, yaw): a = math.radians(yaw); return Vector((p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]))

def look(n):
    s = dict(BASE); w = lambda *p: world(p, s['yaw']); asp = 16 / 9; full = dict(lens=70, f=8)
    if n == 'front': s.update(cam=cam_front('desktop'), cardT=0, cardF=1) 
    elif n == 'tq': s.update(yaw=FINAL, cam=dict(loc=(0, -7.7, 1.25), at=(0, 0, .92), **full))
    elif n == 'side': s.update(yaw=78, cam=dict(loc=(0, -7.7, 1.25), at=(0, 0, .92), **full))
    elif n == 'open': s.update(yaw=FINAL, dL=1, dR=1, inside=1.15, mist=88, dens=7, key=.35, cardT=.5, rim=.8, cam=dict(loc=(0, -7.7, 1.45), at=(0, -.1, .92), **full))
    elif n == 'macro': s.update(yaw=FINAL, dL=1, dR=1, inside=1); p = w(.085, -.05, S2 + .055); s['cam'] = dict(loc=tuple(p + w(-.02, -.62, .075)), at=tuple(p), lens=70, f=11, focus=tuple(p + w(0, -.04, 0)))
    elif n == 'handle': s.update(yaw=FINAL); p = w(.0, -.36, 1.02); s['cam'] = dict(loc=tuple(p + Vector((-.30, -1.05, .12))), at=tuple(p), lens=70, f=8, focus=tuple(p))
    elif n == 'hinge': s.update(yaw=FINAL, dL=.55, dR=.8, inside=1); p = w(.44, -.30, 1.76); s['cam'] = dict(loc=tuple(p + Vector((-.42, -.95, .22))), at=tuple(p), lens=70, f=8, focus=tuple(p))
    elif n == 'display': s.update(yaw=FINAL); p = w(-.2425, -.37, 1.34); s['cam'] = dict(loc=tuple(p + Vector((.10, -1.15, .06))), at=tuple(p), lens=70, f=8, focus=tuple(p))
    elif n == 'explode': s.update(yaw=58, ex=1, inside=1, fz=1, stream=1, dL=0, dR=0, key=1.2, cam=dict(loc=(0, -9.2, 2.35), at=(.06, 0, .90), lens=62, f=8))
    elif n == 'explodem': s.update(yaw=38, ex=1, inside=1, fz=1, stream=1, fmt='mobile', key=1.2, cam=dict(loc=(0, -9.6, 3.3), at=(.1, 0, .95), lens=78, f=8)); asp = 9 / 16
    elif n == 'end': s.update(yaw=FINAL, key=0, edge=.02, rim=.05, wall=.05, crack=1, disp=.0, niche=0, cam=dict(loc=(0, -7.7, 1.25), at=(0, 0, .92), **full))
    elif n == 'back': s.update(yaw=FINAL - 180, cam=dict(loc=(0, -7.7, 1.25), at=(0, 0, .92), **full))
    elif n == 'drawer': s.update(yaw=FINAL, dU=1, fz=1, cam=dict(loc=(.2, -2.6, 1.75), at=(.1, -.5, .72), **full))
    elif n == 'xray': s.update(xray=.93, fan=1, stream=1, cardT=0, cardF=1, cam=cam_front('desktop'))
    bpy.context.scene.frame_set(1); sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = (1600, 900) if asp > 1 else (900, 1600); apply(s); return asp

# ---------- the film ----------
def pchip(keys, t):
    """Monotone cubic through (t, vector) keys: smooth, never overshoots."""
    T = [k[0] for k in keys]; Y = [k[1] for k in keys]; n = len(T); t = clamp(t, T[0], T[-1]); i = max(0, min(n - 2, next((j for j in range(n - 1) if t <= T[j + 1]), n - 2))); o = []
    for d in range(len(Y[0])):
        D = [(Y[j + 1][d] - Y[j][d]) / (T[j + 1] - T[j]) for j in range(n - 1)]; m = [0.] * n
        for j in range(1, n - 1):
            if D[j - 1] * D[j] > 0: h0, h1 = T[j] - T[j - 1], T[j + 1] - T[j]; a, b = 2 * h1 + h0, h1 + 2 * h0; m[j] = (a + b) / (a / D[j - 1] + b / D[j])
        h = T[i + 1] - T[i]; u = (t - T[i]) / h; o.append((1 + 2 * u) * (1 - u) ** 2 * Y[i][d] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * Y[i + 1][d] + u * u * (u - 1) * h * m[i + 1])
    return o
def film_keys(fmt):
    w = lambda *p: world(p, FINAL); A = w(.105, -.045, S2 + .045); B = w(.010, -.055, S2 + .082); d = fmt == 'desktop'
    # t, loc, at, focus, lens, fstop, shift x, shift y
    K = [(0., (-.25, -4.5, 1.42), (-.02, -.2, 1.26), None, 60 if d else 74, 8, .18 if d else 0, 0 if d else .10),
         (.13, (0, -6.9, 1.22), (0, 0, .86 if d else .93), None, 58 if d else 82, 8, .175 if d else 0, 0 if d else .125),
         (.29, (0, -6.8, 1.26), (0, 0, .86 if d else .93), None, 58 if d else 82, 8, .175 if d else 0, 0 if d else .125),
         (.43, (.04, -6.5, 1.36), (0, -.10, .86 if d else .93), None, 57 if d else 77, 8, .165 if d else 0, 0 if d else .125),
         (.505, tuple(A + w(-.03, -.60, .080)), tuple(A), tuple(A + w(0, -.042, 0)), 66 if d else 58, 13, 0, .02 if d else .06),
         (.565, tuple(B + w(.055, -.50, .045)), tuple(B), tuple(B + w(.02, -.042, 0)), 66 if d else 58, 13, 0, .02 if d else .06)]
    K += [(.685, (-.15, -9.3, 2.30), (.06, 0, .90), None, 61, 8, 0, 0), (.79, (.35, -9.1, 2.45), (.06, 0, .90), None, 62, 8, 0, 0), (.91, (0, -6.8, 1.26), (0, 0, .86), None, 58, 8, .175, 0), (1., (0, -6.1, 1.18), (0, 0, .90), None, 58, 8, .175, 0)] if d else [(.685, (-.1, -10.2, 3.5), (.0, 0, 1.0), None, 57, 8, 0, .05), (.79, (.3, -10.0, 3.6), (.0, 0, 1.0), None, 58, 8, 0, .05), (.91, (0, -6.8, 1.26), (0, 0, .93), None, 82, 8, 0, .125), (1., (0, -6.1, 1.18), (0, 0, .95), None, 80, 8, 0, .11)]
    o = []
    for t, l, a, f, L, fs, sx, sy in K: l, a = Vector(l), Vector(a); f = Vector(f) if f else l + (a - l).normalized() * ((a - l).length - .35); o.append((t, [*l, *a, *f, L, fs, sx, sy]))
    return o
def film(t, fmt, KEY={}):
    if fmt not in KEY: KEY[fmt] = film_keys(fmt)
    c = pchip(KEY[fmt], t); S = smooth; s = dict(BASE, fmt=fmt)
    s['cam'] = dict(loc=c[0:3], at=c[3:6], focus=c[6:9], lens=c[9], f=c[10], sx=c[11], sy=c[12])
    turn = clamp((t - .125) / .160); turn = 1 - (1 - turn) ** 2.6 * (1 + 1.6 * turn)          # leaves gently, brakes long
    XY = 58. if fmt == 'desktop' else 33.
    s['yaw'] = FINAL - 360 + 160 * S(t, .050, .130) + 200 * turn + (XY - FINAL) * (S(t, .585, .70) - S(t, .795, .90))
    s['slide'] = S(t, .080, .205); s['edge'] = 1.5 * S(t, .075, .115) - .7 * S(t, .22, .29); s['rim'] = S(t, .135, .225); s['wall'] = S(t, .17, .28); s['key'] = S(t, .19, .285); s['cardT'] = S(t, .085, .19); s['niche'] = S(t, .20, .27)
    go = heavy((t - .285) / .130); back = .20 * (S(t, .815, .855) - heavy((t - .882) / .036)) if t > .8 else 0
    s['dL'] = heavy((t - .285) / .130) * (1 - S(t, .625, .70)) + max(0, back); s['dR'] = heavy((t - .297) / .130) * (1 - S(t, .625, .70)) + max(0, back)
    s['inside'] = 1.15 * S(t, .287, .325) * (1 - S(t, .905, .920)); s['fz'] = S(t, .61, .65) * (1 - S(t, .875, .895)); dim = S(t, .29, .40) * (1 - S(t, .58, .68)) + .25 * S(t, .58, .68) * (1 - S(t, .80, .90)); s['key'] *= 1 - .45 * dim; s['cardT'] *= 1 - .5 * dim; s['rim'] *= 1 - .2 * dim
    s['mist'] = 1 + 99 * clamp((t - .292) / .168) + 28 * clamp((t - .46) / .14); s['dens'] = 10 * S(t, .29, .33) * (1 - S(t, .55, .61))
    s['ex'] = clamp((t - .605) / .110) - clamp((t - .795) / .105); s['fan'] = 32 * (t * 279) * PI / 180 if t > .55 else 0; s['stream'] = S(t, .690, .72) * (1 - S(t, .785, .805)); s['phase'] = t * 22
    out = S(t, .925, .965); s['key'] *= 1 - out; s['cardT'] *= 1 - out; s['edge'] *= 1 - .985 * out; s['rim'] *= 1 - .96 * out; s['wall'] *= 1 - .93 * out; s['niche'] *= 1 - out; s['disp'] = 1 - S(t, .94, .97); s['crack'] = S(t, .925, .955)
    if t < .1:                                            # opening: the closed door at night, light only in its seams; gone before the turn begins, the display wakes on the far side
        q = 1 - S(t, .050, .098); s['crack'] = 1 - S(t, .050, .085); s['disp'] = S(t, .088, .098); s['rim'] += .05 * q; s['wall'] += .05 * q; s['cam']['sy'] += RISE[fmt] * (1 - S(t, .030, .098))
        if t < .075: s['slide'] = 1.; s['edge'] = .02 * (1 - S(t, .050, .074))
    return s
RISE = {'desktop': -.160, 'mobile': 0.}                   # lifts the picture so that the horizontal seam runs above the big lettering of the page

# ---------- clips ----------
WORK = dict(BASE, num=0, cardT=0., cardF=1., edge=.8, rim=1.)
def doors(i):
    t = i / 39; dim = smooth(t, .05, .6); return dict(WORK, dL=heavy(t / .95), dR=heavy((t - .05) / .95), inside=1.15 * smooth(t, .01, .16), mist=1 + 94 * smooth(t, .02, 1.15), dens=10 * smooth(t, .04, .2), key=1 - .5 * dim, cardF=1 - .5 * dim)
def drawer(i): t = i / 31; return dict(WORK, dU=heavy(t), fz=1.5 * smooth(t, .02, .2), key=1 - .3 * smooth(t, .1, .7), cardF=1 - .4 * smooth(t, .1, .7))
def icefall(i): return dict(WORK, ice=i)
def xin(i): k = smooth(i / 15); return dict(WORK, xray=.94 * k, fan=(i - 16) * 15 * PI / 180, stream=k, phase=(i - 16) / 48 * 2, inside=.5 * k, fz=.8 * k, key=1 - .5 * k, cardF=1 - .8 * k)
def xloop(i): return dict(WORK, xray=.94, fan=i * 15 * PI / 180, stream=1., phase=i / 48 * 2, inside=.5, fz=.8, key=.5, cardF=.2)
def turn(i): return dict(BASE, yaw=FINAL + i * 5., cam=dict(loc=(0, -6.9, 1.22), at=(0, 0, .92), lens=92, f=8, sx=0, sy=0))
# name: (state, frames, resolution or None, region x0 x1 y0 y1 in the frame (0..1, y up) per format)
CLIPS = {'film': (film, {'desktop': 280, 'mobile': 180}, None, None),
         'doors': (doors, 40, None, {'desktop': (.26, .74, 0, 1), 'mobile': (0, 1, 0, 1)}),
         'drawer': (drawer, 32, None, {'desktop': (.30, .70, 0, .56), 'mobile': (.0, 1, .06, .56)}),
         'ice': (icefall, 48, None, {'desktop': (.40, .50, .50, .78), 'mobile': (.20, .50, .48, .74)}),
         'xin': (xin, 16, None, {'desktop': (.33, .67, 0, 1), 'mobile': (.06, .94, .08, .92)}),
         'xloop': (xloop, 48, None, {'desktop': (.33, .67, 0, 1), 'mobile': (.06, .94, .08, .92)}),
         'turn': (turn, 72, (1120, 1400), None)}
def state(clip, i, fmt, n):
    s = film(i / (n - 1), fmt) if clip == 'film' else CLIPS[clip][0](i)
    if not s['cam']: s['cam'] = cam_front(fmt)
    return dict(s, fmt=fmt)
def nframes(clip, fmt): n = CLIPS[clip][1]; return n[fmt] if isinstance(n, dict) else n
def bake(clip, fmt):
    sc = bpy.context.scene
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    n = nframes(clip, fmt); sc.frame_start, sc.frame_end = 0, n - 1
    for i in range(n): apply(state(clip, i, fmt, n), i)
    for a in bpy.data.actions:
        for f in a.fcurves:
            for k in f.keyframe_points: k.interpolation = 'LINEAR'
    return n
def run(clip, fmt, pv, setup, shoot, only=None):
    import time; sc = bpy.context.scene; res = CLIPS[clip][2] or FMT[fmt]; n = bake(clip, fmt); k = int(os.environ.get('PVK', 4)) if pv else 1; setup(sc, 12 if pv else SPP, .1 if pv else .03, res[0] // k, res[1] // k); r = sc.render; g = CLIPS[clip][3]
    r.use_border = r.use_crop_to_border = bool(g)
    if g: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = g[fmt]
    d = os.path.join(ROOT, 'renders', os.environ.get('OUT') or ('preview' if pv else 'final'), clip + '_' + fmt); os.makedirs(d, exist_ok=True)
    for i in (only or range(int(os.environ.get('LAST', n)))):              # LAST=28: only the first 28
        p = os.path.join(d, '%04d.png' % i)
        if os.path.exists(p) and not only: continue
        sc.frame_set(i); levels(state(clip, i, fmt, n)); shoot(p)
def sub(clip, fmt, spec, setup, shoot):
    """Extra true frames between the numbered ones, for a smoother film. spec '28-72:4,176-196:2' = between 28 and 72 every quarter frame ... -> renders/extra/<clip>_<fmt>/0028_25.png"""
    sc = bpy.context.scene; n = bake(clip, fmt); setup(sc, SPP, .03, *FMT[fmt]); sc.render.use_border = sc.render.use_crop_to_border = False
    d = os.path.join(ROOT, 'renders', os.environ.get('OUT') or 'extra', clip + '_' + fmt); os.makedirs(d, exist_ok=True)
    for part in spec.split(','):
        r, k = part.split(':'); a, b = map(int, r.split('-')); k = int(k)
        for j in sorted(range((b - a) * k), key=lambda j: j % k != k // 2):          # the middle ones first: useful even when stopped halfway
            if j % k == 0: continue
            i, q = a + j // k, (j % k) / k; p = os.path.join(d, '%04d_%02d.png' % (i, round(q * 100)))
            if os.environ.get('CLAIM'):                    # several Blenders share one list: whoever makes the empty file first renders it
                try: os.close(os.open(p, os.O_CREAT | os.O_EXCL))
                except FileExistsError: continue
            elif os.path.exists(p): continue
            sc.frame_set(i, subframe=q); levels(state(clip, i + q, fmt, n)); shoot(p)
SPP = int(os.environ.get('SPP', 36))
# ---------- stills for the page: name -> state ----------
def still(n, fmt):
    d = fmt == 'desktop'; s = dict(BASE, fmt=fmt, yaw=FINAL); w = lambda *p: world(p, s['yaw']); cam = lambda p, o, L, f=8, sx=0, sy=0, foc=None: dict(loc=tuple(Vector(p) + Vector(o)), at=tuple(p), lens=L, f=f, focus=tuple(foc or p), sx=sx, sy=sy)
    if n.startswith('fin-'): s['cam'] = dict(loc=(0, -6.8, 1.26), at=(0, 0, .86 if d else .93), lens=58 if d else 82, f=8, focus=None, sx=.165 if d else 0, sy=0 if d else .02)
    elif n == 'front': s = dict(WORK, fmt=fmt, cam=cam_front(fmt))
    elif n == 's-air': s.update(dL=1, dR=1, inside=1.05, key=.2, cardT=.2, fan=1, stream=0., phase=.35); p = w(-.03, .10, 1.43); s['cam'] = cam(p, w(.12, -1.35, .10) if d else w(.10, -1.75, .12), 52 if d else 62, 8, .13 if d else 0, 0 if d else -.06, w(-.03, .12, 1.43))
    elif n == 's-quiet': s.update(key=.22, cardT=.2, edge=.5, rim=.55, wall=.2, niche=.55); p = w(-.2425, -.37, 1.40); s['cam'] = cam(p, (-.42, -1.15, .10) if d else (-.35, -1.45, .12), 58 if d else 62, 7, .25 if d else 0, .0 if d else -.10)
    elif n == 's-close': s.update(dL=0, dR=.16, inside=1.15, key=.25, cardT=.25, rim=1.2, mist=60, dens=5); p = w(.02, -.45, 1.42); s['cam'] = cam(p, (-.10, -1.55, .30) if d else (-.10, -2.1, .32), 58 if d else 66, 8, .15 if d else 0, .0 if d else -.08)
    elif n == 'night': s.update(key=0, cardT=0, edge=.03, rim=.06, wall=.16, crack=1, disp=0, niche=0, cam=dict(loc=(0, -6.6, 1.2), at=(0, 0, .88), lens=54 if d else 76, f=8, focus=None, sx=.17 if d else 0, sy=0 if d else .10))
    return s
STILLS = ['fin-cream', 'fin-graphite', 'fin-green', 'front', 's-air', 's-quiet', 's-close', 'night']
def stills(names, fmts, pv, setup, shoot, out='stills'):
    sc = bpy.context.scene
    for fmt in fmts:
        for n in names:
            if not pv and os.path.exists(os.path.join(ROOT, 'renders', out, '%s-%s.png' % (n, fmt))): continue
            for a in list(bpy.data.actions): bpy.data.actions.remove(a)
            W, H = FMT[fmt]; k = 3 if pv else 1; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.frame_set(0); materials.finish(n[4:] if n.startswith('fin-') else 'cream'); apply(still(n, fmt)); setup(sc, 24 if pv else 128, .06 if pv else .015, W // k, H // k, False); sc.render.use_border = False; d = os.path.join(ROOT, 'renders', out + ('_pv' if pv else '')); os.makedirs(d, exist_ok=True); shoot(os.path.join(d, '%s-%s.png' % (n, fmt)))
