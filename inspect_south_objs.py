import bpy

col_south = bpy.data.collections.get('04_South_Entrance_Wing')
if col_south:
    for o in col_south.objects:
        print(f'{o.name}: loc={o.location}, dim={o.dimensions}')
