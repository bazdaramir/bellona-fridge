"""Shared helpers. Units are metres: X right, Y depth (front is -Y), Z up. The machine is centred on x=0, y=0."""
import bpy, os, math, random, sys, json
from mathutils import Vector, Matrix, Quaternion, noise

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, 'film', 'build')
MODELS = os.path.join(ROOT, 'assets', 'models')
PI = math.pi

def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def smooth(x, a=0., b=1.): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)

GROUPS = {}
def group(name, pivot=(0, 0, 0), parent=None):
    """An empty that owns a set of parts. Meshes are written in machine coordinates and re-based on the pivot."""
    e = bpy.data.objects.new('G_' + name, None); bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = .05; piv = Vector(pivot)
    if parent: e.parent = GROUPS[parent]; e.location = piv - Vector(GROUPS[parent]['pivot'])
    else: e.location = piv
    e['pivot'] = tuple(piv); e['rest'] = tuple(e.location); GROUPS[name] = e; return e

def link(ob, g=None):
    bpy.context.scene.collection.objects.link(ob)
    if g:
        ob.parent = GROUPS[g]; p = Vector(GROUPS[g]['pivot'])
        ob.location = ob.location - p
    return ob

def mesh(name, V, F, mat, g=None, sm=True, wn=True, mats=None, fm=None):
    p = Vector(GROUPS[g]['pivot']) if g else Vector()
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(Vector(v) - p) for v in V], [], F); me.validate()
    for m in (mats or [mat]): me.materials.append(m)
    if fm:
        for pl, i in zip(me.polygons, fm): pl.material_index = i
    me.polygons.foreach_set('use_smooth', [sm] * len(me.polygons)); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if g: ob.parent = GROUPS[g]
    if wn and sm: m = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 90
    return ob

# ---------- rounded-rectangle lofts: every panel, tub, tray and bezel is one of these ----------
def rr(w, h, r, n=6):
    r = max(1e-5, min(r, w / 2 - 1e-5, h / 2 - 1e-5)); o = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); o.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return o

def place(axis, u, v, d):
    """(u, v) lie in the panel plane, d runs along the axis."""
    return {'y': (u, d, v), 'z': (u, v, d), 'x': (d, u, v)}[axis]

def loft(name, rect, rings, mat, g=None, axis='y', capA=True, capB=True, holes=(), closed=False, n=6, wn=True):
    """rect=(u0,u1,v0,v1). rings=[(inset, depth, corner radius)]. holes=[(rect, radius)] are cut straight through the caps and walled."""
    u0, u1, v0, v1 = rect; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; W, H = u1 - u0, v1 - v0
    V, F = [], []; N = 4 * (n + 1)
    for ins, d, r in rings: V += [place(axis, cu + a, cv + b, d) for a, b in rr(W - 2 * ins, H - 2 * ins, r, n)]
    R = len(rings)
    for i in range(R if closed else R - 1):
        j = (i + 1) % R
        for k in range(N): l = (k + 1) % N; F.append((i * N + k, i * N + l, j * N + l, j * N + k))
    from mathutils.geometry import tessellate_polygon
    def cap(i, flip):
        base = [Vector((V[i * N + k][0], V[i * N + k][1], V[i * N + k][2])) for k in range(N)]; ids = list(range(i * N, i * N + N))
        if not holes: F.append(tuple(ids[::-1] if flip else ids)); return
        d = rings[i][1]; loops = [base]
        for (h, hr) in holes:
            pts = rr(h[1] - h[0], h[3] - h[2], hr, n); hu, hv = (h[0] + h[1]) / 2, (h[2] + h[3]) / 2; s = len(V)
            V.extend(place(axis, hu + a, hv + b, d) for a, b in pts); ids += list(range(s, s + N)); loops.append([Vector(x) for x in V[s:s + N]][::-1]); ids[-N:] = ids[-N:][::-1]
            hs.setdefault((h, hr), []).append(s)
        for t in tessellate_polygon(loops): q = [ids[x] for x in t]; F.append(tuple(q))
    hs = {}
    if not closed:
        if capA: cap(0, True)
        if capB: cap(R - 1, False)
        for s in hs.values():
            if len(s) == 2:
                for k in range(N): l = (k + 1) % N; F.append((s[0] + k, s[1] + k, s[1] + l, s[0] + l))
    ob = mesh(name, V, F, mat, g, wn=wn)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # planar caps against walls of holes stay crisp
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40): e.smooth = False
    bm.to_mesh(ob.data); bm.free(); return ob

