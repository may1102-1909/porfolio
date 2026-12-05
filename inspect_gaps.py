import bpy
import mathutils

for name in ['Courtyard_Paving', 'Chapel_Facade_Building', 'Chapel_Backdrop_Wall', 'Colonnade_Arcade_Wing_Left', 'Classroom_Wing_Right', 'South_Entrance_Wing_Front', 'South_Wing_Backing_Wall']:
    o = bpy.data.objects.get(name)
    if not o:
        print(f'{name}: MISSING')
        continue
    pts = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    print(f'{name:30s} X=[{min(xs):6.2f}, {max(xs):6.2f}]  Y=[{min(ys):6.2f}, {max(ys):6.2f}]  Z=[{min(zs):6.2f}, {max(zs):6.2f}]')
