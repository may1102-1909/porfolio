import bpy
import bmesh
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

    # Materials
    mat_trim = bpy.data.materials.get('Mat_SandstoneCreamTrim')
    mat_stone = bpy.data.materials.get('Stylised Rock wall.013')
    mat_roof = bpy.data.materials.get('Mat_TerracottaRoof')
    mat_timber = bpy.data.materials.get('Mat_DarkTimberEaves')
    mat_interior = bpy.data.materials.get('Mat_InteriorDark')
    mat_line = bpy.data.materials.get('Mat_CourtWhiteLine')
    mat_steel = bpy.data.materials.get('Mat_SteelPost')
    mat_hoop = bpy.data.materials.get('Mat_HoopOrange')

    def add_box(name, dim, loc, col, mat, rot=(0,0,0)):
        old = bpy.data.objects.get(name)
        if old:
            bpy.data.objects.remove(old, do_unlink=True)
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

    # =========================================================================
    # 1. PHASE 2: Colonnade Wing Roof Eaves & Corner Octagonal Turret Spire
    # =========================================================================
    # Sandstone Cornice & Overhanging Timber Eaves
    add_box('Colonnade_Cornice_Trim', (4.6, 43.5, 0.25), (14.6, 20.6, 16.55), col_colonnade, mat_trim)
    add_box('Colonnade_Timber_Eaves', (5.0, 43.8, 0.15), (14.6, 20.6, 16.70), col_colonnade, mat_timber)
    # Sloped Terracotta Hip Roof
    add_box('Colonnade_Terracotta_Roof', (4.4, 43.4, 1.4), (14.6, 20.6, 17.45), col_colonnade, mat_roof)

    # Northwest Corner Octagonal Gothic Turret Spire (At junction Chapel-Colonnade)
    old_spire = bpy.data.objects.get('Colonnade_Turret_Spire')
    if old_spire:
        bpy.data.objects.remove(old_spire, do_unlink=True)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.65, depth=4.5, location=(14.5, -0.6, 18.75))
    spire_obj = bpy.context.active_object
    spire_obj.name = 'Colonnade_Turret_Spire'
    for v in spire_obj.data.vertices:
        if v.co.z > 0:
            v.co.x *= 0.05
            v.co.y *= 0.05
            v.co.z += 1.2
    spire_obj.data.materials.append(mat_roof)
    for cl in list(spire_obj.users_collection):
        cl.objects.unlink(spire_obj)
    col_colonnade.objects.link(spire_obj)

    add_box('Colonnade_Turret_Finial_V', (0.1, 0.1, 0.9), (14.5, -0.6, 22.3), col_colonnade, mat_trim)
    add_box('Colonnade_Turret_Cross_H', (0.5, 0.1, 0.1), (14.5, -0.6, 22.45), col_colonnade, mat_trim)

    # =========================================================================
    # 2. PHASE 4: South Wing Parapet Coping & Solid Depth
    # =========================================================================
    # Sandstone Cornice along top edge where fake beam was deleted
    add_box('South_Parapet_Cornice_Main', (28.2, 1.4, 0.35), (0.0, 42.0, 14.28), col_south, mat_trim)
    add_box('South_Parapet_Coping_Cap', (28.4, 1.6, 0.15), (0.0, 42.0, 14.50), col_south, mat_trim)

    # Stepped Central Entrance Parapet above main gateway
    add_box('South_Entrance_Parapet_Step1', (5.4, 1.5, 0.5), (0.0, 42.0, 14.9), col_south, mat_trim)
    add_box('South_Entrance_Parapet_Peak', (2.8, 1.5, 0.4), (0.0, 42.0, 15.35), col_south, mat_trim)
    add_box('South_Entrance_Cross_Finial', (0.12, 0.12, 0.7), (0.0, 42.0, 15.85), col_south, mat_trim)

    # Solid backing behind South Wing to prevent hollow sky bleed through upper windows
    add_box('South_Wing_Backing_Wall', (27.8, 1.0, 14.2), (0.0, 44.5, 7.1), col_south, mat_interior)
    add_box('South_Wing_Roof_Slab', (28.0, 3.6, 0.25), (0.0, 43.5, 14.15), col_south, mat_roof)

    # =========================================================================
    # 3. COURTYARD GROUND: South Basketball Hoop & Markings
    # =========================================================================
    add_box('Basketball_Post_South_L', (0.12, 0.12, 3.8), (-0.8, 40.65, 1.9), col_ground, mat_steel)
    add_box('Basketball_Post_South_R', (0.12, 0.12, 3.8), (0.8, 40.65, 1.9), col_ground, mat_steel)
    add_box('Basketball_Support_South_L', (0.08, 0.45, 0.08), (-0.8, 40.5, 3.0), col_ground, mat_steel, rot=(math.radians(-25), 0, 0))
    add_box('Basketball_Support_South_R', (0.08, 0.45, 0.08), (0.8, 40.5, 3.0), col_ground, mat_steel, rot=(math.radians(-25), 0, 0))
    add_box('Basketball_Backboard_South', (1.8, 0.08, 1.05), (0.0, 40.32, 3.05), col_ground, mat_trim)
    add_box('Basketball_Target_South', (0.59, 0.09, 0.45), (0.0, 40.32, 2.95), col_ground, mat_hoop)

    old_ring_s = bpy.data.objects.get('Basketball_Ring_South')
    if old_ring_s:
        bpy.data.objects.remove(old_ring_s, do_unlink=True)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.02, location=(0.0, 40.08, 2.75))
    b_ring_s = bpy.context.active_object
    b_ring_s.name = 'Basketball_Ring_South'
    b_ring_s.data.materials.append(mat_hoop)
    for cl in list(b_ring_s.users_collection):
        cl.objects.unlink(b_ring_s)
    col_ground.objects.link(b_ring_s)

    # South Key & Free Throw markings
    def add_line(name, dim, loc):
        return add_box(name, dim, loc, col_ground, mat_line)

    add_line('Court_Key_South_L', (0.1, 5.8, 0.01), (-2.45, 32.1, 0.01))
    add_line('Court_Key_South_R', (0.1, 5.8, 0.01), (2.45, 32.1, 0.01))
    add_line('Court_Key_South_Top', (4.9, 0.1, 0.01), (0.0, 29.2, 0.01))

    old_ft_s = bpy.data.objects.get('Court_FT_Circle_South')
    if old_ft_s:
        bpy.data.objects.remove(old_ft_s, do_unlink=True)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.05, location=(0.0, 29.2, 0.01))
    ft_circle_s = bpy.context.active_object
    ft_circle_s.name = 'Court_FT_Circle_South'
    ft_circle_s.scale = (1.0, 1.0, 0.25)
    ft_circle_s.data.materials.append(mat_line)
    for cl in list(ft_circle_s.users_collection):
        cl.objects.unlink(ft_circle_s)
    col_ground.objects.link(ft_circle_s)

    old_3pt_s = bpy.data.objects.get('Court_3Pt_Arc_South')
    if old_3pt_s:
        bpy.data.objects.remove(old_3pt_s, do_unlink=True)
    bpy.ops.mesh.primitive_torus_add(major_radius=6.75, minor_radius=0.05, location=(0.0, 33.425, 0.01))
    arc_3pt_s = bpy.context.active_object
    arc_3pt_s.name = 'Court_3Pt_Arc_South'
    arc_3pt_s.scale = (1.0, 1.0, 0.25)
    arc_3pt_s.data.materials.append(mat_line)
    for cl in list(arc_3pt_s.users_collection):
        cl.objects.unlink(arc_3pt_s)
    col_ground.objects.link(arc_3pt_s)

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
        ('Cam_Courtyard_Vista', r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png'),
        ('Cam_Aerial_Overview', r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png'),
        ('Cam_South_Elevated', r'c:\Users\tanma\OneDrive\Documents\blender\test_south_wing_elevated.png'),
        ('Cam_Colonnade_Elevation', r'c:\Users\tanma\OneDrive\Documents\blender\test_colonnade_wing.png'),
        ('Cam_Classroom_Elevation', r'c:\Users\tanma\OneDrive\Documents\blender\test_classroom_wing.png')
    ]

    for cam_name, fpath in views:
        cam_obj = bpy.data.objects.get(cam_name)
        if cam_obj:
            scene.camera = cam_obj
            scene.render.filepath = fpath
            bpy.ops.render.render(write_still=True)
            print(f'Rendered {fpath}')

if __name__ == '__main__':
    main()
