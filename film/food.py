"""What is inside: CC0 scans (Poly Haven) where they exist, the rest modelled here. Returns nothing; everything is parented to its shelf or door."""
from lib import *
from materials import M, N
from interior import S1, S2, S3
rnd = random.Random(11); SCAN = {}
Rz = lambda a: Matrix.Rotation(a, 3, 'Z')

def mats():
    n = N('leaf'); co = n.coord(); g = n('Attribute'); g.attribute_name = 'tone'; c = n.mix(g.outputs['Fac'], (.030, .105, .018), (.13, .27, .045)); c = n.mix(n.math('MULTIPLY', n.noise(co, 260, 3), .5), c, (.02, .07, .015))
    b = n.bsdf(c, .42, 0, Normal=n.bump(n.noise(co, 500, 2), .25, .0006)); t = n('BsdfTranslucent'); n.put(t.inputs[0], n.mix(.5, c, (.25, .45, .05))); n.end(n.shmix(.32, b, t))
    n = N('stem'); n.end(n.bsdf((.16, .27, .07), .45, 0, Subsurface_Weight=.0))
    n = N('egg'); r = n('ObjectInfo'); co = n.coord(); c = n.ramp(r.outputs['Random'], [(0, (.72, .47, .30)), (.5, (.80, .62, .47)), (1, (.86, .78, .68))]); n.end(n.bsdf(n.mix(n.math('MULTIPLY', n.noise(co, 170, 5, .7), .22), c, (.52, .30, .17)), .48, 0, Subsurface_Weight=.15, Subsurface_Radius=(1, .6, .4), Subsurface_Scale=.004, Normal=n.bump(n.noise(co, 1300, 2), .14, .0004)))
    # cucumber: UV.x runs along the length
    n = N('cucumber'); co = n.coord('UV', (1, 1, 1)); s = n.noise(n.coord('UV', (1.2, 26, 1)), 1, 4, .6); a = n.noise(n.coord(), 95, 4, .7); c = n.mix(n.ramp(s, [(.38, 0), (.68, 1)]), (.018, .062, .012), (.10, .20, .035)); c = n.mix(n.math('MULTIPLY', a, .4), c, (.012, .045, .01)); n.end(n.bsdf(c, .34, 0, Normal=n.bump(a, .35, .0015), Coat_Weight=.15, Coat_Roughness=.25))
    # watermelon: colour by radius (attribute rad: 0 centre .. 1 skin)
    n = N('melon'); co = n.coord(); at = n('Attribute'); at.attribute_name = 'rad'; w = n.math('ADD', at.outputs['Fac'], n.math('MULTIPLY', n.math('SUBTRACT', n.noise(co, 42, 4), .5), .035)); g = n.noise(co, 330, 4, .7); fib = n.noise(co, 60, 5, .65)
    c = n.ramp(w, [(0, (.56, .016, .018)), (.70, (.54, .015, .018)), (.835, (.62, .07, .05)), (.875, (.78, .55, .40)), (.905, (.76, .78, .55)), (.955, (.50, .66, .30)), (.975, (.03, .10, .02)), (1, (.018, .065, .014))]); c = n.mix(n.math('MULTIPLY', fib, .30), c, (.42, .012, .016)) if False else n.mix(n.math('MULTIPLY', n.math('MULTIPLY', fib, .42), n.ramp(w, [(.80, 1), (.86, 0)])), c, (.36, .010, .014))
    n.end(n.bsdf(c, n.math('ADD', n.math('MULTIPLY', g, .30), .14), 0, Subsurface_Weight=.30, Subsurface_Radius=(1, .25, .18), Subsurface_Scale=.008, Normal=n.bump(n.math('ADD', n.math('MULTIPLY', g, .7), fib), .55, .0016)))
    n = N('seed'); n.end(n.bsdf((.012, .008, .006), .25))
    n = N('aril'); r = n('Attribute'); r.attribute_name = 'tone'; c = n.mix(r.outputs['Fac'], (.22, .002, .006), (.60, .012, .020)); b = n.bsdf(c, .16, 0, Transmission_Weight=.55, IOR=1.36, Subsurface_Weight=.5, Subsurface_Radius=(1, .08, .06), Subsurface_Scale=.004); n.end(b)
    n = N('pith'); co = n.coord(); f = n.noise(co, 120, 4); n.end(n.bsdf(n.mix(f, (.80, .62, .36), (.70, .40, .22)), .55, 0, Subsurface_Weight=.4, Subsurface_Radius=(1, .6, .3), Subsurface_Scale=.004, Normal=n.bump(f, .5, .0015)))
    n = N('doogh'); co = n.coord(); fo = n.noise(co, 420, 3, .7); n.end(n.bsdf((.80, .78, .71), .28, 0, Subsurface_Weight=1., Subsurface_Radius=(1, .95, .85), Subsurface_Scale=.022, Normal=n.bump(fo, .05, .0006)))
    n = N('glaze'); co = n.coord(); f = n.noise(co, 24, 5); n.end(n.bsdf(n.mix(f, (.010, .135, .150), (.030, .24, .245)), .10, 0, Coat_Weight=1., Coat_Roughness=.03, Normal=n.bump(f, .06, .002)))
    n = N('china'); n.end(n.bsdf((.80, .78, .74), .16, 0, Coat_Weight=.6))
    n = N('carrot'); co = n.coord(); n.end(n.bsdf(n.mix(n.noise(co, 160, 4), (.80, .20, .015), (.68, .13, .01)), .3, 0, Subsurface_Weight=.4, Subsurface_Radius=(1, .4, .1), Subsurface_Scale=.004))
    n = N('cauli'); co = n.coord(); n.end(n.bsdf((.80, .70, .46), .5, 0, Subsurface_Weight=.4, Subsurface_Radius=(1, .8, .5), Subsurface_Scale=.004, Normal=n.bump(n.noise(co, 700, 3), .8, .002)))
    n = N('chilli'); n.end(n.bsdf((.12, .20, .025), .22, 0, Coat_Weight=.4)); n = N('aub'); n.end(n.bsdf((.035, .010, .022), .2, 0, Coat_Weight=.4))
    n = N('cork'); f = n.noise(n.coord(), 260, 4, .8); n.end(n.bsdf(n.mix(n.ramp(f, [(.4, 0), (.6, 1)]), (.52, .32, .17), (.25, .13, .06)), .8, 0, Normal=n.bump(f, .4, .001)))
    n = N('pea'); n.end(n.shmix(n.ramp(n.noise(n.coord(), 500, 3), [(.5, 0), (.7, .8)]), n.bsdf((.10, .30, .04), .5), n.bsdf((.8, .88, .9), .8)))