def bev(d0, d1, b=.003, r=.004, s=4, back=True, front=True):
    """Rings of a slab from depth d0 (front) to d1 with rounded edges of radius b."""
    q = 1 if d1 > d0 else -1; o = []
    if front: o += [(b * (1 - math.sin(PI/2 * i / s)), d0 + q * b * (1 - math.cos(PI/2 * i / s)), max(1e-4, r - b * (1 - math.sin(PI/2 * i / s)))) for i in range(s + 1)]
    else: o.append((0, d0, r))
    if back: o += [(b * (1 - math.cos(PI/2 * i / s)), d1 - q * b * (1 - math.sin(PI/2 * i / s)), max(1e-4, r - b * (1 - math.cos(PI/2 * i / s)))) for i in range(s + 1)]
    else: o.append((0, d1, r))
    return o

def slab(name, rect, d0, d1, mat, g=None, axis='y', b=.003, r=.004, back=True, front=True, holes=(), s=4, n=6):
    return loft(name, rect, bev(d0, d1, b, r, s, back, front), mat, g, axis, holes=holes, n=n)

def tub(name, rect, d0, d1, t, mat, g=None, axis='y', r=.03, b=None, lip=0., n=8, taper=0.):
    """Open box of wall thickness t: mouth at d0, floor at d1. lip>0 adds an outward flange."""
    q = 1 if d1 > d0 else -1; b = b or r; e = t * .45; o = []
    S = 5
    if lip: o += [(-lip, d0 + q * t, r + lip), (-lip, d0 + q * e, r + lip), (-lip + e, d0, r + lip), (-e, d0, r + e)]
    else: o += [(0, d0 + q * e, r), (e * .3, d0 + q * e * .3, r), (e, d0, r - e if r > e else r)]
    ti = t
    o += [(ti - e if not lip else e * .3, d0, max(1e-4, r - ti + e))] if not lip else []
    o += [(ti - e * .3, d0 + q * e * .3, max(1e-4, r - ti)), (ti, d0 + q * e, max(1e-4, r - ti))]
    inner = [(ti + taper + (b - t) * (1 - math.cos(PI/2 * i / S)), d1 - q * t - q * (b - t) * (1 - math.sin(PI/2 * i / S)), max(1e-4, r - ti)) for i in range(S + 1)]
    outer = [(taper + b * (1 - math.cos(PI/2 * i / S)), d1 - q * b * (1 - math.sin(PI/2 * i / S)), r) for i in range(S + 1)]
    rin = o + inner; ro = outer[::-1]
    # two skins: inside loft with floor, outside loft with floor, joined at the mouth
    a = loft(name, rect, rin, mat, g, axis, capA=False, n=n)
    z = loft(name + '_o', rect, ro + [o[0]], mat, g, axis, capB=False, n=n)
    return a, z

def ring(name, rect, prof, mat, g=None, axis='y', r=.01, n=6):
    """Closed profile [(inset, depth)] swept around a rounded rectangle: gaskets, bezels, trims."""
    return loft(name, rect, [(i, d, max(1e-4, r - i)) for i, d in prof], mat, g, axis, closed=True, n=n)

def lathe(name, prof, mat, g=None, at=(0, 0, 0), seg=48, wn=False, rot=None, mats=None, pm=None, close=False):
    """prof=[(radius, z)] revolved about Z."""
    V, F, fm = [], [], []; at = Vector(at); n = len(prof); R = rot or Matrix.Identity(3)
    for r, z in prof:
        for k in range(seg): a = 2 * PI * k / seg; V.append(at + R @ Vector((r * math.cos(a), r * math.sin(a), z)))
    for i in range(n if close else n - 1):
        j = (i + 1) % n
        for k in range(seg):
            l = (k + 1) % seg; F.append((i * seg + k, i * seg + l, j * seg + l, j * seg + k)); fm.append(pm[i] if pm else 0)
    ob = mesh(name, V, F, mat, g, wn=wn, mats=mats, fm=fm if pm else None)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(38): e.smooth = False
    bm.to_mesh(ob.data); bm.free(); return ob

