import bpy

for m in bpy.data.materials:
    print(f'Material: {m.name}')
    if m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                print(f'  Tex Image: {n.image.name}, filepath={n.image.filepath}, packed={n.image.packed_file is not None}')