def attr(ob, name, vals): a = ob.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', vals)

def scan(kind, at, g, rot=(0, 0, 0), s=1., part=None):
    """Place a scan so that its lowest point (after rotation) rests on at.z."""
    if kind not in SCAN:
        with bpy.data.libraries.load(os.path.join(MODELS, kind, kind + '.blend')) as (a, b): b.objects = list(a.objects)
        SCAN[kind] = {o.name.split('.')[0]: o for o in b.objects if o and o.type == 'MESH'}
        # AgX lifts mid reds and yellows towards pastel, so the scans get their depth back here
        sat, val = {'food_pomegranate_01': (1.45, .62), 'lemon': (1.25, .85), 'food_apple_01': (1.3, .75), 'food_lime_01': (1.25, .8)}.get(kind, (1.1, .9))
        for m in {m for o in SCAN[kind].values() for m in o.data.materials}:
            t = m.node_tree; p = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); i = p.inputs['Base Color']
            if i.is_linked: h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; src_ = i.links[0].from_socket; t.links.new(src_, h.inputs['Color']); t.links.new(h.outputs[0], i)
            p.inputs['Coat Weight'].default_value = .25 if kind != 'pot_enamel_01' else 0.; p.inputs['Coat Roughness'].default_value = .18
    src = SCAN[kind]; o0 = src[part] if part else next(iter(src.values())); o = bpy.data.objects.new(o0.name, o0.data); R = Matrix.Rotation(rot[2], 3, 'Z') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X')
    lo = min((R @ v.co).z for v in o0.data.vertices) * s; bpy.context.scene.collection.objects.link(o); o.parent = GROUPS[g]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = R.to_quaternion(); o.scale = (s, s, s); o.location = Vector(at) - Vector((0, 0, lo + .0016 * (g != "xL"))) - Vector(GROUPS[g]['pivot'])
    return o

def world_mesh(o):
    bpy.context.view_layer.update(); return [o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]

def drops(name, obs, n, g, lo=.0005, hi=.0031, seed=1, keep=None):
    """Condensation: many tiny beads, few large ones; big ones sag down the surface."""
    r = random.Random(seed); tri = []
    for o in obs:
        V, F = world_mesh(o)
        for f in F:
            for i in range(1, len(f) - 1):
                a, b, c = V[f[0]], V[f[i]], V[f[i + 1]]; nr = (b - a).cross(c - a); A = nr.length / 2
                if A > 1e-10: tri.append((A, a, b, c, nr.normalized()))
    cum, t = [], 0
    for q in tri: t += q[0]; cum.append(t)
    import bisect; P, got = [], []; tries = 0
    while len(got) < n and tries < n * 25:
        tries += 1; _, a, b, c, nr = tri[min(bisect.bisect(cum, r.random() * t), len(tri) - 1)]; u, v = r.random(), r.random()
        if u + v > 1: u, v = 1 - u, 1 - v
        p = a + (b - a) * u + (c - a) * v
        if nr.z < -.75 or (keep and not keep(p, nr)): continue
        s = lo + (hi - lo) * r.random() ** (5 if len(got) > n * .06 else 1.2)
        if any((p - q).length < (s + z) * .95 for q, z in got): continue
        got.append((p, s)); down = Vector((0, 0, -1)); down = down - nr * down.dot(nr); steep = down.length; down = down.normalized() if steep > .05 else nr.orthogonal().normalized(); side = nr.cross(down)
        sag = steep * clamp((s - .0012) / .002) * .8; V, F = [p + nr * s * .52], []; ns, nr_ = 12, 5
        ph = r.random() * 6
        for i in range(1, nr_ + 1):
            el = PI / 2 * i / nr_
            for k in range(ns):
                a_ = 2 * PI * k / ns; rad = s * math.sin(el) * (1 + .10 * math.sin(2 * a_ + ph)); dn = math.cos(a_) * rad; dn *= 1 + sag * (.5 if dn > 0 else 1.3); wd = math.sin(a_) * rad * (1 - .25 * sag * (1 if dn < 0 else 0)); hgt = s * .52 * math.cos(el) * (1 + sag * .35 * (dn / s)); V.append(p + down * dn + side * wd + nr * (hgt - (.00015 if i == nr_ else 0)))
        F += [(0, 1 + (k + 1) % ns, 1 + k) for k in range(ns)]
        for i in range(nr_ - 1): F += [(1 + i * ns + k, 1 + i * ns + (k + 1) % ns, 1 + (i + 1) * ns + (k + 1) % ns, 1 + (i + 1) * ns + k) for k in range(ns)]
        P.append((V, F, 0))
    return merge(name, P, M['water'], g) if P else None

