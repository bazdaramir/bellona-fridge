"""blender -b --factory-startup -P film/render.py -- build
blender -b film/build/bellona.blend -P film/render.py -- look  NAME[,NAME] [width] [samples] [outdir]
blender -b film/build/bellona.blend -P film/render.py -- clip  CLIP desktop|mobile [preview]     (finished frames are skipped)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import lib
SCENE = os.path.join(BUILD, 'bellona.blend')
def setup(sc, samples=64, noise_=.03, w=1920, h=1080, blur=True):
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: p.compute_device_type = t; p.get_devices()
        except TypeError: continue
        if any(d.type == t for d in p.devices): break
    for d in p.devices: d.use = d.type != 'CPU'
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU' if any(d.type != 'CPU' for d in p.devices) else 'CPU'
    c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise_; c.adaptive_min_samples = 16; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.denoising_use_gpu = True
    c.max_bounces = 10; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 9; c.transparent_max_bounces = 24; c.volume_bounces = 1; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4.; c.blur_glossy = .6; c.use_light_tree = True; c.seed = 7; c.volume_step_rate = 5.; c.volume_max_steps = 96
    for o in bpy.data.objects:                       # everything here moves rigidly: no per-vertex motion data needed
        if o.type == 'MESH': o.cycles.use_deform_motion = False
    r = sc.render; r.use_persistent_data = True; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100; r.use_motion_blur = blur; r.motion_blur_shutter = .35; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; r.image_settings.compression = 30
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0
def build():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); import materials, fridge, interior, food, light, animate
    materials.build(); fridge.build(); interior.build(); food.build(); light.build(); animate.prepare(); setup(bpy.context.scene); os.makedirs(BUILD, exist_ok=True); bpy.ops.file.pack_all(); light.mist(); bpy.ops.wm.save_as_mainfile(filepath=SCENE)
    print('BUILT', round(time.time() - t0), 's', len(bpy.data.objects), 'objects', sum(len(m.polygons) for m in bpy.data.meshes), 'faces', flush=True)
def rebind():
    for o in bpy.data.objects:
        if o.name.startswith('G_'): lib.GROUPS[o.name[2:]] = o
    import materials
    for m in bpy.data.materials:
        materials.M[m.name] = m
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.label == 'XRAY': materials.XRAY.append((m.name, n.name))
    import light
    for o in bpy.data.objects:
        if o.type == 'LIGHT': light.LIGHTS[o.name] = (o, o.data['e0'])
def shoot(path):
    t = time.time(); bpy.context.scene.render.filepath = path + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(path + '.part.png', path); d = time.time() - t; print('SHOT', os.path.basename(path), round(d, 1), 's', flush=True); return d
if __name__ == '__main__':
    a = args()
    if a[0] == 'build': build()
    else:
        rebind(); import animate; sc = bpy.context.scene
        if a[0] == 'look':
            w = int(a[2]) if len(a) > 2 else 1280; s = int(a[3]) if len(a) > 3 else 64; out = os.path.join(ROOT, a[4]) if len(a) > 4 else os.path.join(ROOT, 'renders', 'look'); os.makedirs(out, exist_ok=True)
            for n in (a[1].split(',') if a[1] != 'all' else animate.LOOKS): asp = animate.look(n); setup(sc, s, .03, w if asp >= 1 else int(w * asp), int(w / asp) if asp >= 1 else w, False); shoot(os.path.join(out, n + '.png'))
        elif a[0] == 'stills': animate.stills(animate.STILLS if a[1] == 'all' else a[1].split(','), a[2].split(','), a[3:] == ['preview'], setup, shoot)
        elif a[0] == 'at': animate.run(a[1], a[2], a[4:] == ['preview'], setup, shoot, [int(x) for x in a[3].split(',')])   # single frames, always rendered
        elif a[0] == 'relabel': import fridge, materials; animate.apply(dict(animate.BASE, cam=animate.cam_front('desktop'))); fridge.relabel(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, a[1]))   # new name on the door of a built scene
        elif a[0] == 'sub': animate.sub(a[1], a[2], a[3], setup, shoot)       # extra frames between the numbered ones
        else: animate.run(a[1], a[2], len(a) > 3 and a[3] == 'preview', setup, shoot)
