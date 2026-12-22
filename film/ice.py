"""Rigid-body drop of ice cubes into the tumbler, solved at 20x scale and stored as JSON (48 frames).
blender -b --factory-startup -P film/ice.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from food import cube
K = 20.; NF = 48; NC = 7; SZ = .0215
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.gravity = (0, 0, -9.81 * K * .55); bpy.ops.rigidbody.world_add(); w = sc.rigidbody_world; w.substeps_per_frame = 40; w.solver_iterations = 60; sc.frame_end = NF + 40; w.point_cache.frame_end = NF + 40; mt = bpy.data.materials.new('m')
def rb(o, kind, shape, **k):
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); r = o.rigid_body; r.collision_shape = shape; r.use_margin = True; r.collision_margin = .004
    for a, v in k.items(): setattr(r, a, v)
    o.select_set(False)
# glass as a ring of thin wall slabs and a floor: convex pieces never leak
for i in range(24):
    a = 2 * PI * i / 24; R = Matrix.Rotation(a, 3, 'Z'); v, f = boxpart(R @ Vector((.0345 + .003, 0, .066)) * K, (.006 * K, .011 * K, .132 * K), R); rb(mesh('w', v, f, mt, wn=False, sm=False), 'PASSIVE', 'CONVEX_HULL', restitution=.12, friction=.25)
v, f = boxpart(Vector((0, 0, .004)) * K, (.08 * K, .08 * K, .010 * K)); rb(mesh('fl', v, f, mt, wn=False, sm=False), 'PASSIVE', 'BOX', restitution=.12, friction=.3)
C = []; r = random.Random(6)
for i in range(NC):
    v, f, _ = cube((Vector(), Matrix.Identity(3)), SZ * K, r); o = mesh('c%d' % i, v, f, mt, wn=False); o.rotation_mode = 'QUATERNION'; o.location = Vector((r.uniform(-.006, .006), r.uniform(-.006, .006), .330 + .034 * i)) * K; o.rotation_quaternion = Quaternion((r.random(), r.random(), r.random(), r.random())).normalized(); rb(o, 'ACTIVE', 'CONVEX_HULL', mass=1., friction=.25, restitution=.18, linear_damping=.02, angular_damping=.08)
    f0 = 1 + int(i * 1.6); q = o.rigid_body; q.kinematic = True; q.keyframe_insert('kinematic', frame=f0); q.kinematic = False; q.keyframe_insert('kinematic', frame=f0 + 1); C.append(o)
out = []
for fr in range(1, NF + 1):
    sc.frame_set(fr); out.append([[*(round(x / K, 5) for x in c.matrix_world.translation), *(round(x, 4) for x in c.matrix_world.to_quaternion())] for c in C])
json.dump(dict(size=SZ, frames=out), open(os.path.join(ROOT, 'assets', 'ice.json'), 'w')); print('ICE first', out[0][0][:3], 'last', [[round(x, 3) for x in c[:3]] for c in out[-1]], flush=True)
