import bpy

def main():
    quad_path = r'c:\Users\tanma\OneDrive\Documents\blender\Quad.blend'
    bpy.ops.wm.open_mainfile(filepath=quad_path)
    scene = bpy.context.scene

    col_chapel = bpy.data.collections.get('01_Chapel_Facade')
    col_colonnade = bpy.data.collections.get('02_Colonnade_Wing_Left')
    col_south = bpy.data.collections.get('04_South_Entrance_Wing')
    mat_interior = bpy.data.materials.get('Mat_InteriorDark')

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

    # 1. Tuck Colonnade_Cloister_Ceiling cleanly behind carved sandstone string course (X >= 13.55)
    set_box('Colonnade_Cloister_Ceiling', 13.55, 14.30, -1.0, 42.2, 4.05, 4.60, col_colonnade, mat_interior)

    # 2. Tuck Corner_SE_Passage_Backing cleanly behind South Wing front trim/arch face (Y >= 43.20)
    set_box('Corner_SE_Passage_Backing', 12.60, 16.60, 43.20, 45.40, -0.25, 4.45, col_south, mat_interior)

    # 3. Lower Chapel_Backdrop_Wall below parapet crenellations (Z <= 15.2) so crenellated skyline stays crisp
    set_box('Chapel_Backdrop_Wall', -12.80, 12.80, -7.50, -6.50, 0.00, 15.20, col_chapel, mat_interior)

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
    print("Saved & exported final clean quad.glb!")

    # Render verification views
    import math
    col_cam = bpy.data.collections.get('05_Cameras_and_Lights')
    def setup_cam(name, loc, tgt, fov=62):
        old_c = bpy.data.objects.get(name)
        if old_c: bpy.data.objects.remove(old_c, do_unlink=True)
        old_t = bpy.data.objects.get(name + '_Target')
        if old_t: bpy.data.objects.remove(old_t, do_unlink=True)
        cd = bpy.data.cameras.new(name)
        co = bpy.data.objects.new(name, cd)
        col_cam.objects.link(co)
        co.location = loc
        cd.angle = math.radians(fov)
        cd.clip_end = 1000
        to = bpy.data.objects.new(name + '_Target', None)
        to.location = tgt
        col_cam.objects.link(to)
        tt = co.constraints.new(type='TRACK_TO')
        tt.target = to
        tt.track_axis = 'TRACK_NEGATIVE_Z'
        tt.up_axis = 'UP_Y'
        return co

    c1 = setup_cam('Cam_Verify_Classroom_Base', (2.0, 26.0, 1.8), (-12.0, 20.0, 3.0), fov=66)
    c2 = setup_cam('Cam_Verify_SE_Corner', (-2.0, 26.0, 2.2), (11.5, 41.0, 4.5), fov=64)
    c3 = setup_cam('Cam_Verify_Colonnade_Base', (-2.0, 26.0, 2.0), (13.5, 16.0, 4.0), fov=66)
    c4 = bpy.data.objects.get('Cam_Courtyard_Vista')

    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900

    for cam, fname in [
        (c1, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_1_classroom.png'),
        (c2, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_2_se_corner.png'),
        (c3, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_3_colonnade.png'),
        (c4, r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png'),
    ]:
        if cam:
            scene.camera = cam
            scene.render.filepath = fname
            bpy.ops.render.render(write_still=True)
            print('Rendered', fname)

if __name__ == '__main__':
    main()