def leafpart(p, d, up, L, W, serr=0., curl=.3, lobes=False):
    d = d.normalized(); s = d.cross(up).normalized(); u = s.cross(d); V, F = [], []; n = 9
    for i in range(n):
        t = i / (n - 1); w = W * (math.sin(PI * t ** .72) ** .85) * (1 + (serr if i % 2 else -serr)) if not lobes else W * (.25 + .75 * abs(math.sin(PI * t * 2.5))) * (1 - t * .45) * (1 if i else .1)
        c = p + d * L * t + u * (-curl * L * t * t + .12 * L * math.sin(PI * t)); w = max(w, W * .02)
        V += [c - s * w + u * w * .38, c - s * w * .5 + u * w * .10, c, c + s * w * .5 + u * w * .10, c + s * w + u * w * .38]
    for i in range(n - 1):
        for k in range(4): F.append((i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5))
    return V, F, 0

def leaves(name, parts, g):
    o = merge(name, parts, M['leaf'], g); v = []
    for p in parts: v += [rnd.random()] * len(p[0])
    attr(o, 'tone', v); return o

def mint(name, base, g, n=7, h=.10, spread=.03, seed=3):
    r = random.Random(seed); P = []
    for i in range(n):
        a = r.random() * 6.28; b = Vector(base) + Vector((math.cos(a), math.sin(a), 0)) * spread * .35 * r.random(); tip = b + Vector((math.cos(a) * spread * (.5 + r.random()), math.sin(a) * spread * (.5 + r.random()), h * (.7 + .45 * r.random()))); mid = (b + tip) / 2 + Vector((math.cos(a), math.sin(a), 0)) * -spread * .12; pts = [(1 - t) ** 2 * b + 2 * t * (1 - t) * mid + t * t * tip for t in [k / 8 for k in range(9)]]; rod(name + 's', pts, .0011, M['stem'], g, res=2)
        for k in range(2, 9):
            for q in (0, 1):
                an = k * 1.57 + q * PI + a + r.gauss(0, .2); up = Vector((0, 0, 1)); sz = (.016 + .016 * math.sin(PI * min(1, (k - 1) / 7) ** .8)) * (.8 + .4 * r.random()); el = .25 + .75 * k / 8; d = Vector((math.cos(an) * (1.15 - el), math.sin(an) * (1.15 - el), el * .75)); P.append(leafpart(pts[k], d, Vector((math.cos(an), math.sin(an), .001)).cross(Vector((0, 0, 1))).cross(d) * -1, sz * 1.25, sz * .42, .10, r.uniform(.1, .5)))
    return leaves(name, P, g)

def bunch(name, base, d, g, n=26, L=.20, seed=5, W=.045):
    """A tied handful of parsley and coriander lying down."""
    r = random.Random(seed); d = Vector(d).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); P = []
    for i in range(n):
        o = Vector(base) + s * r.gauss(0, .008) + Vector((0, 0, abs(r.gauss(0, .007)))); e = o + d * L * r.uniform(.75, 1.1) + s * r.gauss(0, W) + Vector((0, 0, r.uniform(.0, W * 1.1))); pts = [o.lerp(e, t) + Vector((0, 0, .015 * math.sin(PI * t))) for t in [k / 6 for k in range(7)]]; rod(name + 's', pts, .0009, M['stem'], g, res=1)
        for k in range(22): t = r.uniform(.42, 1.04); q = o.lerp(e, t) + Vector((r.gauss(0, .010), r.gauss(0, .010), r.gauss(0, .008) + .012)); v = (d + Vector((r.gauss(0, .7), r.gauss(0, .7), r.gauss(.25, .5)))); z = r.uniform(.012, .022); P.append(leafpart(q, v, Vector((r.gauss(0, .5), r.gauss(0, .5), 1)), z, z * .48, 0, r.uniform(-.2, .6), True))
    lathe(name + 'tie', [(.013, -.005), (.0145, -.004), (.0145, .004), (.013, .005)], M['cork'], g, Vector(base) + d * .045 + Vector((0, 0, .008)), 20, rot=d.to_track_quat('Z', 'Y').to_matrix()); return leaves(name, P, g)

def wall(prof, t):
    """Glass wall from an outer profile (bottom to top): returns closed outline with inner skin offset by t."""
    o = [Vector((a, b, 0)) for a, b in prof]; inn = []
    for i, p in enumerate(o):
        a, b = o[max(0, i - 1)], o[min(len(o) - 1, i + 1)]; d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)); inn.append((max(0, p.x + n.x * t), p.y + n.y * t))
    return prof, inn

def vessel(name, prof, t, floor, at, g, mat='glass', liquid=None, level=0., seg=64):
    """Real glass: outer skin, rounded lip, inner skin, thick floor; the liquid overlaps the inner wall by a hair."""
    o, inn = wall(prof, t); inn = [(r, max(z, floor)) for r, z in inn if z > floor - .002]; top = ((o[-1][0] + inn[-1][0]) / 2, o[-1][1] + t * .45)
    lathe(name, [(0, 0)] + o + [top] + inn[::-1] + [(0, floor)], M[mat], g, at, seg)
    if liquid:
        k = [(r + .00018, z) for r, z in inn if z < level]; r_ = k[-1][0]; lathe(name + 'liq', [(0, floor - .00015)] + k + [(r_, level), (r_ - .0012, level - .0009), (0, level - .0009)], M[liquid], g, at, seg)

