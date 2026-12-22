"""Projects the display corners and the label points for every frame to web/src/track.json. No rendering.
blender -b film/build/bellona.blend -P film/track.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import render, animate, lib
from bpy_extras.object_utils import world_to_camera_view as wv
render.rebind(); sc = bpy.context.scene; out = {}
DISP = [('doorL', p) for p in ((-.3425, -.3714, 1.530), (-.1425, -.3714, 1.530), (-.1425, -.3714, 1.440), (-.3425, -.3714, 1.440))]
LAB = {'comp': ('comp', (.215, .235, .24)), 'coil': ('coil', (0, .3565, 1.45)), 'fan': ('fan', (0, .232, .90)), 'duct': ('duct', (0, .26, 1.60)), 'foam': ('foam', (.45, .0, 1.60))}
HIT = {'doors': ((-.455, -.37, 1.83), (.455, -.37, .80)), 'drawer': ((-.455, -.37, .796), (.455, -.37, .45)), 'niche': ((-.3425, -.37, 1.425), (-.1425, -.37, 1.075)), 'body': ((-.455, -.37, 1.83), (.455, -.37, 0))}
def uv(g, p, front=None):
    m = lib.GROUPS[g].matrix_world; c = wv(sc, sc.camera, m @ (Vector(p) - Vector(lib.GROUPS[g]['pivot']))); return [round(c.x, 5), round(1 - c.y, 5)]
def facing():
    m = lib.GROUPS['doorL'].matrix_world; n = (m.to_3x3() @ Vector((0, -1, 0))).normalized(); v = (sc.camera.matrix_world.translation - m @ (Vector((-.24, -.37, 1.48)) - Vector(lib.GROUPS['doorL']['pivot']))).normalized(); return round(n.dot(v), 3)
for clip, fmts in (('film', ('desktop', 'mobile')), ('doors', ('desktop', 'mobile'))):
    for f in fmts:
        sc.render.resolution_x, sc.render.resolution_y = animate.FMT[f]; n = animate.bake(clip, f); fr = []
        for i in range(n):
            sc.frame_set(i); r = {'d': sum((uv(*q) for q in DISP), []), 'f': facing()}
            if clip == 'film' and .58 <= i / (n - 1) <= .80: r['l'] = {k: uv(*q) for k, q in LAB.items()}
            fr.append(r)
        o = out.setdefault(clip, {})[f] = {'frames': fr}
        if clip == 'doors': sc.frame_set(0); o['hit'] = {k: [*uv('machine', a), *uv('machine', b)] for k, (a, b) in HIT.items()}
os.makedirs(os.path.join(ROOT, 'web', 'src'), exist_ok=True); json.dump(out, open(os.path.join(ROOT, 'web', 'src', 'track.json'), 'w'), separators=(',', ':')); print('TRACK ok', out['doors']['desktop']['hit'], out['doors']['mobile']['hit'], out['film']['desktop']['frames'][200].get('l'))
