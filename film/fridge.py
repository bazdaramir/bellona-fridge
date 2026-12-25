"""Body, doors, drawers, display, niche and the machinery behind. 0.91 x 0.74 x 1.83 m."""
from lib import *
from materials import M
HW, F, B, H = .455, -.37, .37, 1.83
GAP, CH = .002, .030                      # half of the 4 mm gap; width of the grip channel
DZ0, DZ1 = .800, 1.830                    # doors
UZ0, UZ1, LZ0, LZ1 = .450, .796, .092, .446  # freezer drawers
SEAM, DB, CF = -.340, -.302, -.290        # front slab / door back / case front
NI = (-.3425, -.1425, 1.075, 1.425)       # niche opening
DI = (-.3425, -.1425, 1.440, 1.530)       # display glass
FR = (-.405, .405, .845, 1.785)           # fridge opening
FZ = (-.405, .405, .118, .775)            # freezer opening
HINGE = .442

def gasket(name, rect, g):
    """Bellows profile: a folded rubber lip with a magnet bead, 11 mm deep."""
    p = [(0, DB), (.0005, DB + .003), (.0030, DB + .0042), (.0008, DB + .0056), (.0008, DB + .0100), (.0022, DB + .0114), (.0120, DB + .0114), (.0134, DB + .0100), (.0134, DB + .0056), (.0112, DB + .0042), (.0137, DB + .003), (.0142, DB)]
    ring(name, rect, p, M['gasket'], g, r=.012, n=5)

