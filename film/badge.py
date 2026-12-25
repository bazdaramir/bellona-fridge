"""Renders only the small piece of door around the wordmark, for pictures that already exist; web/tools/frames.mjs lays the pieces over them.
blender -b film/build/bellona-en.blend -P film/badge.py -- film_desktop turn_desktop stills ...   [-- frames 75,80_50]
-> renders/badge/<set>/<frame>.x<left>y<top>.png, twice the size of the picture. Finished pieces are skipped."""
import sys, os, glob, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import render, animate, materials, lib
from bpy_extras.object_utils import world_to_camera_view as wv
render.rebind(); sc = bpy.context.scene; a = args(); only = a[a.index('frames') + 1].split(',') if 'frames' in a else None; sets = a[:a.index('frames')] if 'frames' in a else a
OUT = os.environ.get('OUT', 'badge'); PAD, SPP = 14, 96; BOX = [(x, -.37, z) for x in (.150, .340) for z in (.890, .938)]
def box(W, H):
    """Pixel box around the wordmark, or None when it cannot be seen."""
    m = lib.GROUPS['doorR'].matrix_world; pv = Vector(lib.GROUPS['doorR']['pivot']); n = (m.to_3x3() @ Vector((0, -1, 0))).normalized(); c = m @ (Vector((.245, -.37, .914)) - pv)
    if n.dot((sc.camera.matrix_world.translation - c).normalized()) < .03: return None
    P = [wv(sc, sc.camera, m @ (Vector(p) - pv)) for p in BOX]
    if min(p.z for p in P) < .05: return None
    x0, x1, y0, y1 = min(p.x for p in P) * W, max(p.x for p in P) * W, (1 - max(p.y for p in P)) * H, (1 - min(p.y for p in P)) * H; return x0, y0, x1, y1
def piece(d, name, pose, W, H, blur):
    """pose(dt) puts the scene at the frame, dt frames later."""
    if glob.glob(os.path.join(d, name + '.x*')): return
    t = os.path.join(d, name + '.try'); tries = os.path.getsize(t) if os.path.exists(t) else 0; pad = PAD + 5 * (tries % 3); sc.cycles.seed = 7 + tries; sc.cycles.use_adaptive_sampling = tries < 2; sc.cycles.device = 'CPU' if tries > 1 else 'GPU'      # Cycles now and then hangs on one exact crop: after a stop the same frame gets another crop and seed, then the processor instead of the graphics chip
    b = []
    for dt in ((-.18, .18, 0) if blur else (0,)):
        pose(dt); bpy.context.view_layer.update(); q = box(W, H)
        if q: b.append(q)
    if not b: return
    x0 = max(0, int(min(q[0] for q in b)) - pad); y0 = max(0, int(min(q[1] for q in b)) - pad); x1 = min(W, int(max(q[2] for q in b)) + pad + 1); y1 = min(H, int(max(q[3] for q in b)) + pad + 1)
    if x1 - x0 < PAD + 2 or y1 - y0 < PAD + 2: return
    print('BOX', name, x0, y0, x1, y1, flush=True)
    if os.environ.get('DRY'): return
    r = sc.render; r.resolution_percentage = 200; r.use_border = r.use_crop_to_border = True; e = .25
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 * 2 + e) / W / 2, (x1 * 2 + e) / W / 2, ((H - y1) * 2 + e) / H / 2, ((H - y0) * 2 + e) / H / 2
    open(t, 'a').write('x'); render.shoot(os.path.join(d, '%s.x%dy%d.png' % (name, x0, y0))); os.remove(t)
LIST = os.environ.get('NAMES') and json.load(open(os.environ['NAMES']))       # on another computer: the names from a file, because the pictures are not there
def names(d): return LIST.get(d, []) if LIST else sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, 'renders', d, '*.png')) if '.part' not in p)
for s in sets:
    d = os.path.join(ROOT, 'renders', OUT, s); os.makedirs(d, exist_ok=True)
    if s == 'stills':
        for f in names('stills'):
            n, fmt = f.rsplit('-', 1)
            if n not in animate.STILLS or (only and f not in only): continue
            for act in list(bpy.data.actions): bpy.data.actions.remove(act)
            W, H = animate.FMT[fmt]; sc.frame_set(0); materials.finish(n[4:] if n.startswith('fin-') else 'cream'); animate.apply(animate.still(n, fmt)); render.setup(sc, 160, .015, W, H, False); piece(d, f, lambda dt: None, W, H, False)
        materials.finish('cream'); continue
    clip, fmt = s.split('_'); W, H = animate.CLIPS[clip][2] or animate.FMT[fmt]; n = animate.bake(clip, fmt); render.setup(sc, SPP, .02, W, H); todo = names('preview/' + s) + names('extra/' + s)
    for f in (only or todo):
        i, q = int(f[:4]), int(f[5:] or 0) / 100
        if clip == 'film' and (i + q) / (n - 1) < .1: continue                  # rendered whole with the new name
        tf = os.path.join(d, f + '.try'); nudge = .02 * os.path.getsize(tf) if os.path.exists(tf) else 0          # a hair later in time after a hang: not visible, but another scene for Cycles
        def pose(dt, t=i + q + nudge):
            t = clamp(t + dt, 0, n - 1); sc.frame_set(int(t), subframe=t - int(t))
        def ready(dt): pose(dt); (animate.levels(animate.state(clip, i + q, fmt, n)) if dt == 0 else None)
        piece(d, f, ready, W, H, True)
print('BADGE DONE', flush=True)
