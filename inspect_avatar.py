import bpy

col = bpy.data.collections.get('may_walking')
if not col:
    print('Collection may_walking NOT FOUND! Available collections:', [c.name for c in bpy.data.collections])
else:
    print('Collection may_walking found! Objects:', len(col.objects))
    for o in col.objects:
        print(f'  Name: {o.name}, Type: {o.type}, Loc: {o.location}, Rot: {o.rotation_euler}, Scale: {o.scale}, Dim: {o.dimensions}')
        if o.animation_data:
            print(f'    Action: {o.animation_data.action.name if o.animation_data.action else None}')
            for tr in o.animation_data.nla_tracks:
                print(f'    NLA Track: {tr.name}, strips: {[s.name for s in tr.strips]}')
        if o.type == 'ARMATURE':
            print(f'    Bones: {len(o.data.bones)}')
        if o.type == 'MESH':
            print(f'    Verts: {len(o.data.vertices)}, Mats: {[m.name if m else None for m in o.data.materials]}')
            for m in o.data.materials:
                if m and m.node_tree:
                    for n in m.node_tree.nodes:
                        if n.type == 'TEX_IMAGE' and n.image:
                            print(f'      Tex: {n.image.name}, filepath={n.image.filepath}, size={n.image.size[:]}, packed={n.image.packed_file is not None}')

print('All actions in blend:', [a.name for a in bpy.data.actions])
