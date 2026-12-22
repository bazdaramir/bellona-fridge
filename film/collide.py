"""No part may pass through another: BVH overlap between moving groups over the door, drawer and exploded moves.
blender -b film/build/bellona.blend -P film/collide.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, render, animate, lib
from mathutils.bvhtree import BVHTree
render.rebind(); G = lib.GROUPS; SKIP = ('stream', 'gask', 'mist', 'ice', 'cube', 'pipe', 'wire')
def top(o):
    while o.parent and not o.name.startswith('G_'): o = o.parent
    return o.name[2:]
parts = {}
for o in bpy.data.objects:
    if o.type == 'MESH' and not any(s in o.name.lower() for s in SKIP) and o.parent: parts.setdefault(top(o), []).append(o)
print('GROUPS', {k: len(v) for k, v in parts.items()})
def tree(k):
    dg = bpy.context.evaluated_depsgraph_get(); V = []; F = []; W = []
    for o in parts[k]:
        n = len(V); m = o.data; V += [o.matrix_world @ v.co for v in m.vertices]
        for p in m.polygons: F.append([n + i for i in p.vertices]); W.append(o.name)
    return BVHTree.FromPolygons(V, F, epsilon=0.), W
def hits(a, b, T): r = T[a][0].overlap(T[b][0]); return len(r), sorted({(T[a][1][i], T[b][1][j]) for i, j in r})[:4]
mov = ['doorL', 'doorR', 'drawerU', 'drawerD']; keys = [k for k in parts if k not in ('machine', 'dyn')]; bad = {}
SEL = lib.args(); print('POSES', SEL or 'all')
for name, s in [x for x in [('closed', {}), ('d20', dict(dL=.05, dR=.03)), ('d50', dict(dL=.25, dR=.2)), ('d80', dict(dL=.6, dR=.5)), ('open', dict(dL=1, dR=1)), ('u50', dict(dU=.5)), ('u100', dict(dU=1)), ('ex20', dict(ex=.35)), ('ex50', dict(ex=.55)), ('ex80', dict(ex=.8)), ('ex100', dict(ex=1))] if not SEL or x[0] in SEL]:
    animate.apply(dict(animate.BASE, cam=animate.cam_front('desktop'), **s)); bpy.context.view_layer.update(); T = {k: tree(k) for k in keys}
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            n, w = hits(a, b, T)
            if n: bad.setdefault((a, b), []).append((name, n, w[0]))
for k, v in bad.items(): print('HIT', k, v[:12])
print('CHECKED', len(keys), 'groups')