def prof(*p, n=5):
    """Catmull-Rom through (r, z) points."""
    o = []; P = [p[0], *p, p[-1]]
    for i in range(1, len(P) - 2):
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * P[i][j] + (P[i + 1][j] - P[i - 1][j]) * t + (2 * P[i - 1][j] - 5 * P[i][j] + 4 * P[i + 1][j] - P[i + 2][j]) * t * t + (3 * P[i][j] - P[i - 1][j] - 3 * P[i + 1][j] + P[i + 2][j]) * t ** 3) for j in (0, 1)))
    return o + [tuple(p[-1])]

def bottle(name, at, g, h, r, liquid, level, rot=None, cap='cork'):
    p = prof((r * .86, 0), (r, .006), (r, h * .30), (r, h * .58), (r * .86, h * .68), (r * .42, h * .80), (r * .36, h * .90), (r * .40, h * .955), (r * .38, h))
    o, inn = wall(p, .0024); inn = [(a, max(b, .006)) for a, b in inn if b > .004]; k = [(a + .0002, b) for a, b in inn if b < h * level]; R = rot
    lathe(name, [(0, .0015)] + o + [((o[-1][0] + inn[-1][0]) / 2, h + .001)] + inn[::-1] + [(0, .006)], M['glass'], g, at, 48, rot=R); lathe(name + 'l', [(0, .0058)] + k + [(0, k[-1][1])], M[liquid], g, at, 48, rot=R)
    c = r * .34; lathe(name + 'c', [(0, h - .012), (c * .86, h - .012), (c, h + .001), (c * 1.06, h + .010), (c * .95, h + .0125), (0, h + .0125)], M[cap], g, at, 24, rot=R)

def jar(name, at, g, h, r, liquid, stuff=None, seed=1):
    p = prof((r * .90, 0), (r, .005), (r, h * .4), (r, h * .74), (r * .93, h * .82), (r * .80, h * .875), (r * .80, h * .93), (r * .80, h)); vessel(name, p, .0026, .006, at, g, liquid=liquid, level=h * .80)
    lr = r * .84; lathe(name + 'lid', [(0, h + .003), (lr - .002, h + .003), (lr, h + .001), (lr, h * .905), (lr - .001, h * .9), (lr - .002, h * .905), (lr - .002, h - .001), (0, h - .001)], M['steel_x'], g, at, 60)
    if stuff: stuff(name, Vector(at), g, h * .76, r - .0045, seed)

def torshi(name, at, g, h, R, seed):
    r = random.Random(seed); P = {k: [] for k in ('carrot', 'cauli', 'chilli', 'aub')}; import bmesh
    def put(kind, V, F, p, Q): P[kind].append(([p + Q @ v for v in V], F, 0))
    def cyl(rad, th, seg=14): V = [Vector((rad * (1 + .06 * math.sin(3 * a)) * math.cos(a), rad * math.sin(a), z)) * 1 for z in (-th, th) for a in [2 * PI * k / seg for k in range(seg)]]; return V, [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))] + [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); IV = [v.co.copy() for v in bm.verts]; IF = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); z = .012
    while z < h:
        for k in range(int(9 * R / .036)):
            a = r.random() * 6.28; kind = r.choice(['carrot', 'cauli', 'cauli', 'chilli', 'carrot', 'aub']); q = Quaternion(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.random() * 6.28).to_matrix(); s = r.uniform(.8, 1.2); ex = .0085 * s; rr_ = max(0, R - ex - .0008) * (1 if r.random() < .75 else r.random()); p = at + Vector((math.cos(a) * rr_, math.sin(a) * rr_, z + r.uniform(-.004, .004)))
            if kind == 'carrot': put(kind, *cyl(.0080 * s, .0017), p, Vector((math.cos(a), math.sin(a), r.gauss(0, .4))).to_track_quat('Z', 'Y').to_matrix())
            elif kind == 'cauli':
                for _ in range(7): o = Vector((r.gauss(0, .0032), r.gauss(0, .0032), r.gauss(0, .0032))); put(kind, [v * .0036 * s for v in IV], IF, p + o * .9, q)
            elif kind == 'chilli': put(kind, [Vector((v.x * .0030, v.y * .0030, v.z * .0085)) * s for v in IV], IF, p, q)
            else: put(kind, [Vector((v.x * .0065, v.y * .0058, v.z * .0048)) * s for v in IV], IF, p, q)
        z += .0095
    for k, v in P.items(): merge(name + k, v, M[k], g)

def cucumber(at, g, L, r, rot, bend=.012, seed=0):
    q = random.Random(seed); V, F, uv = [], [], []; n, m = 28, 20; at = Vector(at); R = Matrix.Rotation(rot, 3, 'Z'); ph = q.random() * 6
    for i in range(n + 1):
        t = i / n; e = (1 - abs(2 * t - 1) ** 5) ** .5 if 0 < t < 1 else .02; rad = r * e * (1 - .10 * t + .04 * math.sin(7 * t + ph))
        for k in range(m): a = 2 * PI * k / m; bump_ = 1 + .035 * math.sin(5 * a + ph) + .02 * noise.noise(Vector((t * 9, math.cos(a) * 2, math.sin(a) * 2 + ph))); V.append(at + R @ Vector((L * (t - .5), bend * math.sin(PI * t) + rad * bump_ * math.cos(a), r + rad * bump_ * math.sin(a)))); uv.append((t, k / m))
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n) for k in range(m)] + [tuple(range(m))[::-1], tuple(n * m + k for k in range(m))]
    o = mesh('cucumber', V, F, M['cucumber'], g, wn=False); l = o.data.uv_layers.new(name='UV')
    for p in o.data.polygons:
        for li in p.loop_indices: l.data[li].uv = uv[o.data.loops[li].vertex_index]
    return o