def contours(cmds):
    """Splits a path into shapes: each outer outline together with the holes inside it."""
    subs = []
    for q in cmds:
        if q['type'] == 'M': subs.append([])
        subs[-1].append(q)
    def pts(c): return [(q['x'], q['y']) for q in c if 'x' in q]
    def area(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
    A = [area(pts(c)) for c in subs]; sg = 1 if A[max(range(len(A)), key=lambda i: abs(A[i]))] > 0 else -1; out = [[c, list(c)] for c, a in zip(subs, A) if a * sg > 0]
    for c, a in zip(subs, A):
        if a * sg > 0: continue
        x, y = pts(c)[0]; best = [o for o in out if min(p[0] for p in pts(o[0])) < x < max(p[0] for p in pts(o[0])) and min(p[1] for p in pts(o[0])) < y < max(p[1] for p in pts(o[0]))]; min(best or out, key=lambda o: abs(area(pts(o[0]))))[1].extend(c)
    return [o[1] for o in out]

def wordmark(wide=.170, cx=.245, z=.905):
    """BELLONA, low on the right door: a shallow debossed recess with a bronze floor."""
    import bmesh, wordmark as W
    c, w = W.cmds(); sc = wide / w; E = M['enamel']; fr = bpy.data.objects['frontdoorR']; fr.modifiers.clear(); tools = bpy.data.collections.new('deboss')
    for q in c:
        for k in ('y', 'y1', 'y2'):
            if k in q: q[k] -= 100                       # baseline at 0
    for k, part in enumerate(contours(c)):
        cut = outline('wm%d' % k, part, sc, (cx - wide / 2, F, z), .0009, E, 'doorR'); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(cut.evaluated_get(bpy.context.evaluated_depsgraph_get())); co = bpy.data.objects.new('wmsolid', me); tools.objects.link(co); bpy.context.scene.collection.objects.link(co); co.matrix_world = cut.matrix_world.copy()
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        bo = fr.modifiers.new('deboss%d' % k, 'BOOLEAN'); bo.object = co; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'; cut.data.extrude = .00012; cut.location.y = F + .00076 - GROUPS['doorR']['pivot'][1]; cut.data.materials[0] = M['bronze_x']
    bpy.context.view_layer.update(); me2 = bpy.data.meshes.new_from_object(fr.evaluated_get(bpy.context.evaluated_depsgraph_get())); fr.modifiers.clear(); fr.data = me2
    for p in me2.polygons: p.use_smooth = abs(p.normal.y) < .9995
    fr.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True
    for o in list(tools.objects): bpy.data.objects.remove(o)
def relabel():
    """Swaps the name in a scene that is already built: a fresh right door front, then the wordmark."""
    for o in list(bpy.data.objects):
        if o.name == 'frontdoorR' or (o.name[:2] == 'wm' and o.name[2:].isdigit()): bpy.data.objects.remove(o)
    slab('frontdoorR', (GAP + CH, HW, DZ0, DZ1), F, SEAM, M['enamel'], 'doorR', back=False); wordmark()

def build():
    G = json.load(open(os.path.join(ROOT, 'assets', 'font', 'glyphs.json')))
    group('machine'); m = 'machine'
    for n in ('shell', 'foam', 'liner', 'freezer', 'duct', 'shelf1', 'shelf2', 'shelf3', 'crisper', 'evap', 'coil', 'comp', 'base'): group(n, parent=m)
    group('fan', (0, .232, .835), m); group('fanb', (0, .232, .835), 'fan'); group('cfan', (-.12, .235, .215), 'comp')
    group('xL', parent=m); group('xR', parent=m); group('xU', parent=m); group('xD', parent=m)
    group('doorL', (-HINGE, -.318, 0), 'xL'); group('doorR', (HINGE, -.318, 0), 'xR'); group('flap', (-.024, -.2995, 0), 'doorL')
    group('drawerU', parent='xU'); group('drawerD', parent='xD')
    E = M['enamel']
    # ---------------- doors
    for s, g in ((-1, 'doorL'), (1, 'doorR')):
        o, i, c = s * HW, s * GAP, s * (GAP + CH); R = lambda a, b: (min(a, b), max(a, b))
        hl = [(NI, .012)] if s < 0 else []
        slab('front' + g, (*R(o, c), DZ0, DZ1), F, SEAM, E, g, back=False, holes=hl)
        slab('body' + g, (*R(o, i), DZ0, DZ1), SEAM, DB, E, g, front=False, b=.002, holes=hl)
        # bronze: back of the grip channel and the wall the fingers pull on
        slab('grip' + g, (*R(c, i), DZ0 + .001, DZ1 - .001), SEAM - .0012, SEAM + .002, M['bronze_z'], g, b=.0005, r=.0006)
        x = R(c, c - s * .0012); slab('pull' + g, (*x, DZ0 + .002, DZ1 - .002), F + .0032, SEAM, M['bronze_z'], g, b=.0004, r=.0005)
        # inner pan with a raised dyke that carries the bins
        a, b_ = R(o - s * .016, i + s * .012)
        inner = slab('pan' + g, (a, b_, DZ0 + .016, DZ1 - .014), DB + .0045, DB - .001, M['liner'], g, b=.002, r=.01, back=False, holes=hl)
        gasket('seal' + g, (*R(o - s * .005, i + s * .002), DZ0 + .005, DZ1 - .004), g)
        a, b_ = R(s * .392, s * .036); dy = [(0, DB + .003), (.001, -.272), (.004, -.266), (.009, -.264), (.015, -.264), (.020, -.266), (.024, -.274), (.030, DB + .006), (.033, DB + .003)]
        ring('dyke' + g, (a, b_, .862, 1.770), dy, M['liner'], g, r=.030, n=8)
        # hinges: plate on the case, knuckle on the axis, leaf on the door
        for z, q in ((DZ1 + .0005, 1), (DZ0 - .0035, 1)):
            slab('leaf' + g, (*R(s * .400, s * .452), -.333, -.300), z, z + .003, M['steel_x'], g, 'z', b=.0006, r=.006)
        lathe('pin' + g, [(0, DZ1 + .0035), (.0075, DZ1 + .0035), (.0075, DZ1 + .012), (.006, DZ1 + .0135), (0, DZ1 + .0135)], M['steel_z'], g, (s * HINGE, -.318, 0), 24)
        slab('hbracket', (*R(s * .330, s * .4535), -.333, -.215), DZ1 + .0135, DZ1 + .0165, M['steel_x'], 'shell', 'z', b=.0008, r=.010)
        slab('hblock', (*R(s * .345, s * .425), -.285, -.222), DZ1 - .002, DZ1 + .0135, M['grey_plastic'], 'shell', 'z', b=.002, r=.008)
        for k in (.36, .41): lathe('screw', [(0, .0032), (.0035, .003), (.0045, .0015), (.0045, 0)], M['steel_z'], 'shell', (s * k, -.250, DZ1 + .0165), 16)
    slab('flap', (-.024, .024, DZ0 + .05, DZ1 - .05), -.2895, -.279, M['liner'], 'flap', b=.003, r=.004); slab('flapst', (-.019, .019, DZ0 + .055, DZ1 - .055), -.2903, -.289, M['steel_z'], 'flap', b=.0004, r=.003)
    wordmark()
    # ---------------- display and niche
    g = 'doorL'; slab('display', DI, F - .0014, F + .002, M['display_glass'], g, b=.0012, r=.010)
    ring('dispgap', DI, [(-.0009, F + .0002), (-.0009, F - .0004), (.0004, F - .0004), (.0004, F + .0002)], M['black_satin'], g, r=.0108)
    k = G['four']; s = .040 / (k['box']['y2'] - k['box']['y1']); cx = (DI[0] + DI[1]) / 2; cz = (DI[2] + DI[3]) / 2; yy = F - .0015
    outline('ui_num', k['cmds'], s, (cx + .046 - (k['box']['x2'] + k['box']['x1']) / 2 * s, yy, cz - .020), .00004, M['ui'], g)
    k = G['deg']; s = .021 / (k['box']['x2'] - k['box']['x1']); outline('ui_deg', k['cmds'], s, (cx + .001 - k['box']['x1'] * s - .004, yy, cz - .008), .00004, M['ui'], g)
    for i in range(8): slab('ui_dot%d' % i, (cx - .070, cx - .070 + (.018 if i == 4 else .011), cz - .0215 + i * .006, cz - .0207 + i * .006), yy, yy + .0002, M['ui' if i == 4 else 'ui_dim'], g, b=.00005, r=.0003, s=1, n=2)
    tub('niche', NI, F + .0008, -.283, .0016, M['niche'], g, r=.012, b=.010)
    ring('nichetrim', NI, [(-.0016, F + .0006), (-.0016, F - .0010), (-.0008, F - .0016), (.0012, F - .0016), (.0020, F - .0008), (.0020, F + .006)], M['bronze_x'], g, r=.0136, n=8)
    tub('bulge', (NI[0] - .012, NI[1] + .012, NI[2] - .012, 1.545), DB, -.262, .003, M['liner'], g, r=.020, b=.012)
    nx = (NI[0] + NI[1]) / 2; ny = -.326
    lathe('spout', [(.0, 1.4235), (.024, 1.4235), (.024, 1.399), (.0215, 1.392), (.0185, 1.392), (.0185, 1.42), (0, 1.42)], M['black_satin'], g, (nx, ny, 0), 40); lathe('nozzle', [(0, 1.4235), (.006, 1.4235), (.006, 1.400), (.0045, 1.396), (.003, 1.396), (.003, 1.41)], M['chrome'], g, (nx + .045, ny, 0), 24)
    slab('paddle', (nx - .017, nx + .017, 1.300, 1.388), -.293, -.2895, M['black_satin'], g, b=.0012, r=.006); slab('nled', (NI[0] + .02, NI[1] - .02, -.300, -.296), 1.4225, 1.4215, M['niche_led'], g, 'z', b=.0002, r=.0005)
    slab('tray', (NI[0] + .004, NI[1] - .004, F + .006, -.287), 1.0775, 1.0835, M['black_satin'], g, 'z', b=.001, r=.008)
    P = [];  [P.append((*boxpart((NI[0] + .016 + i * .0084, -.327, 1.0845), (.0022, .070, .0022)), 0)) for i in range(21)]; merge('grille', P, M['steel_x'], g)
    # ---------------- freezer drawers: front, rails, basket
    for g, z0, z1, yb, bz1 in (('drawerU', UZ0, UZ1, .135, .705), ('drawerD', LZ0, LZ1, .040, .385)):
        slab('front' + g, (-HW, HW, z0, z1 - CH), F, SEAM, E, g, back=False); slab('body' + g, (-HW, HW, z0, z1), SEAM, DB, E, g, front=False, b=.002)
        slab('grip' + g, (-HW + .001, HW - .001, z1 - CH, z1 - .0006), SEAM - .0012, SEAM + .002, M['bronze_x'], g, b=.0005, r=.0006); slab('pull' + g, (-HW + .002, HW - .002, z1 - CH, z1 - CH + .0012), F + .0032, SEAM, M['bronze_x'], g, b=.0004, r=.0005)
        slab('pan' + g, (-HW + .016, HW - .016, z0 + .014, z1 - .014), DB + .0045, DB - .001, M['liner'], g, b=.002, r=.01, back=False); gasket('seal' + g, (-HW + .005, HW - .005, z0 + .003, z1 - .003), g)
        slab('plug' + g, (-.386, .386, z0 + .040, z1 - .040), -.268, DB, M['liner'], g, b=.012, r=.02, back=False)
        for s in (-1, 1): slab('rail' + g, (min(s * .383, s * .3865), max(s * .383, s * .3865), z0 + .070, z0 + .100), -.27, yb, M['steel_x'], g, b=.0008, r=.003); slab('railfix' + g, (min(s * .392, s * .404), max(s * .392, s * .404), z0 + .062, z0 + .108), -.265, yb, M['steel_x'], 'freezer', b=.001, r=.003)
        basket('basket' + g, (-.374, .374, -.255, yb), z0 + .058, bz1, g)
    # ---------------- case: skin, foam, liners
    sk = (-HW, HW, .086, 1.828)
    ring('skin', sk, [(b, d) for b, d, _ in bev(CF, .345, .003, .004)] + [(.0012, .3435), (.0012, CF + .02), (.014, CF + .02), (.014, CF)], E, 'shell', r=.004)
    slab('backpan', (-.4535, .4535, .32, 1.826), .3425, .3445, M['galv'], 'shell', b=.0004, r=.004); slab('bottom', (-.452, .452, -.27, .34), .086, .0885, M['galv'], 'shell', 'z', b=.0005, r=.003)
    P = [];  [P.append((*boxpart((x, .3435, z), (.075, .0015, .0045)), 0)) for x in (-.36, -.24, -.12, 0, .12, .24, .36) for z in [.105 + .011 * i for i in range(19)]]; merge('louvre', P, M['paint_black'], 'shell')
    P = [(*boxpart((0, .3435, .098), (.90, .0015, .02)), 0), (*boxpart((0, .3435, .316), (.90, .0015, .018)), 0)] + [(*boxpart((x, .3435, .207), (.03, .0015, .21)), 0) for x in (-.438, -.30, -.18, -.06, .06, .18, .30, .438)]; merge('louvreframe', P, M['galv'], 'shell')
    sm = dict(r=.022, b=.03)
    tub('foamF', (-.450, .450, .806, 1.822), CF + .024, .335, .0408, M['foam'], 'foam', **sm); tub('foamZ', (-.450, .450, .094, .803), CF + .024, .1925, .0408, M['foam'], 'foam', **sm)
    tub('linerF', FR, CF + .001, .285, .0022, M['liner'], 'liner', r=.026, b=.03, lip=.034); tub('linerZ', FZ, CF + .001, .150, .0022, M['liner'], 'freezer', r=.026, b=.03, lip=.018)
    slab('divider', (-.402, .402, .436, .458), CF + .006, .140, M['liner'], 'freezer', b=.004, r=.006)
    # ---------------- base
    g = 'base'; slab('plinth', (-.437, .437, .024, .086), -.325, .33, M['black_satin'], g, b=.002, r=.004)
    P = [];  [P.append((*boxpart((-.40 + i * .0125, -.3262, .055), (.0045, .003, .030)), 0)) for i in range(65)]; merge('vents', P, M['rubber'], g)
    for x in (-.40, .40):
        for y in (-.29, .29): lathe('foot', [(0, 0), (.021, 0), (.022, .002), (.022, .008), (.020, .010), (.006, .011), (.006, .026)], M['rubber'], g, (x, y, 0), 28); lathe('nut', [(.006, .017), (.0105, .017), (.0105, .022), (.006, .022)], M['steel_z'], g, (x, y, 0), 6)
    machinery()

def basket(name, rect, z0, z1, g):
    x0, x1, y0, y1 = rect; i = .0
    for k, z in enumerate((z1, (z0 + z1) / 2, z0 + .002)):
        r = .0036 if k == 0 else .0022; rod(name + 'r%d' % k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], r, M['steel_x'], g, cyclic=True, res=4, fillet=.02)
    n = 34
    for a in range(n + 1): x = lerp(x0 + .02, x1 - .02, a / n); rod(name + 'x', [(x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)], .0014, M['steel_x'], g, res=2, fillet=.012)
    n = 9
    for a in range(n + 1): y = lerp(y0 + .02, y1 - .02, a / n); rod(name + 'y', [(x0, y, z1), (x0, y, z0 + .002), (x1, y, z0 + .002), (x1, y, z1)], .0014, M['steel_x'], g, res=2, fillet=.012)