def rod(name, pts, r, mat, g=None, cyclic=False, res=6, kind='POLY', caps=True, fillet=0.):
    """Round tube through points; fillet rounds the corners of a polyline."""
    P = [Vector(p) for p in pts]
    if fillet:
        o = [P[0]] if not cyclic else []
        rng = range(len(P)) if cyclic else range(1, len(P) - 1)
        for i in rng:
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, w = (a - b), (c - b); f = min(fillet, u.length * .49, w.length * .49); u.normalize(); w.normalize()
            p, q = b + u * f, b + w * f
            for k in range(7): t = k / 6; o.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
        P = o + ([P[-1]] if not cyclic else [])
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = caps; c.resolution_u = 8
    s = c.splines.new(kind); s.points.add(len(P) - 1); s.use_cyclic_u = cyclic; s.use_smooth = True
    piv = Vector(GROUPS[g]['pivot']) if g else Vector()
    for q, p in zip(s.points, P): q.co = (*(p - piv), 1)
    if kind == 'NURBS': s.order_u = 4; s.use_endpoint_u = True
    c.materials.append(mat); ob = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(ob)
    if g: ob.parent = GROUPS[g]
    return ob

def merge(name, parts, mat, g=None, mats=None):
    """parts=[(verts, faces, material index)] as one mesh."""
    V, F, fm = [], [], []
    for v, f, m in parts: k = len(V); V += v; F += [tuple(i + k for i in x) for x in f]; fm += [m] * len(f)
    return mesh(name, V, F, mat, g, wn=False, mats=mats, fm=fm if mats else None)

def boxpart(c, s, R=None):
    c = Vector(c); h = [x / 2 for x in s]; R = R or Matrix.Identity(3)
    V = [c + R @ Vector((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]

def outline(name, cmds, scale, origin, depth, mat, g=None, facing='-y'):
    """Font outlines (JSON path commands, y down) as an extruded curve in the XZ plane."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth; c.bevel_depth = 0; c.resolution_u = 10
    cur, sub = [], []
    for q in cmds:
        t = q['type']
        if t == 'M': cur = [[(q['x'], q['y'])] * 3]; sub.append(cur)
        elif t == 'L':
            a = cur[-1][1]; b = (q['x'], q['y']); cur[-1][2] = (lerp(a[0], b[0], 1/3), lerp(a[1], b[1], 1/3)); cur.append([(lerp(a[0], b[0], 2/3), lerp(a[1], b[1], 2/3)), b, b])
        elif t in 'QC':
            a = cur[-1][1]; b = (q['x'], q['y'])
            if t == 'Q': m = (q['x1'], q['y1']); h1 = tuple(lerp(a[i], m[i], 2/3) for i in (0, 1)); h2 = tuple(lerp(b[i], m[i], 2/3) for i in (0, 1))
            else: h1, h2 = (q['x1'], q['y1']), (q['x2'], q['y2'])
            cur[-1][2] = h1; cur.append([h2, b, b])
    for s in sub:
        s = [list(k) for k in s]
        if len(s) > 1 and (Vector(s[0][1]) - Vector(s[-1][1])).length < .5: s[0][0] = s[-1][0]; s.pop()
        sp = c.splines.new('BEZIER'); sp.bezier_points.add(len(s) - 1); sp.use_cyclic_u = True
        for bp, k in zip(sp.bezier_points, s):
            bp.handle_left_type = bp.handle_right_type = 'FREE'
            bp.handle_left, bp.co, bp.handle_right = [(p[0] * scale, -p[1] * scale, 0) for p in k]
    c.materials.append(mat); ob = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (PI / 2, 0, 0); piv = Vector(GROUPS[g]['pivot']) if g else Vector(); ob.location = Vector(origin) - piv
    if g: ob.parent = GROUPS[g]
    return ob
