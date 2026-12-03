import bpy

for o in bpy.data.objects:
    if o.type == 'MESH':
        print(f'Object: {o.name}, Collection: {[c.name for c in o.users_collection]}, Bounds: Z=[{o.bound_box[0][2]:.2f}, {o.bound_box[6][2]:.2f}], Mats: {[m.name if m else None for m in o.data.materials]}')