def fan(g, c, R, axis='y', blades=7, mat='grey_plastic'):
    c = Vector(c); P = []
    for b in range(blades):
        a0 = 2 * PI * b / blades; V, Fc = [], []; nr, na = 7, 7
        for i in range(nr):
            r = lerp(.24, .97, i / (nr - 1)) * R; tw = lerp(.95, .50, i / (nr - 1)); ch = lerp(.52, .74, i / (nr - 1)) * R
            for j in range(na):
                t = j / (na - 1) - .5; u = ch * t; a = a0 + u * math.cos(tw) / r + .25 * (i / (nr - 1)); d = u * math.sin(tw) + .05 * R * math.cos(PI * t); V.append(c + Vector((r * math.cos(a), d, r * math.sin(a))))
        for i in range(nr - 1):
            for j in range(na - 1): k = i * na + j; Fc.append((k, k + 1, k + na + 1, k + na))
        P.append((V, Fc, 0))
    o = merge('blades', P, M[mat], g); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .0016
    Q = Matrix.Rotation(PI / 2, 3, 'X'); lathe('hub', [(0, -.016), (.20 * R, -.016), (.25 * R, -.010), (.26 * R, .012), (0, .012)], M[mat], g, c, 32, rot=Q)

def machinery():
    al, cu, bk, cg = M['alu'], M['copper'], M['paint_black'], M['coil_paint']
    # air duct on the back wall of the fridge
    slab('ductface', (-.115, .115, .905, 1.735), .258, .285, M['liner'], 'duct', b=.007, r=.018, back=False)
    for i, z in enumerate((1.00, 1.18, 1.24, 1.42, 1.48, 1.655)): slab('vent%d' % i, (-.080, .080, z, z + .012), .2574, .262, M['rubber'], 'duct', b=.001, r=.0055, back=False); slab('ventlip%d' % i, (-.084, .084, z + .013, z + .0145), .2535, .260, M['liner'], 'duct', b=.0005, r=.0007)
    slab('ductline', (-.0005, .0005, .93, 1.71), .2572, .259, M['steel_z'], 'duct', b=.0002, r=.0003)
    tub('ductback', (-.10, .10, .80, 1.74), .292, .330, .002, M['white'], 'foam', r=.015, b=.012)
    # evaporator: fin stack with a serpentine tube, behind the freezer
    P = [];  [P.append((*boxpart((-.27 + i * .0062, .205, .62), (.0005, .058, .215)), 0)) for i in range(88)]; merge('fins', P, M['frosted_alu'], 'evap')
    pts = []
    for i in range(7): z = .53 + i * .030; y = .190 if i % 2 else .220; e = (-1, 1) if i % 2 == 0 else (1, -1); pts += [(e[0] * .292, y, z), (e[1] * .292, y, z)]
    rod('evtube', pts + [(.292, .220, .77), (.24, .220, .79)], .0042, al, 'evap', fillet=.014)
    for x in (-.276, .276): slab('evend', (min(x, x + .002), max(x, x + .002), .505, .735), .172, .238, al, 'evap', b=.0004, r=.004)
    slab('heater', (-.27, .27, .492, .497), .196, .214, M['steel_x'], 'evap', b=.001, r=.002); slab('evpan', (-.295, .295, .474, .480), .168, .244, al, 'evap', b=.001, r=.002)
    # evaporator fan in a square shroud
    slab('shroud', (-.085, .085, .752, .918), .218, .246, M['black_satin'], 'fan', b=.003, r=.012, holes=[((-.0705, .0705, .7645, .9055), .0704)], n=10); fan('fanb', (0, .232, .835), .066)
    for a in range(3): t = a * 2 * PI / 3 + .4; rod('strut', [(0, .2475, .835), (.072 * math.cos(t), .2475, .835 + .072 * math.sin(t))], .002, M['black_satin'], 'fan')
    # condenser: wire on tube, flat against the back
    pts = []
    for i in range(15): z = .42 + i * .092; s = 1 if i % 2 else -1; pts += [(s * .40, .3565, z), (-s * .40, .3565, z)]
    rod('ctube', pts, .0027, cg, 'coil', fillet=.045, res=5)
    P = [];  [P.append((*boxpart((-.375 + i * .0125, y, 1.064), (.0014, .0014, 1.33)), 0)) for i in range(61) for y in (.3528, .3602)]; merge('cwire', P, cg, 'coil')
    for x in (-.41, .41):
        for z in (.55, 1.06, 1.58): slab('cclip', (x - .012, x + .012, z - .009, z + .009), .3445, .362, M['grey_plastic'], 'coil', b=.002, r=.004)
    # compressor: welded pot with seam, feet, terminal box, copper lines
    c = (.215, .235, 0); pr = [(0, .118)] + [(.088 * math.sin(a), .150 - .032 * math.cos(a)) for a in [PI/2 * i / 8 for i in range(1, 9)]] + [(.090, .186), (.0965, .188), (.0965, .193), (.090, .195)] + [(.088 * math.cos(a), .232 + .046 * math.sin(a)) for a in [PI/2 * i / 10 for i in range(11)]]
    lathe('pot', pr, bk, 'comp', c, 72)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe('grom', [(.004, .0895), (.014, .0895), (.014, .100), (.011, .103), (.014, .106), (.014, .116), (.004, .116)], M['rubber'], 'comp', (c[0] + sx * .083, c[1] + sy * .070, 0), 24); lathe('bolt', [(0, .124), (.007, .124), (.007, .1185), (.010, .1185), (.010, .116), (0, .116)], M['steel_z'], 'comp', (c[0] + sx * .083, c[1] + sy * .070, 0), 6)
    slab('plate', (c[0] - .105, c[0] + .105, c[1] - .088, c[1] + .088), .1165, .1195, bk, 'comp', 'z', b=.0008, r=.018); slab('term', (.102, .134, .165, .225), .200, .262, M['grey_plastic'], 'comp', b=.003, r=.006)
    a = (.215, .235); rod('dis', [(a[0] - .03, a[1] + .05, .270), (a[0] - .03, a[1] + .05, .318), (-.02, .300, .318), (-.02, .325, .318), (-.02, .3565, .345), (-.40, .3565, .375), (-.40, .3565, .42)], .0034, cu, 'comp', fillet=.018)
    rod('suc', [(a[0] + .035, a[1] + .045, .268), (a[0] + .035, a[1] + .045, .345), (.33, .285, .345), (.33, .285, .47), (.33, .220, .60), (.292, .220, .77)], .0046, cu, 'comp', fillet=.022)
    cap = [(-.28 + .0 + .028 * math.cos(i * .45), .285 + .010 * math.sin(i * .11), .235 + .028 * math.sin(i * .45)) for i in range(56)]; rod('capil', [(-.40, .330, .345), (-.33, .300, .30)] + cap + [(-.20, .285, .36), (-.292, .205, .47), (-.292, .220, .53)], .0013, cu, 'comp', kind='NURBS', res=4)
    lathe('drier', [(0, -.055), (.004, -.055), (.005, -.046), (.0125, -.038), (.0125, .038), (.005, .046), (.004, .055), (0, .055)], cu, 'comp', (-.355, .300, .300), 28, rot=Matrix.Rotation(.9, 3, 'Y'))
    slab('cfanframe', (-.205, -.035, .130, .300), .222, .250, M['black_satin'], 'comp', b=.003, r=.012, holes=[((-.1905, -.0495, .1445, .2855), .0704)], n=10); fan('cfan', (-.12, .235, .215), .066, blades=5)
    tub('drip', (-.38, .09, .15, .335), .124, .096, .002, M['grey_plastic'], 'comp', 'z', r=.02, b=.012)
    for i, k in enumerate(('red', 'blue', 'yellow', 'brown', 'blue')): d = i * .0042; rod('w' + k, [(.110, .180 + d, .255), (.06, .185 + d, .30 + d), (-.02, .20 + d, .335 - d), (-.10, .235 + d, .345 + d), (-.12, .240 + d, .300)], .0017, M['wire_' + k], 'comp', kind='NURBS', res=3)
    for i, k in enumerate(('red', 'yellow', 'brown')): d = i * .0042; rod('wu' + k, [(-.02, .20 + d, .335), (.05 + d, .26, .42), (.08 + d, .262, .60), (.06 + d, .262, .78), (.03, .245, .835)], .0016, M['wire_' + k], 'comp', kind='NURBS', res=3)
    slab('pcb', (-.34, -.22, 1.795, 1.812), .15, .27, M['grey_plastic'], 'foam', b=.002, r=.004)
