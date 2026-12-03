import bpy
import bmesh
import math
import mathutils

def main():
    # 1. Open Quad.blend
    quad_path = r'c:\Users\tanma\OneDrive\Documents\blender\Quad.blend'
    bpy.ops.wm.open_mainfile(filepath=quad_path)
    scene = bpy.context.scene

    # Get collections
    col_ground = bpy.data.collections.get('00_Courtyard_Ground')
    col_chapel = bpy.data.collections.get('01_Chapel_Facade')
    col_colonnade = bpy.data.collections.get('02_Colonnade_Wing_Left')
    col_classroom = bpy.data.collections.get('03_Classroom_Wing_Right')
    col_south = bpy.data.collections.get('04_South_Entrance_Wing')
    col_cam = bpy.data.collections.get('05_Cameras_and_Lights')

    # Get existing materials
    mat_trim = bpy.data.materials.get('Mat_SandstoneCreamTrim')
    mat_stone = bpy.data.materials.get('Stylised Rock wall.013')
    mat_ground = bpy.data.materials.get('Mat_QuadCourtDark')
    mat_steel = bpy.data.materials.get('Mat_SteelPost')
    mat_hoop = bpy.data.materials.get('Mat_HoopOrange')
    mat_glass = bpy.data.materials.get('New Glass.002')

    def make_mat(name, base_color, roughness=0.7, metallic=0.0):
        mat = bpy.data.materials.get(name)
        if not mat:
            mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        return mat

    mat_roof = make_mat('Mat_TerracottaRoof', (0.64, 0.22, 0.11, 1.0), roughness=0.75)
    mat_timber = make_mat('Mat_DarkTimberEaves', (0.18, 0.11, 0.07, 1.0), roughness=0.8)
    mat_clock_face = make_mat('Mat_ClockFaceDark', (0.05, 0.06, 0.07, 1.0), roughness=0.4)
    mat_gold = make_mat('Mat_GoldClockTrim', (0.85, 0.68, 0.22, 1.0), roughness=0.3, metallic=0.8)
    mat_interior = make_mat('Mat_InteriorDark', (0.015, 0.015, 0.02, 1.0), roughness=0.95)

    def add_mesh_obj(name, mesh_data, loc, col, mat):
        obj = bpy.data.objects.new(name, mesh_data)
        obj.location = loc
        if mat:
            obj.data.materials.append(mat)
        col.objects.link(obj)
        return obj

    def add_box(name, dim, loc, col, mat, rot=(0,0,0)):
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
    # PHASE 1 POLISH: Chapel Interior Backing, Roof & Clock Medallion
    # =========================================================================
    # Chapel interior volume (blocks sky behind stained glass and open archways)
    add_box('Chapel_Interior_Enclosure', (25.5, 6.0, 16.5), (0.0, -3.2, 8.25), col_chapel, mat_interior)
    # Chapel pitched roof
    add_box('Chapel_Roof_Ridge', (25.0, 5.0, 2.5), (0.0, -2.5, 17.5), col_chapel, mat_roof, rot=(math.radians(15), 0, 0))

    # Clock Face on center gable at (0.0, 0.02, 14.65)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.68, depth=0.08, location=(0.0, 0.02, 14.65), rotation=(math.radians(90), 0, 0))
    clock_obj = bpy.context.active_object
    clock_obj.name = 'Chapel_Clock_Face'
    clock_obj.data.materials.append(mat_clock_face)
    for cl in list(clock_obj.users_collection):
        cl.objects.unlink(clock_obj)
    col_chapel.objects.link(clock_obj)

    # Clock Rim & Hands
    bpy.ops.mesh.primitive_torus_add(major_radius=0.68, minor_radius=0.04, location=(0.0, 0.04, 14.65), rotation=(math.radians(90), 0, 0))
    clock_rim = bpy.context.active_object
    clock_rim.name = 'Chapel_Clock_GoldRim'
    clock_rim.data.materials.append(mat_gold)
    for cl in list(clock_rim.users_collection):
        cl.objects.unlink(clock_rim)
    col_chapel.objects.link(clock_rim)

    add_box('Chapel_Clock_HourHand', (0.05, 0.02, 0.32), (0.0, 0.05, 14.78), col_chapel, mat_gold, rot=(0, math.radians(-35), 0))
    add_box('Chapel_Clock_MinuteHand', (0.035, 0.02, 0.48), (0.0, 0.05, 14.86), col_chapel, mat_gold, rot=(0, math.radians(65), 0))

    # =========================================================================
    # PHASE 2: Left Colonnade Wing (Cloister Arcade, Eaves Roof, Turret Spire)
    # =========================================================================
    # 1. Overhanging timber eaves & cornice along Colonnade wing
    # Colonnade Wing: X in [12.56, 16.35], Y in [-0.74, 42.0], Z_wall = 16.52
    add_box('Colonnade_Cornice_Sandstone', (4.6, 43.5, 0.25), (14.6, 20.6, 16.52), col_colonnade, mat_trim)
    add_box('Colonnade_Timber_Eaves', (5.0, 43.8, 0.15), (14.6, 20.6, 16.68), col_colonnade, mat_timber)
    # Sloped Terracotta Hip Roof
    add_box('Colonnade_Terracotta_Roof', (4.4, 43.4, 1.4), (14.6, 20.6, 17.4), col_colonnade, mat_roof)

    # Timber brackets under eaves (every 2.5m along Y)
    for i in range(17):
        y_pos = 0.5 + i * 2.5
        add_box(f'Colonnade_Eave_Bracket_{i}', (0.15, 0.15, 0.35), (12.4, y_pos, 16.35), col_colonnade, mat_timber, rot=(0, math.radians(45), 0))

    # 2. Cloister Walkway Vaulted Ceiling & Pavement
    add_box('Cloister_Paving_Walkway', (3.4, 42.0, 0.15), (14.4, 20.6, 0.05), col_colonnade, mat_trim)
    add_box('Cloister_Ceiling_Vault', (3.4, 42.0, 0.2), (14.4, 20.6, 4.3), col_colonnade, mat_interior)

    # 3. Northwest Corner Octagonal Gothic Turret Spire (Junction Chapel-Colonnade)
    # Turret position: X = 14.5, Y = -0.5, Z_top = 16.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.65, depth=4.6, location=(14.5, -0.6, 18.8))
    spire_obj = bpy.context.active_object
    spire_obj.name = 'Colonnade_Corner_Turret_Spire'
    # Taper top to form sharp conical octagonal spire
    for v in spire_obj.data.vertices:
        if v.co.z > 0:
            v.co.x *= 0.05
            v.co.y *= 0.05
            v.co.z += 1.2
    spire_obj.data.materials.append(mat_roof)
    for cl in list(spire_obj.users_collection):
        cl.objects.unlink(spire_obj)
    col_colonnade.objects.link(spire_obj)

    # Turret Spire Stone Finial / Cross
    add_box('Turret_Spire_Finial_Base', (0.35, 0.35, 0.4), (14.5, -0.6, 21.8), col_colonnade, mat_trim)
    add_box('Turret_Spire_Cross_V', (0.1, 0.1, 0.9), (14.5, -0.6, 22.3), col_colonnade, mat_trim)
    add_box('Turret_Spire_Cross_H', (0.5, 0.1, 0.1), (14.5, -0.6, 22.45), col_colonnade, mat_trim)

    # =========================================================================
    # PHASE 3: Right Classroom Wing (Steep Roof, Dormer Gables & Finials)
    # =========================================================================
    # Classroom Wing: X in [-13.68, -11.34], Y in [-0.89, 42.15], Z_wall = 14.77
    add_box('Classroom_Cornice_Sandstone', (3.8, 43.5, 0.25), (-12.5, 20.6, 14.85), col_classroom, mat_trim)
    add_box('Classroom_Terracotta_Main_Roof', (3.6, 43.2, 1.8), (-12.5, 20.6, 15.85), col_classroom, mat_roof)

    # Repeating Cross-Gabled Dormers with Stone Finials (at 6 bay locations)
    dormer_y_positions = [2.5, 9.5, 16.5, 23.5, 30.5, 37.5]
    for idx, dy in enumerate(dormer_y_positions):
        # Triangular dormer body
        add_box(f'Classroom_Dormer_Gable_{idx}', (1.5, 3.2, 1.4), (-11.2, dy, 15.6), col_classroom, mat_roof, rot=(0, math.radians(28), 0))
        # Dormer Sandstone Gable Trim
        add_box(f'Classroom_Dormer_Trim_L_{idx}', (0.15, 1.8, 0.15), (-11.0, dy - 0.9, 15.6), col_classroom, mat_trim, rot=(math.radians(35), 0, 0))
        add_box(f'Classroom_Dormer_Trim_R_{idx}', (0.15, 1.8, 0.15), (-11.0, dy + 0.9, 15.6), col_classroom, mat_trim, rot=(math.radians(-35), 0, 0))
        # Dormer Stone Finial / Cross on peak
        add_box(f'Classroom_Dormer_Finial_V_{idx}', (0.08, 0.08, 0.65), (-11.0, dy, 16.6), col_classroom, mat_trim)
        add_box(f'Classroom_Dormer_Finial_H_{idx}', (0.08, 0.35, 0.08), (-11.0, dy, 16.7), col_classroom, mat_trim)

    # =========================================================================
    # PHASE 4: South Entrance Wing (Parapet Coping, Basalt Contrast, South Hoop)
    # =========================================================================
    # Lobby Wing: X in [-13.92, 13.96], Y in [41.43, 45.20], Z_wall = 14.14
    # Clean sandstone parapet coping along top edge (where fake beam was removed)
    add_box('South_Parapet_Cornice_Main', (28.2, 1.4, 0.35), (0.0, 42.0, 14.28), col_south, mat_trim)
    add_box('South_Parapet_Coping_Cap', (28.4, 1.6, 0.15), (0.0, 42.0, 14.50), col_south, mat_trim)

    # Central Entrance Pediment / Stepped Parapet above main gateway
    add_box('South_Entrance_Pediment_Base', (7.5, 1.5, 0.6), (0.0, 42.0, 14.85), col_south, mat_trim)
    add_box('South_Entrance_Pediment_Step1', (5.2, 1.5, 0.5), (0.0, 42.0, 15.35), col_south, mat_trim)
    add_box('South_Entrance_Pediment_Peak', (2.8, 1.5, 0.4), (0.0, 42.0, 15.75), col_south, mat_trim)
    add_box('South_Entrance_Finial', (0.15, 0.15, 0.8), (0.0, 42.0, 16.3), col_south, mat_trim)

    # Reassign recessed wall faces of South Wing to Basalt Stone (Slot 1)
    lobby = bpy.data.objects.get('South_Entrance_Wing_Front')
    if lobby:
        mesh = lobby.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        reassigned = 0
        for f in bm.faces:
            # Faces facing courtyard with center recessed (behind columns)
            if f.normal.y < -0.75 and f.material_index == 2:
                # Center Y of face
                c_y = f.calc_center_median().y
                if c_y > 41.75:
                    f.material_index = 1
                    reassigned += 1
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        print(f'Reassigned {reassigned} lobby wall faces to Kurla Basalt stone!')

    # Basketball Hoop at South baseline (Y = 35.0m baseline)
    # Facing North towards center court
    add_box('Basketball_Post_South_L', (0.12, 0.12, 3.8), (-0.8, 40.65, 1.9), col_ground, mat_steel)
    add_box('Basketball_Post_South_R', (0.12, 0.12, 3.8), (0.8, 40.65, 1.9), col_ground, mat_steel)
    add_box('Basketball_Support_South_L', (0.08, 0.45, 0.08), (-0.8, 40.5, 3.0), col_ground, mat_steel, rot=(math.radians(-25), 0, 0))
    add_box('Basketball_Support_South_R', (0.08, 0.45, 0.08), (0.8, 40.5, 3.0), col_ground, mat_steel, rot=(math.radians(-25), 0, 0))
    add_box('Basketball_Backboard_South', (1.8, 0.08, 1.05), (0.0, 40.32, 3.05), col_ground, mat_trim)
    add_box('Basketball_Target_South', (0.59, 0.09, 0.45), (0.0, 40.32, 2.95), col_ground, mat_hoop)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.02, location=(0.0, 40.08, 2.75))
    b_ring_s = bpy.context.active_object
    b_ring_s.name = 'Basketball_Ring_South'
    b_ring_s.data.materials.append(mat_hoop)
    for cl in list(b_ring_s.users_collection):
        cl.objects.unlink(b_ring_s)
    col_ground.objects.link(b_ring_s)

    # South Free Throw Arc and Key markings
    def add_line(name, dim, loc):
        return add_box(name, dim, loc, col_ground, bpy.data.materials.get('Mat_CourtWhiteLine'))
        
    add_line('Court_Key_South_L', (0.1, 5.8, 0.01), (-2.45, 32.1, 0.01))
    add_line('Court_Key_South_R', (0.1, 5.8, 0.01), (2.45, 32.1, 0.01))
    add_line('Court_Key_South_Top', (4.9, 0.1, 0.01), (0.0, 29.2, 0.01))
    
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.05, location=(0.0, 29.2, 0.01))
    ft_circle_s = bpy.context.active_object
    ft_circle_s.name = 'Court_FT_Circle_South'
    ft_circle_s.scale = (1.0, 1.0, 0.25)
    ft_circle_s.data.materials.append(bpy.data.materials.get('Mat_CourtWhiteLine'))
    for cl in list(ft_circle_s.users_collection):
        cl.objects.unlink(ft_circle_s)
    col_ground.objects.link(ft_circle_s)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=6.75, minor_radius=0.05, location=(0.0, 33.425, 0.01))
    arc_3pt_s = bpy.context.active_object
    arc_3pt_s.name = 'Court_3Pt_Arc_South'
    arc_3pt_s.scale = (1.0, 1.0, 0.25)
    arc_3pt_s.data.materials.append(bpy.data.materials.get('Mat_CourtWhiteLine'))
    for cl in list(arc_3pt_s.users_collection):
        cl.objects.unlink(arc_3pt_s)
    col_ground.objects.link(arc_3pt_s)

    # Save to blend files & export GLB
    rebuild_path = r'c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend'
    bpy.ops.wm.save_as_mainfile(filepath=rebuild_path)
    print(f'Saved to {rebuild_path}')

    bpy.ops.wm.save_as_mainfile(filepath=quad_path)
    print(f'Saved to {quad_path}')

    glb_path = r'c:\Users\tanma\OneDrive\Documents\blender\quad.glb'
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB')
    print(f'Exported to {glb_path}')

    # Render updated courtyard vista & aerial overview
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080

    cam_ground = bpy.data.objects.get('Cam_Courtyard_Vista')
    if cam_ground:
        scene.camera = cam_ground
        scene.render.filepath = r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png'
        bpy.ops.render.render(write_still=True)
        print('Rendered st_xaviers_courtyard_vista.png')

    cam_aerial = bpy.data.objects.get('Cam_Aerial_Overview')
    if cam_aerial:
        scene.camera = cam_aerial
        scene.render.filepath = r'c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png'
        bpy.ops.render.render(write_still=True)
        print('Rendered st_xaviers_aerial_overview.png')

    cam_south = bpy.data.objects.get('Cam_South_Elevated')
    if cam_south:
        scene.camera = cam_south
        scene.render.filepath = r'c:\Users\tanma\OneDrive\Documents\blender\test_south_wing_elevated.png'
        bpy.ops.render.render(write_still=True)
        print('Rendered test_south_wing_elevated.png')

if __name__ == '__main__':
    main()
