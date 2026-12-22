"""Studio, inside light and mist. Energies are set per frame by animate.py through LIGHTS."""
from lib import *
from materials import M
LIGHTS = {}; MIST = os.path.join(ROOT, 'assets', 'mist', 'data', 'fluid_data_%04d.vdb'); MIST_N = 130
def area(name, loc, target, size, col, e, parent=None, soft=None, spread=PI, spec=1.):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = size; L.color = col; L.energy = e; L.spread = spread; L.specular_factor = spec; L['e0'] = e
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); d = Vector(target) - Vector(loc); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y'); o.location = loc
    if parent: o.parent = GROUPS[parent]; o.location = Vector(loc) - Vector(GROUPS[parent]['pivot'])
    if soft:   # feathered softbox: gradient across the two axes, like a grid with a scrim
        L.use_nodes = True; t = L.node_tree; em = t.nodes['Emission']; g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Parametric'], s.inputs[0]); fs = []
        for i, k in enumerate(soft):
            a = t.nodes.new('ShaderNodeMath'); a.operation = 'PINGPONG'; a.inputs[1].default_value = .5; t.links.new(s.outputs[i], a.inputs[0]); m = t.nodes.new('ShaderNodeMapRange'); m.interpolation_type = 'SMOOTHSTEP'; m.inputs[1].default_value = 0; m.inputs[2].default_value = max(.001, k); t.links.new(a.outputs[0], m.inputs[0]); fs.append(m.outputs[0])
        p = t.nodes.new('ShaderNodeMath'); p.operation = 'MULTIPLY'; t.links.new(fs[0], p.inputs[0]); t.links.new(fs[1], p.inputs[1]); t.links.new(p.outputs[0], em.inputs[1])
    LIGHTS[name] = (o, e); return o

WARM, RIM, COOL = (1., .915, .815), (1., .43, .13), (.84, .93, 1.)
def build():
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.016, .012, .010, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .25
    mesh('floor', [(-9, -9, 0), (9, -9, 0), (9, 3.4, 0), (-9, 3.4, 0)], [(0, 1, 2, 3)], M['floor'], wn=False); mesh('wall', [(-9, 3.2, 0), (9, 3.2, 0), (9, 3.2, 6), (-9, 3.2, 6)], [(0, 1, 2, 3)], M['wall'], wn=False)
    # outside: two tall strips for the edges, one feathered key, one warm rim, a whisper on the wall
    area('edgeL', (-1.75, -1.15, 1.25), (-.35, -.2, 1.0), (.16, 2.5), WARM, 70, soft=(.35, .25))
    area('edgeR', (1.95, -.75, 1.25), (.35, -.2, 1.0), (.12, 2.5), WARM, 55, soft=(.35, .25))
    area('key', (-1.75, -1.75, 2.05), (-.25, -.3, 1.25), (.50, 1.5), WARM, 150, soft=(.5, .5), spread=math.radians(115))
    # cards that exist only to be seen in the lacquer: one for the three-quarter pose, one high behind the front camera
    area('cardT', (2.90, -2.42, 1.95), (.1, -.25, 1.25), (.80, 2.6), WARM, 66, soft=(.5, .45)); area('cardF', (.80, -8.8, .95), (.1, -.3, 1.2), (1.35, 2.5), WARM, 95, soft=(.5, .5))
    for n in ('cardT', 'cardF', 'edgeL', 'edgeR'): LIGHTS[n][0].visible_diffuse = False
    area('rim', (1.55, 1.75, 1.75), (.15, .1, 1.05), (.35, 2.4), RIM, 210, soft=(.3, .2)); area('rim2', (-1.75, 1.9, 1.6), (-.2, .1, 1.0), (.22, 2.3), RIM, 95, soft=(.3, .2))
    area('top', (0, .2, 2.9), (0, 0, 1.8), (1.4, .5), WARM, 9, soft=(.4, .4)); area('wallglow', (.5, 1.9, .35), (.3, 3.2, 1.1), (1.8, .3), (1., .55, .25), 3)
    # inside: strips along the walls and ceiling of the liner
    for s in (-1, 1): area('in%d' % s, (s * .398, -.224, 1.33), (s * .10, .06, 1.33), (.014, .80), COOL, 4.6, 'liner')
    area('intop', (0, -.205, 1.778), (0, .02, 1.2), (.66, .014), COOL, 5.5, 'liner'); area('infz', (0, -.218, .768), (0, -.20, .4), (.60, .014), COOL, 3, 'freezer')
    area('drawglow', (0, -.262, .752), (0, .02, .60), (.62, .012), COOL, 1.5, 'drawerU'); area('inniche', (-.2425, -.310, 1.4205), (-.2425, -.325, 1.1), (.14, .008), COOL, 3., 'doorL'); area('dispglow', (-.2425, -.376, 1.485), (-.2425, -1.2, 1.35), (.13, .05), COOL, .05, 'doorL')
    # the rims would show up as two lamps in the polished floor, so the floor does not receive them
    c = bpy.data.collections.new('no_rim'); c.objects.link(bpy.data.objects['floor']); c.collection_objects[0].light_linking.link_state = 'EXCLUDE'
    for n in ('rim', 'rim2', 'edgeL', 'edgeR'): LIGHTS[n][0].light_linking.receiver_collection = c
    n = bpy.data.collections.new('no_card'); [n.objects.link(o) for o in bpy.data.objects if o.name == 'floor' or (o.name.startswith('niche') and 'trim' not in o.name and 'led' not in o.name)]
    for l in n.collection_objects: l.light_linking.link_state = 'EXCLUDE'
    LIGHTS['cardF'][0].light_linking.receiver_collection = n
    n2 = bpy.data.collections.new('no_key'); [n2.objects.link(o) for o in n.objects if o.name != 'floor']
    for l in n2.collection_objects: l.light_linking.link_state = 'EXCLUDE'
    LIGHTS['key'][0].light_linking.receiver_collection = n2        # a dark niche lets the falling ice read
    # what pours out of the open cabinet: floor, mist and the backs of the doors
    area('spill', (0, -.240, 1.30), (0, -1.25, 1.30), (.76, .85), COOL, 60, 'liner', soft=(.3, .3)); LIGHTS['spill'][0].visible_glossy = LIGHTS['spill'][0].visible_transmission = False
    # line of light in the door gaps, for the ending
    for n, r_ in (('v', (-.0018, .0018, .8015, 1.829)), ('h', (-.4535, .4535, .7965, .7995))): slab('crack' + n, r_, -.3425, -.3395, M['crack'], 'machine', b=.0002, r=.0003, s=1, n=2)