def melon(at, g, R=.135, th=.030, rot=0., lean=0.):
    """A half-round slice, rind down behind, flesh to the viewer."""
    V, F, rad = [], [], []; nr, na = 26, 56; Q = Matrix.Rotation(rot, 3, 'Z') @ Matrix.Rotation(lean, 3, 'X'); at = Vector(at)
    def P(u, a, y): return at + Q @ Vector((u * R * math.cos(a), y, u * R * math.sin(a)))
    for s in (-1, 1):
        for i in range(nr + 1):
            u = i / nr
            for k in range(na + 1): a = PI + PI * k / na; un = .0014 * noise.noise(Vector((u * 14 * math.cos(a), u * 14 * math.sin(a), s * 3))) + .0004 * noise.noise(Vector((u * 60 * math.cos(a), u * 60 * math.sin(a), s))); ed = .004 * smooth(u, .965, 1.) ; V.append(P(u, a, s * (th / 2 - ed) + un)); rad.append(u)
    w = na + 1; off = (nr + 1) * w
    for s in (0, 1):
        for i in range(nr):
            for k in range(na): q = (s * off + i * w + k, s * off + i * w + k + 1, s * off + (i + 1) * w + k + 1, s * off + (i + 1) * w + k); F.append(q if s else q[::-1])
    for k in range(na): F.append((nr * w + k, nr * w + k + 1, off + nr * w + k + 1, off + nr * w + k))
    for i in range(nr):
        for k in (0, na): F.append((i * w + k, (i + 1) * w + k, off + (i + 1) * w + k, off + i * w + k))
    o = mesh('melon', V, F, M['melon'], g, wn=False); attr(o, 'rad', rad); S = []; r = random.Random(4)
    for k in range(34):
        a = PI + PI * (k + .5 + r.gauss(0, .3)) / 34; u = r.uniform(.42, .74); p = P(u, a, -th / 2 + .0004); d = Q @ Vector((math.cos(a), 0, math.sin(a))); nrm = Q @ Vector((0, -1, 0)); t = d.cross(nrm); V2 = []; Fc = []
        for i in range(7):
            for j in range(10): e = PI * i / 6; b = 2 * PI * j / 10; V2.append(p + d * .0046 * math.cos(e) + t * .0027 * math.sin(e) * math.cos(b) + nrm * .0013 * math.sin(e) * math.sin(b))
        Fc = [(i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j) for i in range(6) for j in range(10)]; S.append((V2, Fc, 0))
    merge('melonseed', S, M['seed'], g); return o

