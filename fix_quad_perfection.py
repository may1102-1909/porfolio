import bpy
import bmesh
import math
import mathutils

def main():
    quad_path = r'c:\Users\tanma\OneDrive\Documents\blender\Quad.blend'
    bpy.ops.wm.open_mainfile(filepath=quad_path)
    scene = bpy.context.scene

    col_chapel = bpy.data.collections.get('01_Chapel_Facade')
    col_colonnade = bpy.data.collections.get('02_Colonnade_Wing_Left')
    col_classroom = bpy.data.collections.get('03_Classroom_Wing_Right')
    col_south = bpy.data.collections.get('04_South_Entrance_Wing')
    col_cam = bpy.data.collections.get('05_Cameras_and_Lights')
    col_ground = bpy.data.collections.get('00_Courtyard_Ground')

    # 1. Remove accidental chapel occluders that covered the chapel facade
    objs_to_remove = [
        'Chapel_Interior_Enclosure', 'Chapel_Roof_Ridge', 
        'Chapel_Clock_Face', 'Chapel_Clock_GoldRim', 
        'Chapel_Clock_HourHand', 'Chapel_Clock_MinuteHand'
    ]
    for name in objs_to_remove:
        obj = bpy.data.objects.get(name)
        if obj:
            bpy.data.objects.remove(obj, do_unlink=True)
            print(f'Removed {name}')

    # If an interior backdrop is needed, place it safely BEHIND the chapel at Y = -7.0m
    mat_interior = bpy.data.materials.get('Mat_InteriorDark')
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -8.0, 9.0))
    bg_wall = bpy.context.active_object
    bg_wall.name = 'Chapel_Backdrop_Wall'
    bg_wall.scale = (28.0, 1.0, 18.0)
    bg_wall.data.materials.append(mat_interior)
    for cl in list(bg_wall.users_collection):
        cl.objects.unlink(bg_wall)
    col_chapel.objects.link(bg_wall)

    # 2. Refine Classroom Wing Roof & Dormers
    # Classroom Wing: X in [-13.68, -11.34], Y in [-0.89, 42.15], Z_wall = 14.77
    mat_roof = bpy.data.materials.get('Mat_TerracottaRoof')
    mat_trim = bpy.data.materials.get('Mat_SandstoneCreamTrim')

    # Remove previous dormer objects to rebuild cleanly
    for o in list(col_classroom.objects):
        if 'Dormer' in o.name or 'Roof' in o.name or 'Cornice' in o.name:
            bpy.data.objects.remove(o, do_unlink=True)

    def add_box_to(name, dim, loc, col, mat, rot=(0,0,0)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = dim
        if mat:
            obj.data.materials.clear()
            obj.data.materials.append(mat)
        for cl in list(obj.users_collection):
            cl.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    # Main Classroom Wing Terracotta Pitched Roof
    # Centered at X = -12.6, width = 3.2m, length = 43.2m, rising from Z = 14.75 to Z = 16.6
    add_box_to('Classroom_Cornice_Trim', (3.4, 43.4, 0.25), (-12.6, 20.6, 14.8), col_classroom, mat_trim)
    add_box_to('Classroom_Roof_Pitched', (3.0, 43.2, 1.5), (-12.6, 20.6, 15.6), col_classroom, mat_roof)

    # Cross-Gabled Dormers along Classroom wing (6 bays at Y = 2.5, 9.5, 16.5, 23.5, 30.5, 37.5)
    dormer_ys = [2.5, 9.5, 16.5, 23.5, 30.5, 37.5]
    for idx, dy in enumerate(dormer_ys):
        # Dormer roof gable protruding forward toward courtyard
        add_box_to(f'Classroom_Dormer_Gable_{idx}', (1.8, 2.6, 1.1), (-11.8, dy, 15.6), col_classroom, mat_roof, rot=(0, math.radians(22), 0))
        # Dormer Sandstone Gable Facing (facing into courtyard)
        add_box_to(f'Classroom_Dormer_Face_{idx}', (0.1, 2.4, 1.1), (-11.1, dy, 15.5), col_classroom, mat_trim)
        # Stone Cross / Finial atop each gable
        add_box_to(f'Classroom_Dormer_Cross_V_{idx}', (0.08, 0.08, 0.6), (-11.1, dy, 16.35), col_classroom, mat_trim)
        add_box_to(f'Classroom_Dormer_Cross_H_{idx}', (0.08, 0.32, 0.08), (-11.1, dy, 16.45), col_classroom, mat_trim)

    # 3. Setup All Tracked Cameras Permanently
    def setup_tracked_cam(name, loc, target_pos, fov_deg=65):
        old_cam = bpy.data.objects.get(name)
        if old_cam:
            bpy.data.objects.remove(old_cam, do_unlink=True)
        old_tgt = bpy.data.objects.get(f'{name}_Target')
        if old_tgt:
            bpy.data.objects.remove(old_tgt, do_unlink=True)
            
        cam_data = bpy.data.cameras.new(name)
        cam_obj = bpy.data.objects.new(name, cam_data)
        col_cam.objects.link(cam_obj)
        cam_obj.location = loc
        cam_data.angle = math.radians(fov_deg)
        cam_data.clip_end = 1500
        
        target_obj = bpy.data.objects.new(f'{name}_Target', None)
        target_obj.location = target_pos
        col_cam.objects.link(target_obj)
        
        tt = cam_obj.constraints.new(type='TRACK_TO')
        tt.target = target_obj
        tt.track_axis = 'TRACK_NEGATIVE_Z'
        tt.up_axis = 'UP_Y'
        return cam_obj

    cam_vista = setup_tracked_cam('Cam_Courtyard_Vista', (0.0, 36.5, 3.8), (0.0, 0.0, 8.8), fov_deg=66)
    cam_aerial = setup_tracked_cam('Cam_Aerial_Overview', (0.0, 48.0, 26.0), (0.0, 16.0, 5.0), fov_deg=64)
    cam_south = setup_tracked_cam('Cam_South_Elevated', (0.0, 6.0, 8.5), (0.0, 43.0, 6.5), fov_deg=66)
    cam_col = setup_tracked_cam('Cam_Colonnade_Elevation', (-6.0, 21.0, 5.0), (14.0, 21.0, 7.0), fov_deg=70)
    cam_cls = setup_tracked_cam('Cam_Classroom_Elevation', (6.0, 21.0, 5.0), (-13.0, 21.0, 7.0), fov_deg=70)

    # Save to BOTH blend files and export GLB
    rebuild_path = r'c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend'
    bpy.ops.wm.save_as_mainfile(filepath=rebuild_path)
    print(f'Saved to {rebuild_path}')

    bpy.ops.wm.save_as_mainfile(filepath=quad_path)
    print(f'Saved to {quad_path}')

    glb_path = r'c:\Users\tanma\OneDrive\Documents\blender\quad.glb'
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB')
    print(f'Exported to {glb_path}')

    # Render all 5 views
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080

    views = [
        (cam_vista, r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png'),
        (cam_aerial, r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png'),
        (cam_south, r'c:\Users\tanma\OneDrive\Documents\blender\test_south_wing_elevated.png'),
        (cam_col, r'c:\Users\tanma\OneDrive\Documents\blender\test_colonnade_wing.png'),
        (cam_cls, r'c:\Users\tanma\OneDrive\Documents\blender\test_classroom_wing.png')
    ]

    for cam, fpath in views:
        scene.camera = cam
        scene.render.filepath = fpath
        bpy.ops.render.render(write_still=True)
        print(f'Rendered {fpath}')

if __name__ == '__main__':
    main()