def mist():
    v = bpy.data.volumes.new('mist'); v.filepath = MIST % 60; o = bpy.data.objects.new('mist', v); bpy.context.scene.collection.objects.link(o); v.velocity_scale = 0; v.render.space = 'OBJECT'; v.render.step_size = .03; v.render.clipping = .02
    o.parent = GROUPS['machine']; m = bpy.data.materials.new('mist'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); out = t.nodes.new('ShaderNodeOutputMaterial'); s = t.nodes.new('ShaderNodeVolumeScatter'); a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'density'; r = t.nodes.new('ShaderNodeMath'); r.operation = 'POWER'; r.inputs[1].default_value = 1.25; k = t.nodes.new('ShaderNodeMath'); k.name = 'DENS'; k.operation = 'MULTIPLY'; k.inputs[1].default_value = 5.
    t.links.new(a.outputs['Fac'], r.inputs[0]); t.links.new(r.outputs[0], k.inputs[0]); # thin inside the cabinet so the food stays readable, full strength where it falls and spreads
    g = t.nodes.new('ShaderNodeTexCoord'); x = t.nodes.new('ShaderNodeSeparateXYZ'); mr = t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = 1.60; mr.inputs[2].default_value = 1.76; mr.inputs[3].default_value = 1.; mr.inputs[4].default_value = .05; m2 = t.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'
    t.links.new(g.outputs['Object'], x.inputs[0]); t.links.new(x.outputs[1], mr.inputs[0]); t.links.new(mr.outputs[0], m2.inputs[1]); # vapour that squeezed out past the hinges reads as smoke, so it fades beside the body unless it is already on the floor
    ax = t.nodes.new('ShaderNodeMath'); ax.operation = 'SUBTRACT'; ax.inputs[1].default_value = 1.15; t.links.new(x.outputs[0], ax.inputs[0]); ab = t.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; t.links.new(ax.outputs[0], ab.inputs[0]); hz = t.nodes.new('ShaderNodeMath'); hz.operation = 'MULTIPLY_ADD'; hz.inputs[1].default_value = .75; t.links.new(x.outputs[2], hz.inputs[0]); t.links.new(ab.outputs[0], hz.inputs[2]); sd = t.nodes.new('ShaderNodeMapRange'); sd.interpolation_type = 'SMOOTHSTEP'; sd.inputs[1].default_value = .55; sd.inputs[2].default_value = .80; sd.inputs[3].default_value = 1.; sd.inputs[4].default_value = .0
    up = t.nodes.new('ShaderNodeMapRange'); up.inputs[1].default_value = .55; up.inputs[2].default_value = .80; t.links.new(x.outputs[2], up.inputs[0]); mx = t.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; t.links.new(hz.outputs[0], sd.inputs[0]); t.links.new(sd.outputs[0], mx.inputs[0]); t.links.new(up.outputs[0], mx.inputs[1]); m3 = t.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; t.links.new(k.outputs[0], m3.inputs[0]); t.links.new(mx.outputs[0], m3.inputs[1]); t.links.new(m3.outputs[0], m2.inputs[0]); t.links.new(m2.outputs[0], s.inputs['Density']); s.inputs['Color'].default_value = (.90, .96, 1., 1); s.inputs['Anisotropy'].default_value = .25; t.links.new(s.outputs[0], out.inputs['Volume']); v.materials.append(m); o.location = (-1.15, -1.95, 0); o.hide_render = True
def set_mist(frame, dens):
    o = bpy.data.objects.get('mist')
    if not o: return
    f = int(round(clamp(frame, 1, MIST_N))); o.hide_render = dens < .02 or frame < 2 or not os.path.exists(MIST % f)
    if not o.hide_render: o.data.filepath = MIST % f; bpy.data.materials['mist'].node_tree.nodes['DENS'].inputs[1].default_value = dens
