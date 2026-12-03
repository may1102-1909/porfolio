import bpy
import mathutils

chapel = bpy.data.objects.get('Chapel_Facade_Building')
if chapel:
    bbox = [chapel.matrix_world @ mathutils.Vector(corner) for corner in chapel.bound_box]
    ys = [v.y for v in bbox]
    zs = [v.z for v in bbox]
    xs = [v.x for v in bbox]
    print(f'Chapel X: [{min(xs):.2f}, {max(xs):.2f}]')
    print(f'Chapel Y: [{min(ys):.2f}, {max(ys):.2f}]')
    print(f'Chapel Z: [{min(zs):.2f}, {max(zs):.2f}]')
