import bpy
import mathutils

# 1. Classroom front X positions at Z=0.5..1.5 and door X
cls = bpy.data.objects.get('Classroom_Wing_Right')
mw = cls.matrix_world
verts = [mw @ v.co for v in cls.data.vertices]
wall_base = [v for v in verts if 0.0 <= v.z <= 0.8]
print('Classroom base (Z 0..0.8) X:', min(v.x for v in wall_base), max(v.x for v in wall_base))
wall_mid = [v for v in verts if 1.5 <= v.z <= 3.0]
print('Classroom wall (Z 1.5..3.0) X:', min(v.x for v in wall_mid), max(v.x for v in wall_mid))

# 2. Colonnade arch soffit Z and front/back X at ground floor (Z 0..5.0)
col = bpy.data.objects.get('Colonnade_Arcade_Wing_Left')
mw_c = col.matrix_world
vc = [mw_c @ v.co for v in col.data.vertices]
gf_c = [v for v in vc if 0.0 <= v.z <= 4.5 and 5.0 <= v.y <= 35.0]
print('Colonnade ground (Y 5..35, Z 0..4.5) X:', min(v.x for v in gf_c), max(v.x for v in gf_c))
# Check arch tops at X in [12.5, 13.8]
arch_c = [v for v in vc if 3.0 <= v.z <= 4.8 and 5.0 <= v.y <= 35.0]
print('Colonnade arch band (Z 3.0..4.8) X:', min(v.x for v in arch_c), max(v.x for v in arch_c))

# Check Colonnade South End (Y > 38)
col_south = [v for v in vc if v.y > 38.0]
print('Colonnade South end (Y>38) X:', min(v.x for v in col_south), max(v.x for v in col_south), 'Y:', min(v.y for v in col_south), max(v.y for v in col_south))

# 3. South Wing East End (X > 10)
sth = bpy.data.objects.get('South_Entrance_Wing_Front')
mw_s = sth.matrix_world
vs = [mw_s @ v.co for v in sth.data.vertices]
sth_east = [v for v in vs if v.x > 10.0]
print('South East end (X>10) X:', min(v.x for v in sth_east), max(v.x for v in sth_east), 'Y:', min(v.y for v in sth_east), max(v.y for v in sth_east), 'Z:', min(v.z for v in sth_east), max(v.z for v in sth_east))
sth_base = [v for v in vs if -8.0 <= v.x <= 8.0 and v.z < 1.0]
print('South mid base (X -8..8, Z<1) Y:', min(v.y for v in sth_base), max(v.y for v in sth_base), 'Z:', min(v.z for v in sth_base), max(v.z for v in sth_base))
