import bpy

for name in ['Chapel_Facade_Building', 'Colonnade_Arcade_Wing_Left', 'Classroom_Wing_Right', 'South_Entrance_Wing_Front']:
    o = bpy.data.objects.get(name)
    if o:
        uvs = [l.name for l in o.data.uv_layers]
        print(f'{name}: UV layers = {uvs}')
