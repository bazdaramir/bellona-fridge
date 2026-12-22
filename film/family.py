"""The rest of the family: washing machine, oven, rice cooker as silhouettes with one edge of light, in one wide scene.
blender -b --factory-startup -P film/family.py -- [preview]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import materials, light, render
bpy.ops.wm.read_factory_settings(use_empty=True); M = materials.build(); sc = bpy.context.scene; materials.finish('graphite'); pv = args() == ['preview']
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.016, .012, .010, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .12
mesh('floor', [(-9, -9, 0), (9, -9, 0), (9, 3.4, 0), (-9, 3.4, 0)], [(0, 1, 2, 3)], M['floor'], wn=False); mesh('wall', [(-9, 3.2, 0), (9, 3.2, 0), (9, 3.2, 6), (-9, 3.2, 6)], [(0, 1, 2, 3)], M['wall'], wn=False); E, B = M['enamel'], M['black_satin']; Y = Matrix.Rotation(PI / 2, 3, 'X')
def washer(x):
    slab('wb', (x - .30, x + .30, .02, .85), -.30, .30, E, b=.006, r=.012, holes=[((x - .205, x + .205, .235, .645), .2049)], n=14); slab('wt', (x - .30, x + .30, -.30, .30), .852, .876, E, None, 'z', b=.004, r=.010); slab('wp', (x - .27, x + .27, .725, .815), -.3015, -.295, M['display_glass'], b=.001, r=.008)
    lathe('ring', [(.175, .0), (.205, .0), (.228, .008), (.232, .020), (.226, .032), (.196, .038), (.178, .030)], M['bronze_z'], None, (x, -.296, .44), 96, rot=Y, close=True); lathe('door', [(0, .012), (.10, .016), (.176, .028), (.180, .020), (.10, -.03), (0, -.05)], M['display_glass'], None, (x, -.300, .44), 96, rot=Y); lathe('drum', [(.19, .02), (.20, -.30), (0, -.34)], M['steel_x'], None, (x, -.28, .44), 64, rot=Y); lathe('knob', [(0, .034), (.030, .033), (.034, .028), (.035, 0)], M['bronze_z'], None, (x + .19, -.3015, .77), 64, rot=Y)
def oven(x):
    slab('ob', (x - .30, x + .30, .30, .895), -.02, .30, B, b=.003, r=.006); slab('cab', (x - .2975, x + .2975, .06, .298), -.050, .30, E, b=.003, r=.006); slab('kick', (x - .285, x + .285, 0, .058), -.02, .29, B, b=.002, r=.004); slab('ctl', (x - .2975, x + .2975, .800, .893), -.045, -.02, E, b=.003, r=.005); slab('odisp', (x - .07, x + .07, .822, .872), -.0462, -.043, M['display_glass'], b=.0008, r=.005); slab('odoor', (x - .2975, x + .2975, .304, .796), -.050, -.02, E, b=.003, r=.006); slab('owin', (x - .235, x + .235, .372, .690), -.0515, -.046, M['display_glass'], b=.001, r=.012)
    rod('ohan', [(x - .24, -.052, .745), (x - .24, -.088, .745), (x + .24, -.088, .745), (x + .24, -.052, .745)], .008, M['bronze_x'], fillet=.012, res=10)
    for s in (-1, 1): lathe('ok', [(0, .030), (.018, .029), (.021, .025), (.022, 0)], M['bronze_z'], None, (x + s * .19, -.045, .847), 48, rot=Y)
def cooker(x):
    slab('tbl', (x - .42, x + .42, -.28, .30), .575, .600, B, None, 'z', b=.003, r=.010); slab('leg', (x - .40, x + .40, .06, .572), -.26, .28, E, b=.003, r=.006); slab('legk', (x - .38, x + .38, 0, .058), -.23, .27, B, b=.002, r=.004); z = .60; from food import prof
    lathe('cb', prof((.118, .004), (.140, .012), (.156, .055), (.160, .110), (.156, .160), (.150, .172)), E, None, (x, 0, z), 96); lathe('band', [(.151, .171), (.1545, .173), (.1545, .180), (.150, .182)], M['bronze_z'], None, (x, 0, z), 96); lathe('lid', prof((.151, .182), (.153, .195), (.140, .226), (.100, .246), (.045, .254), (0, .255)), E, None, (x, 0, z), 96); lathe('kn', prof((.012, .250), (.010, .262), (.022, .272), (.024, .280), (.015, .286), (0, .287)), M['bronze_z'], None, (x, 0, z), 48); slab('cp', (x - .040, x + .040, z + .045, z + .095), -.163, -.13, M['display_glass'], b=.002, r=.008)
    for s in (-1, 1): rod('ch', [(x + s * .150, 0, z + .135), (x + s * .186, 0, z + .135), (x + s * .186, 0, z + .115), (x + s * .154, 0, z + .115)], .007, B, fillet=.010, res=8)
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_width = 36; k = 3 if pv else 1; out = os.path.join(ROOT, 'renders', 'stills' + ('_pv' if pv else '')); os.makedirs(out, exist_ok=True)
washer(1.18); oven(0); cooker(-1.18)      # right to left, the reading order
for x in (1.18, 0, -1.18): light.area('e%.1f' % x, (x + .62, .72, 1.02), (x + .02, .02, .55), (.05, 1.0), light.WARM, 16, soft=(.4, .3)); light.area('g%.1f' % x, (x + .85, -.62, 1.15), (x + .12, -.28, .60), (.06, 1.1), light.RIM, 26, soft=(.5, .4)); light.area('f%.1f' % x, (x - 1.1, -1.9, 1.7), (x, -.3, .6), (.5, .9), light.WARM, 15, soft=(.5, .5)); light.area('t%.1f' % x, (x + .1, .75, 1.55), (x, .1, .7), (.7, .05), light.RIM, 18, soft=(.4, .4))
for n, lt in light.LIGHTS.items():
    if n[0] == 'g': lt[0].visible_glossy = False        # its slanted mirror image showed on the glass panels
nf = bpy.data.collections.new('nf'); nf.objects.link(bpy.data.objects['floor']); nf.collection_objects[0].light_linking.link_state = 'EXCLUDE'
for lt in light.LIGHTS.values(): lt[0].light_linking.receiver_collection = nf        # the lamps never show on the floor, the machines do
light.area('glow', (0, 1.9, .3), (0, 3.2, .9), (3.4, .3), (1., .55, .25), 7)
for f, (W, H), loc, at, L in (('desktop', (2400, 1000), (0, -6.2, 1.15), (0, 0, .60), 68), ('mobile', (1080, 1440), (0, -9.6, 1.35), (0, 0, .60), 158)):
    o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y'); render.setup(sc, 24 if pv else 160, .05 if pv else .012, W // k, H // k, False); render.shoot(os.path.join(out, 'family-%s.png' % f))
