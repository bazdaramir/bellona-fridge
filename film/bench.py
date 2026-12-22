"""Compares mist settings on one film frame: blender -b film/build/bellona.blend -P film/bench.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, render, animate
render.rebind(); sc = bpy.context.scene; n = animate.bake('film', 'desktop'); i = 118; out = os.path.join(animate.ROOT, 'renders', 'bench'); os.makedirs(out, exist_ok=True)
for name, step, rate, spp in (('ref', .03, 2., 36), ('step', .03, 5., 36), ('nomist', 0, 2., 36)):
    render.setup(sc, spp, .03, 960, 540); sc.render.use_border = False; sc.cycles.volume_step_rate = rate; sc.frame_set(i); animate.levels(animate.state('film', i, 'desktop', n))
    if not step: bpy.data.objects['mist'].hide_render = True
    render.shoot(os.path.join(out, name + '.png'))
