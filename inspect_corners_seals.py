import bpy
import mathutils

# 1. Classroom Wing wall vs door X at Y=5, Y=21, Y=35
cls = bpy.data.objects.get('Classroom_Wing_Right')
vc = [cls.matrix_world @ v.co for v in cls.data.vertices]
for label, y0, y1 in [('North end Y=2..8', 2, 8), ('Doors Y=18..24', 18, 24), ('South end Y=32..38', 32, 38)]:
    pts = [v for v in vc if y0 <= v.y <= y1 and v.z < 2.0]
    if pts:
        print(f'Classroom {label}: X=[{min(p.x for p in pts):.3f}, {max(p.x for p in pts):.3f}], Z=[{min(p.z for p in pts):.3f}, {max(p.z for p in pts):.3f}]')

# 2. Colonnade lowest vertices per Y bay (from Y=0 to Y=42 every 4m)
col = bpy.data.objects.get('Colonnade_Arcade_Wing_Left')
vcol = [col.matrix_world @ v.co for v in col.data.vertices]
for y0 in range(0, 42, 4):
    pts = [v for v in vcol if y0 <= v.y < y0+4 and v.z < 1.0]
    if pts:
        print(f'Colonnade Y={y0:2d}..{y0+4:2d}: minZ={min(p.z for p in pts):.3f}, X_of_minZ={[round(p.x,2) for p in pts if p.z < min(p.z for p in pts)+0.05][:4]}')

# 3. South-Colonnade corner (X > 11.5, Y > 39.5)
sth = bpy.data.objects.get('South_Entrance_Wing_Front')
vsth = [sth.matrix_world @ v.co for v in sth.data.vertices]
print('South corner X>11.5:')
for z0, z1 in [(0, 4.5), (4.5, 14.2)]:
    pts = [v for v in vsth if v.x > 11.5 and z0 <= v.z <= z1]
    if pts:
        print(f'  South Z={z0}..{z1}: X=[{min(p.x for p in pts):.3f}, {max(p.x for p in pts):.3f}], Y=[{min(p.y for p in pts):.3f}, {max(p.y for p in pts):.3f}]')
for z0, z1 in [(0, 4.5), (4.5, 16.5)]:
    pts = [v for v in vcol if v.y > 39.5 and z0 <= v.z <= z1]
    if pts:
        print(f'  Colonnade Y>39.5 Z={z0}..{z1}: X=[{min(p.x for p in pts):.3f}, {max(p.x for p in pts):.3f}], Y=[{min(p.y for p in pts):.3f}, {max(p.y for p in pts):.3f}]')
