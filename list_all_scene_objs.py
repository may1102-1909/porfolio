import bpy

for c in bpy.data.collections:
    print(f'Collection: {c.name}')
    for o in c.objects:
        print(f'  {o.name}')