def half_pom(at, g, rot, s=1.):
    """The scanned fruit cut with a plane; arils packed in chambers split by pale membranes."""
    import bmesh; o = scan('food_pomegranate_01', at, g, (0, 0, 0), s); bpy.context.view_layer.update(); me = o.data.copy(); o.data = me; bm = bmesh.new(); bm.from_mesh(me); zc = (max(v.co.z for v in bm.verts) + min(v.co.z for v in bm.verts)) / 2; xs = [v.co for v in bm.verts]; cx = (max(v.x for v in xs) + min(v.x for v in xs)) / 2; cy = (max(v.y for v in xs) + min(v.y for v in xs)) / 2
    C = Vector((cx, cy, zc)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=C, plane_no=(0, -1, 0), clear_outer=True); cutv = sorted([v.co.copy() for v in bm.verts if abs(v.co.y - cy) < 1e-5], key=lambda v: math.atan2(v.z - zc, v.x - cx)); bm.to_mesh(me); bm.free()
    n = 72; rim = []
    for k in range(n): a = -PI + 2 * PI * k / n; q = min(cutv, key=lambda v: abs(((math.atan2(v.z - zc, v.x - cx) - a) + PI) % (2 * PI) - PI)); rim.append(math.hypot(q.x - cx, q.z - zc))
    rad = lambda a: rim[int(((a + PI) / (2 * PI)) * n) % n]; V, F = [], []; pr = [(1., 0.), (.985, -.0008), (.95, .0004), (.915, .001), (.89, .006), (.70, .010), (.35, .011), (.0, .008)]
    for f, d in pr:
        for k in range(n): a = -PI + 2 * PI * k / n; V.append(Vector((cx + rim[k] * f * math.cos(a), cy + d, zc + rim[k] * f * math.sin(a))))
    F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pr) - 1) for k in range(n)]
    r = random.Random(8); sec = 6; A = []; got = []
    for k in range(sec):
        a = 2 * PI * k / sec + .3 + r.gauss(0, .08); L = 9
        for i in range(L): t0 = i / (L - 1); rr0 = .06 + .83 * t0; aa = a + .10 * math.sin(t0 * 4 + k); q = Vector((cx + rad(aa) * rr0 * math.cos(aa), cy, zc + rad(aa) * rr0 * math.sin(aa))); tn = Vector((-math.sin(aa), 0, math.cos(aa))) * .0011; V += [q - tn + Vector((0, .010, 0)), q - tn * .6 + Vector((0, .0004, 0)), q + tn * .6 + Vector((0, .0004, 0)), q + tn + Vector((0, .010, 0))]
        b = len(V) - 4 * L
        for i in range(L - 1):
            for j in range(3): F.append((b + i * 4 + j, b + i * 4 + j + 1, b + i * 4 + j + 5, b + i * 4 + j + 4))
    tr = 0
    while tr < 24000 and len(got) < 320:
        tr += 1; a = r.uniform(-PI, PI); u = math.sqrt(r.uniform(.012, .78)); p = Vector((u * rad(a) * math.cos(a), 0, u * rad(a) * math.sin(a))); da = min(abs((a - (2 * PI * k / sec + .3 + .10 * math.sin((u - .06) / .83 * 4 + k)) + PI) % (2 * PI) - PI) for k in range(sec))
        if da * u * rad(a) < .0028 or any((p - q).length < .0044 for q in got): continue
        got.append(p); w = Vector((math.cos(a + r.gauss(0, .3)), r.gauss(.25, .2), math.sin(a + r.gauss(0, .3)))).normalized(); e1 = w.cross(Vector((0, 1, 0))).normalized(); e2 = w.cross(e1); L, W = r.uniform(.0040, .0050), r.uniform(.0028, .0036); c = Vector((cx, cy + r.uniform(.0006, .0030), zc)) + p; ph = r.random() * 6; VV = []
        for i in range(9):
            e = PI * i / 8; z = math.cos(e); q = math.sin(e) ** .8 * (1 - .25 * z)
            for j in range(12): b = 2 * PI * j / 12; f = 1 + .13 * math.cos(4 * b + ph) * math.sin(e); VV.append(c + w * L * z + (e1 * math.cos(b) + e2 * math.sin(b)) * W * q * f)
        A.append((VV, [(i * 12 + j, i * 12 + (j + 1) % 12, (i + 1) * 12 + (j + 1) % 12, (i + 1) * 12 + j) for i in range(8) for j in range(12)], 0))
    out = [o]
    for nm, pa, mt in (('pith', [(V, F, 0)], 'pith'), ('arils', A, 'aril')):
        q = merge('pom' + nm, pa, M[mt]); q.parent = o; out.append(q)
        if nm == 'arils': attr(q, 'tone', [x for a in A for x in [r.random()] * len(a[0])])
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot.to_quaternion(); bpy.context.view_layer.update(); W = min((o.matrix_world @ v.co).z for v in me.vertices); o.location.z += at[2] - W; return out

def eggs(g, zs, x0, y, n=6, step=.053):
    for i in range(n):
        s = rnd.uniform(.96, 1.05); pr = [(0, 0)] + [(.0215 * s * math.sin(a) * (1 + .12 * math.cos(a)), (.0285 - .0285 * math.cos(a) * (1 + .03)) * s) for a in [PI * k / 20 for k in range(1, 20)]] + [(0, .057 * s)]
        R = Matrix.Rotation(rnd.gauss(0, .10), 3, 'X') @ Matrix.Rotation(rnd.gauss(0, .10), 3, 'Y') @ Matrix.Rotation(PI if i % 4 != 2 else 0, 3, 'X'); o = lathe('egg', pr, M['egg'], None, (0, 0, 0), 32); o.data.transform(R.to_4x4()); lo = min(v.co.z for v in o.data.vertices); o.parent = GROUPS[g]; o.location = Vector((x0 + i * step, y + rnd.gauss(0, .003), zs + .004 - lo)) - Vector(GROUPS[g]['pivot'])

def cube(V0, s, r):
    """A cloudy ice cube with soft, slightly melted edges."""
    P = rr(s, s, s * .22, 3); V, F = [], []; n = len(P); lv = [(.72, -.5), (.90, -.47), (1, -.36), (1, .36), (.90, .47), (.72, .5)]
    q = Quaternion(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.random() * 6.28).to_matrix() if V0[1] is None else V0[1]
    for f, z in lv: V += [Vector(V0[0]) + q @ Vector((a * f, b * f, z * s)) for a, b in P]
    F = [tuple(range(n))[::-1], tuple((len(lv) - 1) * n + k for k in range(n))] + [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(lv) - 1) for k in range(n)]; return V, F, 0

