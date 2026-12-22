"""Cold mist: a real fluid simulation (Mantaflow). Heavier-than-air vapour leaves the shelf fronts, falls past the drawers and spreads on the floor.
blender -b --factory-startup -P film/mist.py            -> assets/mist/data/*.vdb"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT = os.path.join(ROOT, 'assets', 'mist'); N = 130
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, N; sc.render.fps = 24
def cube(n, a, b): v, f = boxpart([(p + q) / 2 for p, q in zip(a, b)], [q - p for p, q in zip(a, b)]); return mesh(n, v, f, bpy.data.materials.new(n), sm=False, wn=False)
D = cube('dom', (-1.15, -1.95, 0), (1.15, .28, 1.86)); m = D.modifiers.new('f', 'FLUID'); m.fluid_type = 'DOMAIN'; d = m.domain_settings
d.domain_type = 'GAS'; d.resolution_max = 112; d.cache_directory = OUT; d.cache_type = 'ALL'; d.cache_frame_start, d.cache_frame_end = 1, N; d.cache_data_format = 'OPENVDB'; d.openvdb_cache_compress_type = 'BLOSC'
d.alpha = 0.; d.beta = 1.15; d.vorticity = .10; d.use_dissolve_smoke = True; d.dissolve_speed = 95; d.use_dissolve_smoke_log = True; d.time_scale = .85; d.use_adaptive_domain = False
for b in ('front', 'back', 'left', 'right', 'top'): setattr(d, 'use_collision_border_' + b, False)
d.use_collision_border_bottom = True
def solid(n, a, b): o = cube(n, a, b); m = o.modifiers.new('f', 'FLUID'); m.fluid_type = 'EFFECTOR'; m.effector_settings.surface_distance = .3; return o
solid('body', (-.455, -.37, 0), (.455, .4, .805)); solid('wl', (-.47, -.29, .8), (-.41, .4, 1.86)); solid('wr', (.41, -.29, .8), (.47, .4, 1.86)); solid('back', (-.47, .24, .8), (.47, .4, 1.86)); solid('roof', (-.47, -.29, 1.79), (.47, .4, 1.9))
for z in (1.075, 1.315, 1.545): solid('s%d' % (z * 1000), (-.40, -.165, z - .014), (.40, .26, z + .004))
for s in (-1, 1):   # the open doors
    a = math.radians(125); o = solid('d%d' % s, (0, -.035, .8), (.45, .035, 1.83)); o.location = (s * .442, -.318, 0); o.rotation_euler = (0, 0, math.radians(180) + a if s < 0 else -a); o.rotation_euler.z = math.atan2(-math.sin(a), s * -math.cos(a))
def src(n, z, k):
    o = cube(n, (-.36, -.12, z + .012), (.36, .16, z + .030)); m = o.modifiers.new('f', 'FLUID'); m.fluid_type = 'FLOW'; f = m.flow_settings; f.flow_type = 'SMOKE'; f.flow_behavior = 'INFLOW'; f.temperature = -1.5; f.density = k; f.use_initial_velocity = True; f.velocity_coord = (0, -.38, 0); f.surface_distance = .6; f.volume_density = 1.
    t = bpy.data.textures.new(n, 'CLOUDS'); t.noise_scale = .10; t.contrast = 2.2; f.use_texture = True; f.noise_texture = t; f.texture_map_type = 'AUTO'; f.texture_size = 1.; f.keyframe_insert('texture_offset', frame=1); f.texture_offset = 2.5; f.keyframe_insert('texture_offset', frame=N)
for i, (z, k) in enumerate(((.862, .9), (1.075, .8), (1.315, .7), (1.545, .55))): src('f%d' % i, z, k)
bpy.context.view_layer.objects.active = D; D.select_set(True); t = time.time(); bpy.ops.fluid.bake_all(); print('MIST', round(time.time() - t), 's', len(os.listdir(os.path.join(OUT, 'data'))), flush=True)
