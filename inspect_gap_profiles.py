import bpy
import mathutils

def inspect_obj(name):
    o = bpy.data.objects.get(name)
    if not o:
        print(f'MISSING: {name}')
        return
    mw = o.matrix_world
    verts = [mw @ v.co for v in o.data.vertices]
    print(f'=== {name} ({len(verts)} verts) ===')
    print(f'  Overall X=[{min(v.x for v in verts):.2f}, {max(v.x for v in verts):.2f}] Y=[{min(v.y for v in verts):.2f}, {max(v.y for v in verts):.2f}] Z=[{min(v.z for v in verts):.2f}, {max(v.z for v in verts):.2f}]')
    return verts

# 1. Classroom Wing Z bottom profile along Y
v_cls = inspect_obj('Classroom_Wing_Right')
if v_cls:
    for y_start in range(-1, 42, 7):
        sub = [v.z for v in v_cls if y_start <= v.y < y_start + 7 and v.z < 1.5]
        print(f'  Classroom Y=[{y_start:2d},{y_start+7:2d}] min Z (<1.5): {min(sub):.3f}' if sub else f'  Classroom Y=[{y_start:2d},{y_start+7:2d}] none <1.5')

# 2. Colonnade Wing bottom & cloister interior profile
v_col = inspect_obj('Colonnade_Arcade_Wing_Left')
if v_col:
    for y_start in range(-1, 42, 7):
        sub = [v.z for v in v_col if y_start <= v.y < y_start + 7 and v.z < 1.5]
        print(f'  Colonnade Y=[{y_start:2d},{y_start+7:2d}] min Z (<1.5): {min(sub):.3f}' if sub else f'  Colonnade Y=[{y_start:2d},{y_start+7:2d}] none <1.5')
    # Check X extent of back wall / cloister roof at Z in [3.0, 5.5]
    mid_z = [v for v in v_col if 3.2 <= v.z <= 5.2 and 5.0 <= v.y <= 35.0]
    print(f'  Colonnade mid-band (Z 3.2..5.2) X=[{min(v.x for v in mid_z):.2f}, {max(v.x for v in mid_z):.2f}]')

# 3. South Wing bottom & corner X extent
v_sth = inspect_obj('South_Entrance_Wing_Front')
if v_sth:
    for x_start in range(-14, 14, 4):
        sub = [v.z for v in v_sth if x_start <= v.x < x_start + 4 and v.z < 1.5]
        print(f'  South X=[{x_start:3d},{x_start+4:3d}] min Z (<1.5): {min(sub):.3f}' if sub else f'  South X=[{x_start:3d},{x_start+4:3d}] none <1.5')

# 4. Chapel bottom
v_chp = inspect_obj('Chapel_Facade_Building')
if v_chp:
    for x_start in range(-13, 13, 5):
        sub = [v.z for v in v_chp if x_start <= v.x < x_start + 5 and v.z < 1.5]
        print(f'  Chapel X=[{x_start:3d},{x_start+5:3d}] min Z (<1.5): {min(sub):.3f}' if sub else f'  Chapel X=[{x_start:3d},{x_start+5:3d}] none <1.5')

print('=== All objects in 00, 01, 02, 03, 04 ===')
for cname in ['00_Courtyard_Ground', '01_Chapel_Facade', '02_Colonnade_Wing_Left', '03_Classroom_Wing_Right', '04_South_Entrance_Wing']:
    c = bpy.data.collections.get(cname)
    if c:
        print(cname, ':', [o.name for o in c.objects])