def build():
    mats(); r = rnd; g1, g2, g3 = 'shelf1', 'shelf2', 'shelf3'
    # --- top shelf: covered pot, bowl of lemons, jar
    a = .5; scan('pot_enamel_01', (-.215, .045, S3), g3, (0, 0, a), .98, 'pot_enamel_01_base'); p = scan('pot_enamel_01', (-.215, .045, S3), g3, (0, 0, a), .98, 'pot_enamel_01_lid'); b = SCAN['pot_enamel_01']['pot_enamel_01_base']; top = max(v.co.z for v in b.data.vertices); lz = SCAN['pot_enamel_01']['pot_enamel_01_lid']; p.location.z = (S3 - min(v.co.z for v in b.data.vertices) * .98)
    bowl = prof((.030, 0), (.034, .004), (.036, .010), (.062, .028), (.082, .052), (.090, .070)); vessel('bowl', bowl, .0035, .012, (.085, .010, S3), g3, 'glaze')
    for x, y, z, s, q in ((.050, -.012, .017, .92, (1.4, .3, .4)), (.122, -.004, .017, .95, (1.5, .2, 2.1)), (.078, .055, .020, .9, (1.3, .5, 4.)), (.088, .010, .062, .95, (1.5, .1, 1.2))): scan('lemon', (x, y, S3 + z), g3, q, s)
    jar('jarA', (.300, .020, S3), g3, .135, .043, 'amber'); bottle('btS', (.215, .120, S3), g3, .195, .031, 'amber', .60)
    # --- middle shelf: doogh, pomegranates
    jp = prof((.041, 0), (.045, .004), (.0475, .030), (.049, .075), (.045, .115), (.040, .140), (.041, .160), (.046, .178)); J = (-.030, -.055, S2); vessel('jug', jp, .0028, .009, J, g2, liquid='doogh', level=.128, seg=80)
    h = [Vector((-.030 - .0400 - .0, -.055, S2 + .150)), Vector((-.030 - .068, -.055, S2 + .160)), Vector((-.030 - .086, -.055, S2 + .125)), Vector((-.030 - .080, -.055, S2 + .070)), Vector((-.030 - .0468, -.055, S2 + .046))]; rod('handle', h, .0052, M['glass'], g2, kind='NURBS', res=6)
    mint('jmint', (J[0] + .008, J[1], S2 + .118), g2, 6, .058, .030, 9)
    fl = [];  [fl.append(leafpart(Vector((J[0] + .034 * math.sqrt(r.random()) * math.cos(q), J[1] + .034 * math.sqrt(r.random()) * math.sin(q), S2 + .1285)), Vector((math.cos(q * 3), math.sin(q * 3), 0)), Vector((0, 0, 1)), .005, .0014)) for q in [i * .7 for i in range(38)]]; leaves('flecks', fl, g2)
    pA = scan('food_pomegranate_01', (.100, -.040, S2), g2, (.35, .25, .6), .80); pB = scan('food_pomegranate_01', (.205, .055, S2), g2, (-.5, .6, 2.4), .86); pC = scan('food_pomegranate_01', (.105, .095, S2), g2, (.2, -.4, 4.), .74); vessel('plate', prof((.045, 0), (.050, .002), (.075, .006), (.088, .012)), .0028, .0035, (.262, -.075, S2), g2, 'china')
    hp = half_pom((.262, -.082, S2 + .0045), g2, Matrix.Rotation(.30, 3, 'Z') @ Matrix.Rotation(-.36, 3, 'X'), .80)
    for k in range(9): x, y = .262 + r.uniform(-.055, .055), -.125 + r.uniform(-.012, .012); q = merge('loose', [([Vector((x, y, S2 + .0085)) + Vector((math.sin(PI*i/8)*math.cos(2*PI*j/12)*.0033, math.sin(PI*i/8)*math.sin(2*PI*j/12)*.0033, math.cos(PI*i/8)*.0036)) for i in range(9) for j in range(12)], [(i*12+j, i*12+(j+1)%12, (i+1)*12+(j+1)%12, (i+1)*12+j) for i in range(8) for j in range(12)], 0)], M['aril'], g2); attr(q, 'tone', [r.random()] * 108)
    jar('jarB', (-.300, .000, S2), g2, .165, .046, 'brine', torshi, 3); jar('jarC', (-.195, .085, S2), g2, .150, .042, 'brine', torshi, 7); bottle('btM', (-.335, .130, S2), g2, .200, .034, 'juice', .62)
    drops('dropsA', [pA], 620, g2, .00045, .0030, 2); drops('dropsB', [pB], 260, g2, .0005, .0028, 3)
    jug = bpy.data.objects['jug']; drops('dropsJ', [jug], 520, g2, .0004, .0026, 4, keep=lambda p, n: Vector((p.x - J[0], p.y - J[1], 0)).normalized().dot(n) > .6 and p.z < S2 + .132 and p.y < J[1] + .02)
    # --- lower shelf: rack with two bottles, watermelon, mint glass
    ry = Matrix.Rotation(PI / 2, 3, 'X')
    for x, l, lv in ((-.334, 'juice', .72), (-.253, 'amber', .72), (-.171, 'juice', .72)): bottle('btR', (x, .125, S1 + .0122 + .0395), g1, .262, .0365, l, lv, ry)
    vessel('mplate', prof((.080, 0), (.086, .002), (.128, .007), (.150, .016)), .003, .004, (.055, .010, S1), g1, 'china'); melon((.055, -.030, S1 + .155), g1, .145, .034, .10, -.12); melon((.075, .040, S1 + .150), g1, .140, .030, -.06, -.16)
    vessel('mglass', prof((.029, 0), (.031, .003), (.033, .05), (.035, .100)), .002, .007, (.265, -.040, S1), g1, liquid='water', level=.062); mint('gmint', (.265, -.040, S1 + .012), g1, 11, .165, .052, 21); jar('jarD', (.340, .070, S1), g1, .150, .043, 'brine', torshi, 12)
    # --- crispers
    zc = .8695
    for i, (x, y, L, q) in enumerate(((-.30, -.10, .150, .1), (-.31, -.055, .160, -.08), (-.295, -.010, .145, .06), (-.31, .040, .155, 0), (-.13, -.105, .150, .25), (-.12, -.060, .150, .12), (-.29, -.08, .150, .3), (-.30, -.02, .155, -.12), (-.13, -.02, .15, -.1))): cucumber((x, y, zc + (.030 if i in (6, 7) else 0)), 'crisper', L, .0165 + r.uniform(-.001, .0015), q, r.uniform(-.012, .014), i)
    for x, y, z in ((-.11, .06, 0), (-.18, .09, 0), (-.05, .11, 0), (-.22, .16, 0)): scan('food_lime_01', (x, y, zc + z), 'crisper', (1.4, r.random() * 3, r.random() * 6), .85)
    bunch('herbA', (.055, -.085, zc + .004), (1, .12, 0), 'crisper', 34, .20, 5); bunch('herbB', (.070, -.020, zc + .012), (1, -.05, 0), 'crisper', 34, .21, 6)
    for x, y, z, k, s in ((.09, .10, 0, 'food_apple_01', .85), (.19, .11, 0, 'food_apple_01', .88), (.29, .10, 0, 'food_apple_01', .83), (.14, .185, 0, 'food_apple_01', .86), (.25, .19, 0, 'yellow_onion', 1.), (.34, .17, 0, 'yellow_onion', .95)): scan(k, (x, y, zc + z), 'crisper', (r.gauss(0, .3), r.gauss(0, .3), r.random() * 6), s)
    # --- doors
    y = -.222; bottle('bd1', (.095, y, .8878), 'doorR', .232, .034, 'juice', .60); bottle('bd2', (.175, y, .8878), 'doorR', .240, .034, 'amber', .62); bottle('bd3', (.255, y, .8878), 'doorR', .226, .034, 'juice', .55); jar('jd1', (.335, y, .8878), 'doorR', .130, .036, 'brine', torshi, 31)
    for i, x in enumerate((.090, .172, .254, .336)): jar('jd2%d' % i, (x, y, 1.1678), 'doorR', (.140, .120, .150, .120)[i], .036, ('amber', 'brine', 'juice', 'brine')[i], torshi if i in (1, 3) else None, 40 + i)
    eggs('doorR', 1.4628, .080, y)
    for i, x in enumerate((-.34, -.262, -.185, -.105)): scan(('lemon', 'food_lime_01', 'lemon', 'food_lime_01')[i], (x, y, .8748), 'doorL', (1.5, .2 * i, i * 1.7), .86)
    for i, x in enumerate((-.335, -.250, -.165, -.085)): jar('jl%d' % i, (x, y, 1.5728), 'doorL', (.120, .100, .125, .105)[i], (.036, .034, .036, .032)[i], ('juice', 'amber', 'brine', 'amber')[i], torshi if i == 2 else None, 50 + i)
    # --- freezer
    q = random.Random(2); merge('icecubes', [cube((Vector((q.uniform(-.325, -.16), q.uniform(-.205, .07), .535 + .030 * (i // 26) + q.uniform(-.004, .004))), None), .026, q) for i in range(156)], M['ice'], 'drawerU')
    def box(x0, x1, y0, y1, z0, z1, g, fill, n):
        tub('fbox', (x0, x1, y0, y1), z1, z0, .0018, M['poly'], g, 'z', r=.014, b=.010); slab('flid', (x0 - .003, x1 + .003, y0 - .003, y1 + .003), z1, z1 + .008, M['white'], g, 'z', b=.002, r=.016); P = []
        for i in range(n):
            c = Vector((q.uniform(x0 + .007, x1 - .007), q.uniform(y0 + .007, y1 - .007), q.uniform(z0 + .007, z1 - .012))); s = q.uniform(.0040, .0052); P.append(([c + Vector((math.sin(PI*a/6)*math.cos(2*PI*b/9), math.sin(PI*a/6)*math.sin(2*PI*b/9), math.cos(PI*a/6))) * s for a in range(7) for b in range(9)], [(a*9+b, a*9+(b+1)%9, (a+1)*9+(b+1)%9, (a+1)*9+b) for a in range(6) for b in range(9)], 0))
        o = merge('fill', P, M[fill], g)
        if fill == 'aril': attr(o, 'tone', [x for a in P for x in [q.random()] * len(a[0])])
    box(-.10, .10, -.235, -.075, .515, .590, 'drawerU', 'pea', 900); box(-.095, .095, -.230, -.080, .600, .665, 'drawerU', 'aril', 800); box(.125, .345, -.235, -.075, .515, .600, 'drawerU', 'aril', 1000); box(.128, .342, -.232, -.078, .606, .690, 'drawerU', 'pea', 900); box(.130, .340, -.052, .097, .586, .700, 'drawerU', 'aril', 900); box(-.096, .096, -.052, .097, .606, .712, 'drawerU', 'pea', 800); box(-.10, .10, -.055, .10, .515, .600, 'drawerU', 'aril', 700); box(.125, .345, -.055, .10, .515, .580, 'drawerU', 'pea', 900)
    box(-.35, -.13, -.235, -.05, .157, .250, 'drawerD', 'pea', 1000); box(-.10, .12, -.235, -.05, .157, .240, 'drawerD', 'aril', 1000); box(.15, .35, -.235, -.05, .157, .260, 'drawerD', 'pea', 900)
    # --- tumbler and falling cubes for the niche
    group('ice', parent='doorL'); vessel('tumbler', prof((.030, 0), (.0318, .003), (.0335, .05), (.0350, .110)), .0022, .009, (-.2425, -.326, 1.0866), 'doorL', seg=72)
    q = random.Random(6)
    for i in range(7):
        v, f, _ = cube((Vector(), Matrix.Identity(3)), .0215, q); o = mesh('drop%d' % i, v, f, M['ice'], wn=False); o.parent = GROUPS['doorL']; o.rotation_mode = 'QUATERNION'; o.hide_render = True
