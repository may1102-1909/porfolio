import bpy
import math
import mathutils

def main():
    quad_path = r'c:\Users\tanma\OneDrive\Documents\blender\Quad.blend'
    bpy.ops.wm.open_mainfile(filepath=quad_path)
    scene = bpy.context.scene

    col_ground = bpy.data.collections.get('00_Courtyard_Ground')
    col_chapel = bpy.data.collections.get('01_Chapel_Facade')
    col_colonnade = bpy.data.collections.get('02_Colonnade_Wing_Left')
    col_classroom = bpy.data.collections.get('03_Classroom_Wing_Right')
    col_south = bpy.data.collections.get('04_South_Entrance_Wing')
    col_cam = bpy.data.collections.get('05_Cameras_and_Lights')

    mat_ground = bpy.data.materials.get('Mat_QuadCourtDark')
    mat_trim = bpy.data.materials.get('Mat_SandstoneCreamTrim')
    mat_stone = bpy.data.materials.get('Stylised Rock wall.013')
    mat_interior = bpy.data.materials.get('Mat_InteriorDark')

    def set_box(name, x0, x1, y0, y1, z0, z1, col, mat):
        old = bpy.data.objects.get(name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
        cx = 0.5 * (x0 + x1)
        cy = 0.5 * (y0 + y1)
        cz = 0.5 * (z0 + z1)
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        dz = abs(z1 - z0)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = (dx, dy, dz)
        if mat:
            obj.data.materials.clear()
            obj.data.materials.append(mat)
        for cl in list(obj.users_collection):
            cl.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    # 1. Expand Courtyard_Paving cleanly underneath ALL 4 wings and corners (keeps top at Z=0.00)
    set_box('Courtyard_Paving', -15.5, 17.5, -6.5, 46.5, -0.25, 0.00, col_ground, mat_ground)

    # 2. Classroom Wing (Right / West) - Image 1 fix:
    # Seal 25-35cm ground gap under entire Classroom Wing without blocking central wooden doors (X=-11.15)
    # Main wall plane sits at X=[-12.84, -12.45]; plinth sits at X=[-13.55, -12.42]
    set_box('Classroom_Foundation_Plinth', -13.55, -12.42, -1.2, 42.2, -0.25, 0.45, col_classroom, mat_stone)
    # Also seal central bay step behind door thresholds cleanly at ground
    set_box('Classroom_Center_Base_Seal', -13.55, -11.40, 17.0, 25.5, -0.25, 0.08, col_classroom, mat_stone)
    # Solid dark interior backing wall behind Classroom windows & masonry
    set_box('Classroom_Backing_Wall', -13.60, -12.88, -1.2, 42.2, -0.25, 14.60, col_classroom, mat_interior)

    # 3. Colonnade Wing (Left / East) - Images 2 & 3 fix:
    # Continuous dark cloister backing wall behind ground arches & upper storeys (seals Z=0..0.41 AND arch tops!)
    set_box('Colonnade_Cloister_Backing_Wall', 14.00, 16.50, -1.2, 42.3, -0.25, 16.55, col_colonnade, mat_interior)
    # Sandstone plinth curb supporting floating middle arcade (Y=6..29, Z=0.405) & cloister floor
    set_box('Colonnade_Cloister_Plinth', 13.08, 14.02, 7.2, 28.5, -0.25, 0.42, col_colonnade, mat_trim)
    # Cloister walkway floor slab under full wing (flush dark stone at Z=0.015 behind column line)
    set_box('Colonnade_Cloister_Walkway_Floor', 12.60, 16.50, -1.2, 42.3, -0.25, 0.015, col_colonnade, mat_ground)
    # Cloister ceiling slab sealing arch soffits from steep upward view (above Z=4.22)
    set_box('Colonnade_Cloister_Ceiling', 13.10, 14.10, -1.0, 42.2, 4.22, 4.65, col_colonnade, mat_interior)

    # 4. South Entrance Wing & SE Corner Junction - Image 2 fix:
    # Solid dark backing behind South arches + extended into SE & SW corners (turns open blue doorway into dark passage!)
    set_box('South_Wing_Backing_Wall', -15.20, 16.60, 43.80, 45.40, -0.25, 14.40, col_south, mat_interior)
    # Ground plinth sealing the Z=0.325 gap under South Wing arches (behind front pier line)
    set_box('South_Base_Plinth', -14.10, 14.10, 41.80, 44.00, -0.25, 0.34, col_south, mat_trim)
    # SE Corner Junction Seal (closes the tall vertical sky gap between South Wing and Colonnade turret!)
    set_box('Corner_SE_Masonry_Seal', 13.85, 16.60, 41.65, 45.40, -0.25, 16.55, col_south, mat_stone)
    # Corner doorway interior wall seal (directly behind the SE corner archway/doorway)
    set_box('Corner_SE_Passage_Backing', 12.60, 16.60, 42.30, 45.40, -0.25, 4.45, col_south, mat_interior)

    # 5. Seal the other 3 Corner Junctions (SW, NE, NW) for 100% watertight courtyard
    set_box('Corner_SW_Masonry_Seal', -15.20, -12.40, 41.65, 45.40, -0.25, 14.60, col_south, mat_stone)
    set_box('Corner_NE_Masonry_Seal', 12.80, 16.60, -5.50, 0.25, -0.25, 16.55, col_colonnade, mat_stone)
    set_box('Corner_NW_Masonry_Seal', -15.20, -12.40, -5.50, 0.25, -0.25, 14.60, col_classroom, mat_stone)

    # Save Quad.blend & St_Xaviers_College_Rebuild.blend (without modifying Walking_may!)
    bpy.ops.wm.save_as_mainfile(filepath=quad_path)
    print("Saved sealed Quad.blend")
    rebuild_path = r'c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend'
    bpy.ops.wm.save_as_mainfile(filepath=rebuild_path)
    print("Saved sealed St_Xaviers_College_Rebuild.blend")

    # Export updated quad.glb (EXCLUDE Walking_may / Quad_Walk_Path so avatar.glb stays clean & separate!)
    bpy.ops.object.select_all(action='DESELECT')
    walk_col = bpy.data.collections.get('Walking_may')
    walk_objs = set(walk_col.all_objects) if walk_col else set()
    for o in bpy.data.objects:
        if o not in walk_objs and o.type in ('MESH', 'EMPTY'):
            # Skip camera target empties
            if not o.name.endswith('_Target'):
                o.select_set(True)
    glb_path = r'c:\Users\tanma\OneDrive\Documents\blender\quad.glb'
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True)
    print("Exported sealed quad.glb")

    # Render exact verification angles matching the 3 user screenshots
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

    # Hide avatar briefly for crisp architectural seal verification or leave on frame 1
    c1 = setup_cam('Cam_Verify_Classroom_Base', (2.0, 26.0, 1.8), (-12.0, 20.0, 3.0), fov=66)
    c2 = setup_cam('Cam_Verify_SE_Corner', (-2.0, 26.0, 2.2), (11.5, 41.0, 4.5), fov=64)
    c3 = setup_cam('Cam_Verify_Colonnade_Base', (-2.0, 26.0, 2.0), (13.5, 16.0, 4.0), fov=66)

    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900

    for cam, fname in [
        (c1, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_1_classroom.png'),
        (c2, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_2_se_corner.png'),
        (c3, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_3_colonnade.png'),
    ]:
        scene.camera = cam
        scene.render.filepath = fname
        bpy.ops.render.render(write_still=True)
        print("Rendered", fname)

if __name__ == '__main__':
    main()
