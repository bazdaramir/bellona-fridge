import bpy, time
p = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
    try: p.compute_device_type = t; p.get_devices()
    except TypeError: continue
    if any(d.type == t for d in p.devices): break
for d in p.devices: d.use = d.type != 'CPU'
print('DEV', bpy.app.version_string, p.compute_device_type, [(d.name, d.type, d.use) for d in p.devices])
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = 32; s.render.resolution_x, s.render.resolution_y = 960, 540
t = time.time(); bpy.ops.render.render(); print('DEV render', round(time.time() - t, 1), 's')
