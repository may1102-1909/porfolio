import bpy
import bmesh
import math
import mathutils

def main():
    # 1. Open Quad_Backup.blend as mainfile
    backup_path = r"c:\Users\tanma\OneDrive\Documents\blender\Quad_Backup.blend"
    bpy.ops.wm.open_mainfile(filepath=backup_path)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'METERS'
    
    # 2. Identify the 4 authentic architectural buildings
    chapel = bpy.data.objects.get('quadChapelPhysicalFixed')
    hall = bpy.data.objects.get('quadHallPhysicalFixed')
    reception = bpy.data.objects.get('quadReceptionPhysicalFixed')
    lobby = bpy.data.objects.get('quadLobbyPhysicalFixed')
    
    buildings = [chapel, hall, reception, lobby]
    
    # Remove any extra objects from Quad_Backup
    for o in list(bpy.data.objects):
        if o not in buildings:
            bpy.data.objects.remove(o, do_unlink=True)
            
    # 3. Apply exact metric quadrangle transformation to all 4 buildings
    P0 = mathutils.Vector((-65.0, 5.1854, -3.85))
    S = 26.0 / 96.1573
    rot_z90 = mathutils.Matrix.Rotation(math.radians(90), 4, 'Z')
    trans_negP0 = mathutils.Matrix.Translation(-P0)
    scale_mat = mathutils.Matrix.Diagonal((S, S, S, 1.0))
    T = scale_mat @ rot_z90 @ trans_negP0

    for o in buildings:
        M_total = T @ o.matrix_world.copy()
        o.data.transform(M_total)
        o.matrix_world = mathutils.Matrix.Identity(4)
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, 0)
        o.scale = (1, 1, 1)

    # 4. Remove fake horizontal beam & fake spires from Front Lobby (Z > 14.15m) using bmesh
    if lobby:
        mesh = lobby.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        verts_to_delete = [v for v in bm.verts if v.co.z > 14.15]
        if verts_to_delete:
            bmesh.ops.delete(bm, geom=verts_to_delete, context='VERTS')
            bm.to_mesh(mesh)
            mesh.update()
            print(f"Removed {len(verts_to_delete)} fake beam/spire vertices from Front Entrance Building!")
        bm.free()

    # 5. Clean up old collections and organize new Collections in Blender Outliner
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)

    col_ground = bpy.data.collections.new("00_Courtyard_Ground")
    col_chapel = bpy.data.collections.new("01_Chapel_Facade")
    col_colonnade = bpy.data.collections.new("02_Colonnade_Wing_Left")
    col_classroom = bpy.data.collections.new("03_Classroom_Wing_Right")
    col_south = bpy.data.collections.new("04_South_Entrance_Wing")
    col_cam = bpy.data.collections.new("05_Cameras_and_Lights")

    for c in [col_ground, col_chapel, col_colonnade, col_classroom, col_south, col_cam]:
        scene.collection.children.link(c)

    def move_to_col(obj, col):
        for cl in list(obj.users_collection):
            cl.objects.unlink(obj)
        col.objects.link(obj)

    chapel.name = "Chapel_Facade_Building"
    hall.name = "Colonnade_Arcade_Wing_Left"
    reception.name = "Classroom_Wing_Right"
    lobby.name = "South_Entrance_Wing_Front"

    move_to_col(chapel, col_chapel)
    move_to_col(hall, col_colonnade)
    move_to_col(reception, col_classroom)
    move_to_col(lobby, col_south)

    # 6. Materials Setup (Colors of the Quad matching localhost)
    mat_trim = bpy.data.materials.get('Pillars.020')
    mat_stone = bpy.data.materials.get('Stylised Rock wall.013')
    mat_glass = bpy.data.materials.get('New Glass.002')
    mat_ground = bpy.data.materials.get('Black.010')

    if mat_ground:
        mat_ground.name = "Mat_QuadCourtDark"
        bsdf_g = next((n for n in mat_ground.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf_g:
            bsdf_g.inputs['Base Color'].default_value = (0.015, 0.014, 0.013, 1.0)
            bsdf_g.inputs['Roughness'].default_value = 0.85
            
    if mat_trim:
        mat_trim.name = "Mat_SandstoneCreamTrim"
        bsdf_t = next((n for n in mat_trim.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf_t:
            bsdf_t.inputs['Base Color'].default_value = (0.6038, 0.3515, 0.1384, 1.0)
            bsdf_t.inputs['Roughness'].default_value = 0.55

    def make_mat(name, base_color, roughness=0.7, metallic=0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        return mat

    mat_line = make_mat("Mat_CourtWhiteLine", (0.98, 0.98, 0.98, 1.0), roughness=0.3)
    mat_hoop = make_mat("Mat_HoopOrange", (0.88, 0.28, 0.08, 1.0), roughness=0.45)
    mat_steel = make_mat("Mat_SteelPost", (0.28, 0.30, 0.32, 1.0), roughness=0.4, metallic=0.7)

    def add_box(name, dim, loc, col, mat, rot=(0,0,0)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = dim
        if mat:
            obj.data.materials.append(mat)
        for cl in list(obj.users_collection):
            cl.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    # ========================================================
    # 00. COURTYARD GROUND & REGULATION BASKETBALL COURT
    # ========================================================
    add_box("Courtyard_Paving", (28.0, 46.0, 0.2), (0.0, 21.0, -0.1), col_ground, mat_ground)
    
    def add_line(name, dim, loc):
        return add_box(name, dim, loc, col_ground, mat_line)
        
    add_line("Court_Sideline_L", (0.1, 28.0, 0.01), (-7.5, 21.0, 0.01))
    add_line("Court_Sideline_R", (0.1, 28.0, 0.01), (7.5, 21.0, 0.01))
    add_line("Court_Baseline_Front", (15.0, 0.1, 0.01), (0.0, 7.0, 0.01))
    add_line("Court_Baseline_Back", (15.0, 0.1, 0.01), (0.0, 35.0, 0.01))
    add_line("Court_Center_Line", (15.0, 0.1, 0.01), (0.0, 21.0, 0.01))
    
    # Center Jump Circle
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.05, location=(0.0, 21.0, 0.01))
    c_circle = bpy.context.active_object
    c_circle.name = "Court_Center_Circle"
    c_circle.scale = (1.0, 1.0, 0.25)
    c_circle.data.materials.append(mat_line)
    for cl in list(c_circle.users_collection):
        cl.objects.unlink(c_circle)
    col_ground.objects.link(c_circle)
    
    # Keys & Free Throw Circles
    add_line("Court_Key_L", (0.1, 5.8, 0.01), (-2.45, 9.9, 0.01))
    add_line("Court_Key_R", (0.1, 5.8, 0.01), (2.45, 9.9, 0.01))
    add_line("Court_Key_Top", (4.9, 0.1, 0.01), (0.0, 12.8, 0.01))
    
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.05, location=(0.0, 12.8, 0.01))
    ft_circle = bpy.context.active_object
    ft_circle.name = "Court_FT_Circle"
    ft_circle.scale = (1.0, 1.0, 0.25)
    ft_circle.data.materials.append(mat_line)
    for cl in list(ft_circle.users_collection):
        cl.objects.unlink(ft_circle)
    col_ground.objects.link(ft_circle)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=6.75, minor_radius=0.05, location=(0.0, 8.575, 0.01))
    arc_3pt = bpy.context.active_object
    arc_3pt.name = "Court_3Pt_Arc"
    arc_3pt.scale = (1.0, 1.0, 0.25)
    arc_3pt.data.materials.append(mat_line)
    for cl in list(arc_3pt.users_collection):
        cl.objects.unlink(arc_3pt)
    col_ground.objects.link(arc_3pt)
    
    # Basketball Hoop & Backboard at Chapel End (Y = 1.35m)
    add_box("Basketball_Post_L", (0.12, 0.12, 3.8), (-0.8, 1.35, 1.9), col_ground, mat_steel)
    add_box("Basketball_Post_R", (0.12, 0.12, 3.8), (0.8, 1.35, 1.9), col_ground, mat_steel)
    add_box("Basketball_Support_Arm_L", (0.08, 0.45, 0.08), (-0.8, 1.5, 3.0), col_ground, mat_steel, rot=(math.radians(25), 0, 0))
    add_box("Basketball_Support_Arm_R", (0.08, 0.45, 0.08), (0.8, 1.5, 3.0), col_ground, mat_steel, rot=(math.radians(25), 0, 0))
    add_box("Basketball_Backboard", (1.8, 0.08, 1.05), (0.0, 1.68, 3.05), col_ground, mat_trim)
    add_box("Basketball_Target_Box", (0.59, 0.09, 0.45), (0.0, 1.68, 2.95), col_ground, mat_hoop)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.02, location=(0.0, 1.92, 2.75))
    b_ring = bpy.context.active_object
    b_ring.name = "Basketball_Hoop_Ring"
    b_ring.data.materials.append(mat_hoop)
    for cl in list(b_ring.users_collection):
        cl.objects.unlink(b_ring)
    col_ground.objects.link(b_ring)

    # ========================================================
    # 05. WORLD SKY, LIGHTING & CAMERAS
    # ========================================================
    world = bpy.data.worlds.new("Mumbai_Sky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.62, 0.77, 0.94, 1.0)
        bg.inputs['Strength'].default_value = 0.85
        
    sun_data = bpy.data.lights.new(name="Sun_Mumbai", type='SUN')
    sun_data.energy = 4.8
    sun_data.color = (1.0, 0.97, 0.91)
    sun_obj = bpy.data.objects.new("Sun_Mumbai", sun_data)
    col_cam.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(-54), math.radians(18), math.radians(-32))
    
    fill_data = bpy.data.lights.new(name="Sun_Fill", type='SUN')
    fill_data.energy = 1.6
    fill_data.color = (0.85, 0.90, 1.0)
    fill_obj = bpy.data.objects.new("Sun_Fill", fill_data)
    col_cam.objects.link(fill_obj)
    fill_obj.rotation_euler = (math.radians(-65), math.radians(-25), math.radians(140))

    def setup_tracked_cam(name, loc, target_pos, fov_deg=60):
        cam_data = bpy.data.cameras.new(name)
        cam_obj = bpy.data.objects.new(name, cam_data)
        col_cam.objects.link(cam_obj)
        cam_obj.location = loc
        cam_data.angle = math.radians(fov_deg)
        cam_data.clip_end = 1500
        
        target_obj = bpy.data.objects.new(f"{name}_Target", None)
        target_obj.location = target_pos
        col_cam.objects.link(target_obj)
        
        tt = cam_obj.constraints.new(type='TRACK_TO')
        tt.target = target_obj
        tt.track_axis = 'TRACK_NEGATIVE_Z'
        tt.up_axis = 'UP_Y'
        return cam_obj
        
    # Courtyard Vista: Standing inside quadrangle looking towards Chapel
    cam_ground = setup_tracked_cam("Cam_Courtyard_Vista", (0.0, 34.0, 3.8), (0.0, 0.0, 8.5), fov_deg=66)
    # Aerial Overview: Looking down at all 4 wings
    cam_aerial = setup_tracked_cam("Cam_Aerial_Overview", (0.0, 48.0, 26.0), (0.0, 15.0, 5.0), fov_deg=64)
    
    scene.camera = cam_ground
    
    # 7. Save to BOTH blend files and export GLB
    rebuild_path = r"c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend"
    bpy.ops.wm.save_as_mainfile(filepath=rebuild_path)
    print(f"Saved to {rebuild_path}")
    
    quad_path = r"c:\Users\tanma\OneDrive\Documents\blender\Quad.blend"
    bpy.ops.wm.save_as_mainfile(filepath=quad_path)
    print(f"Saved to {quad_path}")
    
    glb_path = r"c:\Users\tanma\OneDrive\Documents\blender\quad.glb"
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB')
    print(f"Exported to {glb_path}")
    
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    
    scene.camera = cam_ground
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered st_xaviers_courtyard_vista.png")
    
    scene.camera = cam_aerial
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered st_xaviers_aerial_overview.png")

if __name__ == "__main__":
    main()
