import bpy
import mathutils

def bounds(obj_name, pred):
    o = bpy.data.objects.get(obj_name)
    mw = o.matrix_world
    pts = [mw @ v.co for v in o.data.vertices]
    sel = [p for p in pts if pred(p)]
    if not sel:
        return None
    return (
        round(min(p.x for p in sel), 3), round(max(p.x for p in sel), 3),
        round(min(p.y for p in sel), 3), round(max(p.y for p in sel), 3),
        round(min(p.z for p in sel), 3), round(max(p.z for p in sel), 3),
        len(sel)
    )

print('Classroom Y=5..12 Z=0.8..1.8:', bounds('Classroom_Wing_Right', lambda p: 5 <= p.y <= 12 and 0.8 <= p.z <= 1.8))
print('Classroom Y=28..35 Z=0..1.0:', bounds('Classroom_Wing_Right', lambda p: 28 <= p.y <= 35 and 0.0 <= p.z <= 1.0))
print('Classroom Doors Y=17..25 Z=0..1.0:', bounds('Classroom_Wing_Right', lambda p: 17 <= p.y <= 25 and 0.0 <= p.z <= 1.0))

print('Colonnade Y=10..30 Z=0..0.5:', bounds('Colonnade_Arcade_Wing_Left', lambda p: 10 <= p.y <= 30 and 0.0 <= p.z <= 0.5))
print('Colonnade Y=10..30 Z=0..0.3:', bounds('Colonnade_Arcade_Wing_Left', lambda p: 10 <= p.y <= 30 and 0.0 <= p.z <= 0.3))
print('Colonnade Y=10..30 Z=3.5..4.3:', bounds('Colonnade_Arcade_Wing_Left', lambda p: 10 <= p.y <= 30 and 3.5 <= p.z <= 4.3))

print('South X=-8..8 Z=0.2..0.6:', bounds('South_Entrance_Wing_Front', lambda p: -8 <= p.x <= 8 and 0.2 <= p.z <= 0.6))
print('South X=10..14 Z=0..14:', bounds('South_Entrance_Wing_Front', lambda p: 10 <= p.x <= 14 and 0 <= p.z <= 14))
print('South X=-14..-10 Z=0..14:', bounds('South_Entrance_Wing_Front', lambda p: -14 <= p.x <= -10 and 0 <= p.z <= 14))
