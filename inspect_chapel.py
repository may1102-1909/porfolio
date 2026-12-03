import bpy

obj = bpy.data.objects.get('quadChapelPhysicalFixed')
if obj:
    print('OBJ DIMENSIONS:', obj.dimensions)
    print('OBJ LOCATION:', obj.location)
    print('OBJ ROTATION:', obj.rotation_euler)
    print('POLYGONS COUNT:', len(obj.data.polygons))
    print('VERTICES COUNT:', len(obj.data.vertices))
    for m in obj.data.materials:
        if not m:
            continue
        print('MAT:', m.name)
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    bc = n.inputs['Base Color']
                    if bc.is_linked:
                        print(f"   Base Color linked from {bc.links[0].from_node.type} ({bc.links[0].from_node.name})")
                    else:
                        print(f"   Base Color: {list(bc.default_value)}")
                    print(f"   Roughness: {n.inputs['Roughness'].default_value}")
                elif n.type == 'TEX_IMAGE':
                    print(f"   Image Texture: {n.image.name if n.image else 'None'}")
