"""Shelves, crispers, bins, bottle rack, LEDs."""
from lib import *
from materials import M
S1, S2, S3 = 1.075, 1.315, 1.545          # tops of the glass shelves

def build():
    for g, z in (('shelf1', S1), ('shelf2', S2), ('shelf3', S3)):
        x0, x1, y0, y1 = -.397, .397, -.168, .250
        slab('glass' + g, (x0 + .003, x1 - .003, y0 + .003, y1), z - .005, z, M['shelf_glass'], g, 'z', b=.0006, r=.006)
        slab('trim' + g, (x0, x1, z - .0125, z + .0020), y0 - .004, y0 + .0035, M['steel_x'], g, b=.0014, r=.003); slab('trimb' + g, (x0, x1, z - .010, z + .010), y1 - .001, y1 + .006, M['steel_x'], g, b=.001, r=.002)
        for s in (-1, 1): slab('rib', (min(s * .3965, s * .4035), max(s * .3965, s * .4035), z - .016, z - .0055), -.165, .245, M['liner'], 'liner', b=.002, r=.003)
    # crispers
    for i, (a, b) in enumerate(((-.392, -.004), (.004, .392))):
        tub('crisper%d' % i, (a, b, -.160, .245), 1.052, .866, .0028, M['poly'], 'crisper', 'z', r=.022, b=.020, lip=.006, taper=.006)
        slab('crisplip%d' % i, (a + .02, b - .02, 1.028, 1.050), -.1705, -.1655, M['poly'], 'crisper', b=.002, r=.006); slab('crispbar%d' % i, (a + .02, b - .02, 1.050, 1.0545), -.1725, -.160, M['steel_x'], 'crisper', b=.001, r=.002)
    # door bins
    bins = {'doorR': (.046, .384, (.885, 1.165, 1.460)), 'doorL': (-.384, -.046, (.872, 1.570))}
    for g, (a, b, zs) in bins.items():
        for z in zs:
            tub('bin%s%d' % (g, z * 100), (a, b, -.262, -.182), z + .082, z, .0024, M['poly'], g, 'z', r=.016, b=.012)
            ring('binrim%s%d' % (g, z * 100), (a, b, -.262, -.182), [(-.0014, z + .078), (-.0014, z + .0845), (-.0006, z + .0855), (.003, z + .0855), (.0036, z + .0845), (.0036, z + .0825), (.0002, z + .0825), (.0002, z + .078)], M['steel_x'], g, 'z', r=.0174)
    # bottle rack: wave of steel wire on the left of shelf 1
    for y in (-.10, .09):
        p = [(-.375 + .245 * i / 60, y, S1 + .012 + .011 * (1 - math.cos(2 * PI * 3 * i / 60))) for i in range(61)]; rod('rack', p, .0024, M['chrome'], 'shelf1', res=5)
    for x in (-.375, -.130): rod('rackb', [(x, -.10, S1 + .0122), (x, .09, S1 + .0122)], .0024, M['chrome'], 'shelf1', res=5)
    # LED strips, set into the walls
    for s in (-1, 1):
        slab('led%d' % s, (min(s * .4022, s * .4032), max(s * .4022, s * .4032), .93, 1.735), -.232, -.222, M['led'], 'liner', b=.0002, r=.0005); slab('ledbez%d' % s, (min(s * .4026, s * .4036), max(s * .4026, s * .4036), .925, 1.740), -.236, -.218, M['steel_z'], 'liner', b=.0002, r=.0005)
    slab('ledtop', (-.33, .33, -.215, -.203), 1.7815, 1.7825, M['led'], 'liner', 'z', b=.0002, r=.0005)
    slab('ledfz', (-.30, .30, -.225, -.215), .7715, .7725, M['led'], 'freezer', 'z', b=.0002, r=.0005)
    # ice bin in the upper freezer drawer
    tub('icebin', (-.355, -.13, -.235, .10), .660, .520, .003, M['poly'], 'drawerU', 'z', r=.02, b=.02, lip=.005)
