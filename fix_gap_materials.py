import bpy
import math

def main():
    quad_path = r'c:\Users\tanma\OneDrive\Documents\blender\Quad.blend'
    bpy.ops.wm.open_mainfile(filepath=quad_path)
    scene = bpy.context.scene

    col_ground = bpy.data.collections.get('00_Courtyard_Ground')
    col_colonnade = bpy.data.collections.get('02_Colonnade_Wing_Left')
    col_classroom = bpy.data.collections.get('03_Classroom_Wing_Right')
    col_south = bpy.data.collections.get('04_South_Entrance_Wing')

    mat_ground = bpy.data.materials.get('Mat_QuadCourtDark')
    mat_trim = bpy.data.materials.get('Mat_SandstoneCreamTrim')
    mat_stone = bpy.data.materials.get('Stylised Rock wall.013')

    # Ensure Mat_InteriorDark actually exists and is deep shaded charcoal-black
    mat_interior = bpy.data.materials.get('Mat_InteriorDark')
    if not mat_interior:
        mat_interior = bpy.data.materials.new(name='Mat_InteriorDark')
    mat_interior.use_nodes = True
    bsdf = next((n for n in mat_interior.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf:
        bsdf.inputs['Base Color'].default_value = (0.012, 0.012, 0.015, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.95
        bsdf.inputs['Specular IOR Level'].default_value = 0.05

    def set_box(name, x0, x1, y0, y1, z0, z1, col, mat):
        old = bpy.data.objects.get(name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cx, cy, cz = 0.5*(x0+x1), 0.5*(y0+y1), 0.5*(z0+z1)
        dx, dy, dz = abs(x1-x0), abs(y1-y0), abs(z1-z0)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = (dx, dy, dz)
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        for cl in list(obj.users_collection):
            cl.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    # Assign Mat_InteriorDark to all backing / ceiling / passage walls
    for name in [
        'Chapel_Backdrop_Wall',
        'Classroom_Backing_Wall',
        'Colonnade_Cloister_Backing_Wall',
        'Colonnade_Cloister_Ceiling',
        'South_Wing_Backing_Wall',
        'Corner_SE_Passage_Backing'
    ]:
        obj = bpy.data.objects.get(name)
        if obj:
            obj.data.materials.clear()
            obj.data.materials.append(mat_interior)

    # Extend Colonnade_Cloister_Plinth cleanly under full wing (behind column fronts at X >= 13.20, plus full support in middle Y=7..29)
    set_box('Colonnade_Cloister_Plinth', 13.10, 14.10, 7.0, 29.0, -0.25, 0.42, col_colonnade, mat_trim)
    set_box('Colonnade_End_Base_Seal', 12.80, 14.40, -1.2, 42.3, -0.25, 0.14, col_colonnade, mat_stone)
    # Lower Colonnade_Cloister_Ceiling slightly to seal arch soffit tops cleanly behind arch trim
    set_box('Colonnade_Cloister_Ceiling', 13.12, 14.15, -1.0, 42.2, 4.02, 4.65, col_colonnade, mat_interior)

    # Set Corner_SE_Masonry_Seal to Mat_SandstoneCreamTrim or Basalt; wait: in Image 2, South Wing corner pier is sandstone & turret is basalt, so dark basalt matches turret cleanly!
    # Also ensure South_Base_Plinth uses mat_ground / dark basalt so there is no light strip under South arches
    s_plinth = bpy.data.objects.get('South_Base_Plinth')
    if s_plinth:
        s_plinth.data.materials.clear()
        s_plinth.data.materials.append(mat_ground)

    # Save Quad.blend & St_Xaviers_College_Rebuild.blend
    bpy.ops.wm.save_as_mainfile(filepath=quad_path)
    rebuild_path = r'c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend'
    bpy.ops.wm.save_as_mainfile(filepath=rebuild_path)

    # Export updated quad.glb (excluding Walking_may)
    bpy.ops.object.select_all(action='DESELECT')
    walk_col = bpy.data.collections.get('Walking_may')
    walk_objs = set(walk_col.all_objects) if walk_col else set()
    for o in bpy.data.objects:
        if o not in walk_objs and o.type in ('MESH', 'EMPTY'):
            if not o.name.endswith('_Target'):
                o.select_set(True)
    glb_path = r'c:\Users\tanma\OneDrive\Documents\blender\quad.glb'
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True)
    print("Saved & exported quad.glb with Mat_InteriorDark!")

    # Re-render the 3 exact check views + 1 wide courtyard vista
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900

    for cam_name, fname in [
        ('Cam_Verify_Classroom_Base', r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_1_classroom.png'),
        ('Cam_Verify_SE_Corner', r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_2_se_corner.png'),
        ('Cam_Verify_Colonnade_Base', r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_3_colonnade.png'),
        ('Cam_Courtyard_Vista', r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png'),
    ]:
        cam = bpy.data.objects.get(cam_name)
        if cam:
            scene.camera = cam
            scene.render.filepath = fname
            bpy.ops.render.render(write_still=True)
            print("Rendered", fname)

if __name__ == '__main__':
    main()
