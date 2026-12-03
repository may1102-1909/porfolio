import bpy
import math
import mathutils

def main():
    # 1. Reset scene completely
    bpy.ops.wm.read_homefile(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'METERS'
    
    # 2. Append authentic materials and chapel mesh from Quad_Backup.blend
    backup_path = r"c:\Users\tanma\OneDrive\Documents\blender\Quad_Backup.blend"
    with bpy.data.libraries.load(backup_path) as (data_from, data_to):
        data_to.meshes = ['chapel animated.093']
        data_to.materials = ['Pillars.020', 'Stylised Rock wall.013', 'New Glass.002', 'Black.010', 'Material.017']

    mat_trim = bpy.data.materials.get('Pillars.020')
    mat_stone_chapel = bpy.data.materials.get('Stylised Rock wall.013')
    mat_glass = bpy.data.materials.get('New Glass.002')
    mat_ground = bpy.data.materials.get('Black.010')
    mat_timber_orig = bpy.data.materials.get('Material.017')
    
    # Setup Quad Materials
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
            
    if mat_stone_chapel:
        mat_stone_chapel.name = "Mat_KurlaBasalt_Chapel"

    def make_mat(name, base_color, roughness=0.7, metallic=0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        return mat
        
    mat_interior_dark = make_mat("Mat_InteriorDark", (0.025, 0.025, 0.03, 1.0), roughness=0.95)
    mat_line = make_mat("Mat_CourtWhiteLine", (0.98, 0.98, 0.98, 1.0), roughness=0.3)
    mat_roof = make_mat("Mat_TerracottaRoof", (0.68, 0.22, 0.11, 1.0), roughness=0.72)
    mat_hoop = make_mat("Mat_HoopOrange", (0.88, 0.28, 0.08, 1.0), roughness=0.45)
    mat_steel = make_mat("Mat_SteelPost", (0.28, 0.30, 0.32, 1.0), roughness=0.4, metallic=0.7)
    mat_shutters = make_mat("Mat_TimberShutters", (0.32, 0.19, 0.12, 1.0), roughness=0.64)

    # Triplanar Box-Mapped Stone Material for Side Wing Walls
    mat_stone_wings = bpy.data.materials.new("Mat_KurlaBasalt_Wings")
    mat_stone_wings.use_nodes = True
    tree_w = mat_stone_wings.node_tree
    bsdf_w = next(n for n in tree_w.nodes if n.type == 'BSDF_PRINCIPLED')
    tex_coord = tree_w.nodes.new("ShaderNodeTexCoord")
    mapping = tree_w.nodes.new("ShaderNodeMapping")
    mapping.inputs['Scale'].default_value = (0.28, 0.28, 0.28)
    tree_w.links.new(tex_coord.outputs['Object'], mapping.inputs['Vector'])
    
    img_diff = bpy.data.images.get('rockwall_diffuse')
    if img_diff:
        tex_node = tree_w.nodes.new("ShaderNodeTexImage")
        tex_node.image = img_diff
        tex_node.projection = 'BOX'
        tex_node.projection_blend = 0.2
        tree_w.links.new(mapping.outputs['Vector'], tex_node.inputs['Vector'])
        tree_w.links.new(tex_node.outputs['Color'], bsdf_w.inputs['Base Color'])
    else:
        bsdf_w.inputs['Base Color'].default_value = (0.18, 0.18, 0.19, 1.0)
        
    img_norm = bpy.data.images.get('rockwall_normal')
    if img_norm:
        norm_node = tree_w.nodes.new("ShaderNodeTexImage")
        norm_node.image = img_norm
        norm_node.projection = 'BOX'
        norm_node.projection_blend = 0.2
        norm_map = tree_w.nodes.new("ShaderNodeNormalMap")
        norm_map.inputs['Strength'].default_value = 0.65
        tree_w.links.new(mapping.outputs['Vector'], norm_node.inputs['Vector'])
        tree_w.links.new(norm_node.outputs['Color'], norm_map.inputs['Color'])
        tree_w.links.new(norm_map.outputs['Normal'], bsdf_w.inputs['Normal'])
        
    bsdf_w.inputs['Roughness'].default_value = 0.85

    # Collections Setup
    col_chapel = bpy.data.collections.new("01_Chapel_Main_Building")
    col_ground = bpy.data.collections.new("00_Courtyard_Ground")
    col_colonnade = bpy.data.collections.new("02_Colonnade_Wing_Left")
    col_classroom = bpy.data.collections.new("03_Classroom_Wing_Right")
    col_cam = bpy.data.collections.new("04_Cameras_and_Lights")
    
    for c in [col_ground, col_chapel, col_colonnade, col_classroom, col_cam]:
        scene.collection.children.link(c)
        
    def add_box(name, dim, loc, col, mat, rot=(0,0,0)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
        obj = bpy.context.active_object
        obj.name = name
        obj.scale = dim
        if mat:
            obj.data.materials.append(mat)
        for cl in obj.users_collection:
            cl.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    def add_gothic_arch(name_prefix, center_x, center_y, spring_z, apex_z, span, depth, col, mat, face_axis='X'):
        half_span = span / 2.0
        h_rise = apex_z - spring_z
        rafter_len = math.sqrt(half_span**2 + h_rise**2)
        angle = math.atan2(half_span, h_rise)
        if face_axis == 'X':
            add_box(f"{name_prefix}_Arch_L", (depth, depth, rafter_len),
                    (center_x, center_y - half_span/2.0, spring_z + h_rise/2.0),
                    col, mat, rot=(-angle, 0, 0))
            add_box(f"{name_prefix}_Arch_R", (depth, depth, rafter_len),
                    (center_x, center_y + half_span/2.0, spring_z + h_rise/2.0),
                    col, mat, rot=(angle, 0, 0))

    # ========================================================
    # 01. MAIN BUILDING (CHAPEL FACADE REFINED FROM LOCALHOST)
    # ========================================================
    chapel_mesh = data_to.meshes[0]
    chapel_obj = bpy.data.objects.new("Chapel_Main_Building_Detailed", chapel_mesh)
    col_chapel.objects.link(chapel_obj)
    
    S = 26.0 / 1.1086065769
    chapel_obj.scale = (S, S, S)
    chapel_obj.rotation_euler = (math.radians(-90), math.radians(180), 0)
    chapel_obj.location = (0.0, 0.0, 0.50734949 * S)
    
    # Backing Interior Volume with deep dark interior material
    add_box("Chapel_Interior_Volume", (26.0, 12.0, 16.5), (0.0, -6.0, 8.25), col_chapel, mat_interior_dark)

    # ========================================================
    # 00. COURTYARD GROUND & BASKETBALL COURT (DARK QUAD COLOR)
    # ========================================================
    add_box("Courtyard_Paving", (28.0, 46.0, 0.2), (0.0, 22.0, -0.1), col_ground, mat_ground)
    
    # Perimeter Stone Curbs
    add_box("Courtyard_Curb_L", (0.35, 45.8, 0.25), (13.65, 22.0, 0.12), col_ground, mat_trim)
    add_box("Courtyard_Curb_R", (0.35, 45.8, 0.25), (-13.65, 22.0, 0.12), col_ground, mat_trim)
    add_box("Courtyard_Curb_Front", (27.6, 0.35, 0.25), (0.0, 0.35, 0.12), col_ground, mat_trim)
    
    def add_line(name, dim, loc):
        return add_box(name, dim, loc, col_ground, mat_line)
        
    # Regulation Court Lines (28m x 15m) in Crisp White
    add_line("Court_Sideline_L", (0.1, 28.0, 0.01), (-7.5, 22.0, 0.01))
    add_line("Court_Sideline_R", (0.1, 28.0, 0.01), (7.5, 22.0, 0.01))
    add_line("Court_Baseline_Front", (15.0, 0.1, 0.01), (0.0, 8.0, 0.01))
    add_line("Court_Baseline_Back", (15.0, 0.1, 0.01), (0.0, 36.0, 0.01))
    add_line("Court_Center_Line", (15.0, 0.1, 0.01), (0.0, 22.0, 0.01))
    
    # Center Jump Circle (radius 1.8m)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.05, location=(0.0, 22.0, 0.01))
    c_circle = bpy.context.active_object
    c_circle.name = "Court_Center_Circle"
    c_circle.scale = (1.0, 1.0, 0.25)
    c_circle.data.materials.append(mat_line)
    for cl in c_circle.users_collection:
        cl.objects.unlink(c_circle)
    col_ground.objects.link(c_circle)
    
    # Key & Free-Throw Circle & 3-Point Arc
    add_line("Court_Key_L", (0.1, 5.8, 0.01), (-2.45, 10.9, 0.01))
    add_line("Court_Key_R", (0.1, 5.8, 0.01), (2.45, 10.9, 0.01))
    add_line("Court_Key_Top", (4.9, 0.1, 0.01), (0.0, 13.8, 0.01))
    
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.05, location=(0.0, 13.8, 0.01))
    ft_circle = bpy.context.active_object
    ft_circle.name = "Court_FT_Circle"
    ft_circle.scale = (1.0, 1.0, 0.25)
    ft_circle.data.materials.append(mat_line)
    for cl in ft_circle.users_collection:
        cl.objects.unlink(ft_circle)
    col_ground.objects.link(ft_circle)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=6.75, minor_radius=0.05, location=(0.0, 9.575, 0.01))
    arc_3pt = bpy.context.active_object
    arc_3pt.name = "Court_3Pt_Arc"
    arc_3pt.scale = (1.0, 1.0, 0.25)
    arc_3pt.data.materials.append(mat_line)
    for cl in arc_3pt.users_collection:
        cl.objects.unlink(arc_3pt)
    col_ground.objects.link(arc_3pt)
    
    # Basketball Goal Post & Backboard (Chapel End, Y = 1.35m)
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
    for cl in b_ring.users_collection:
        cl.objects.unlink(b_ring)
    col_ground.objects.link(b_ring)

    # ========================================================
    # 02. COLONNADE WING (SCREEN LEFT at +X, X = 13.0 to 23.0)
    # Refined with Kurla Basalt and Warm Sandstone Trim
    # ========================================================
    add_box("Colonnade_Wing_Main_Mass", (10.0, 44.0, 16.5), (18.0, 22.0, 8.25), col_colonnade, mat_stone_wings)
    add_box("Colonnade_Cloister_Void", (3.2, 43.6, 4.3), (14.6, 22.0, 2.15), col_colonnade, mat_interior_dark)
    for di in range(8):
        add_box(f"Col_Inner_Door_{di+1}", (0.2, 1.8, 3.2), (16.2, 4.0 + di * 5.0, 1.6), col_colonnade, mat_timber_orig)
    
    # 10 Cloister Bays with Columns and Gothic Pointed Arches
    for i in range(10):
        ay = 3.0 + i * 4.2
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=3.2, location=(13.1, ay - 1.0, 1.6))
        col_a = bpy.context.active_object
        col_a.name = f"Colonnade_Pillar_{i+1}_A"
        col_a.data.materials.append(mat_trim)
        for cl in col_a.users_collection:
            cl.objects.unlink(col_a)
        col_colonnade.objects.link(col_a)
        
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=3.2, location=(13.1, ay + 1.0, 1.6))
        col_b = bpy.context.active_object
        col_b.name = f"Colonnade_Pillar_{i+1}_B"
        col_b.data.materials.append(mat_trim)
        for cl in col_b.users_collection:
            cl.objects.unlink(col_b)
        col_colonnade.objects.link(col_b)
        
        add_box(f"Col_Cap_{i+1}", (0.55, 2.5, 0.35), (13.1, ay, 3.35), col_colonnade, mat_trim)
        add_box(f"Col_Base_{i+1}", (0.55, 2.5, 0.25), (13.1, ay, 0.12), col_colonnade, mat_trim)
        add_gothic_arch(f"Cloister_Arch_{i+1}", 13.08, ay, 3.4, 4.4, 3.8, 0.32, col_colonnade, mat_trim, face_axis='X')
        
        # 1st Floor Arched Window Pair
        add_box(f"Col_1F_Win_L_{i+1}", (0.12, 0.75, 2.3), (12.92, ay - 0.7, 6.8), col_colonnade, mat_glass)
        add_box(f"Col_1F_Win_R_{i+1}", (0.12, 0.75, 2.3), (12.92, ay + 0.7, 6.8), col_colonnade, mat_glass)
        add_box(f"Col_1F_Trim_{i+1}", (0.18, 2.4, 2.6), (12.9, ay, 6.8), col_colonnade, mat_trim)
        add_gothic_arch(f"Col_1F_Arch_{i+1}", 12.88, ay, 7.9, 8.8, 2.4, 0.22, col_colonnade, mat_trim, face_axis='X')
        
        # 2nd Floor Arched Window with Open Louvered Timber Shutters
        add_box(f"Col_2F_Win_{i+1}", (0.12, 1.4, 2.5), (12.92, ay, 10.8), col_colonnade, mat_glass)
        add_box(f"Col_2F_Trim_{i+1}", (0.18, 2.2, 2.8), (12.9, ay, 10.8), col_colonnade, mat_trim)
        add_gothic_arch(f"Col_2F_Arch_{i+1}", 12.88, ay, 12.0, 12.9, 2.2, 0.22, col_colonnade, mat_trim, face_axis='X')
        add_box(f"Col_Shutter_L_{i+1}", (0.08, 0.65, 2.3), (12.82, ay - 1.25, 10.7), col_colonnade, mat_shutters, rot=(0, 0, math.radians(-35)))
        add_box(f"Col_Shutter_R_{i+1}", (0.08, 0.65, 2.3), (12.82, ay + 1.25, 10.7), col_colonnade, mat_shutters, rot=(0, 0, math.radians(35)))
        
        # 3rd Floor Upper Casement Window Row
        add_box(f"Col_3F_Win_{i+1}", (0.12, 1.6, 1.6), (12.92, ay, 14.5), col_colonnade, mat_glass)
        add_box(f"Col_3F_Trim_{i+1}", (0.18, 2.2, 1.8), (12.9, ay, 14.5), col_colonnade, mat_trim)
        
    # Horizontal String Courses along Colonnade Facade
    add_box("Col_String_1F", (0.35, 44.2, 0.28), (12.85, 22.0, 4.4), col_colonnade, mat_trim)
    add_box("Col_String_2F", (0.35, 44.2, 0.28), (12.85, 22.0, 8.8), col_colonnade, mat_trim)
    add_box("Col_String_3F", (0.35, 44.2, 0.28), (12.85, 22.0, 12.9), col_colonnade, mat_trim)
    
    # Overhanging Eaves with Wooden Bracket Rafters
    add_box("Col_Roof_Overhang", (1.2, 44.4, 0.35), (12.4, 22.0, 16.7), col_colonnade, mat_roof)
    for b_idx in range(22):
        by = 1.0 + b_idx * 2.0
        add_box(f"Col_Eaves_Bracket_{b_idx+1}", (0.8, 0.18, 0.45), (12.6, by, 16.35), col_colonnade, mat_shutters)
        
    # Octagonal Corner Turret Tower at junction with Chapel (X = 13.5, Y = 1.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.65, depth=18.5, location=(13.5, 1.0, 9.25))
    turret_body = bpy.context.active_object
    turret_body.name = "Col_Turret_Body"
    turret_body.data.materials.append(mat_stone_wings)
    for cl in turret_body.users_collection:
        cl.objects.unlink(turret_body)
    col_colonnade.objects.link(turret_body)
    
    for ti, tz in enumerate([6.5, 11.5, 15.5]):
        add_box(f"Turret_Slit_{ti+1}", (0.1, 0.25, 1.2), (12.0, 1.0, tz), col_colonnade, mat_glass)
    
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.9, depth=0.6, location=(13.5, 1.0, 18.8))
    turret_cornice = bpy.context.active_object
    turret_cornice.name = "Col_Turret_Cornice"
    turret_cornice.data.materials.append(mat_trim)
    for cl in turret_cornice.users_collection:
        cl.objects.unlink(turret_cornice)
    col_colonnade.objects.link(turret_cornice)
    
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.85, radius2=0.04, depth=5.4, location=(13.5, 1.0, 21.8))
    turret_spire = bpy.context.active_object
    turret_spire.name = "Col_Turret_Spire"
    turret_spire.data.materials.append(mat_trim)
    for cl in turret_spire.users_collection:
        cl.objects.unlink(turret_spire)
    col_colonnade.objects.link(turret_spire)
    add_box("Turret_Finial_Cross", (0.15, 0.15, 0.8), (13.5, 1.0, 24.8), col_colonnade, mat_trim)

    # ========================================================
    # 03. CLASSROOM WING (SCREEN RIGHT at -X, X = -23.0 to -13.0)
    # Refined with Kurla Basalt, Cream Trims, Terracotta Roof
    # ========================================================
    add_box("Classroom_Wing_Main_Mass", (10.0, 44.0, 15.5), (-18.0, 22.0, 7.75), col_classroom, mat_stone_wings)
    
    # Steep Pitched Terracotta Hip Roof
    add_box("Classroom_Roof_Base", (10.2, 44.4, 4.8), (-18.0, 22.0, 17.9), col_classroom, mat_roof)
    add_box("Classroom_Roof_Ridge", (1.2, 42.0, 0.45), (-18.0, 22.0, 20.4), col_classroom, mat_roof)
    
    # Horizontal Sandstone String Courses
    add_box("Classroom_String_GF", (0.35, 44.2, 0.28), (-12.85, 22.0, 4.2), col_classroom, mat_trim)
    add_box("Classroom_String_1F", (0.35, 44.2, 0.28), (-12.85, 22.0, 8.4), col_classroom, mat_trim)
    add_box("Classroom_String_2F", (0.35, 44.2, 0.28), (-12.85, 22.0, 12.4), col_classroom, mat_trim)
    add_box("Classroom_String_Cornice", (0.55, 44.4, 0.45), (-12.8, 22.0, 15.5), col_classroom, mat_trim)
    
    # 10 Bays along Classroom Facade
    for i in range(10):
        wy = 3.0 + i * 4.2
        add_box(f"Class_GF_Win_{i+1}", (0.12, 1.8, 2.6), (-12.92, wy, 2.2), col_classroom, mat_glass)
        add_box(f"Class_GF_Trim_{i+1}", (0.2, 2.2, 2.9), (-12.88, wy, 2.2), col_classroom, mat_trim)
        add_gothic_arch(f"Class_GF_Arch_{i+1}", -12.85, wy, 3.4, 4.1, 2.2, 0.22, col_classroom, mat_trim, face_axis='X')
        
        add_box(f"Class_1F_Win_L_{i+1}", (0.12, 0.75, 2.3), (-12.92, wy - 0.65, 6.4), col_classroom, mat_glass)
        add_box(f"Class_1F_Win_R_{i+1}", (0.12, 0.75, 2.3), (-12.92, wy + 0.65, 6.4), col_classroom, mat_glass)
        add_box(f"Class_1F_Trim_{i+1}", (0.2, 2.3, 2.6), (-12.88, wy, 6.4), col_classroom, mat_trim)
        add_gothic_arch(f"Class_1F_Arch_{i+1}", -12.85, wy, 7.5, 8.3, 2.3, 0.22, col_classroom, mat_trim, face_axis='X')
        
        add_box(f"Class_2F_Win_L_{i+1}", (0.12, 0.75, 2.2), (-12.92, wy - 0.65, 10.4), col_classroom, mat_glass)
        add_box(f"Class_2F_Win_R_{i+1}", (0.12, 0.75, 2.2), (-12.92, wy + 0.65, 10.4), col_classroom, mat_glass)
        add_box(f"Class_2F_Trim_{i+1}", (0.2, 2.3, 2.5), (-12.88, wy, 10.4), col_classroom, mat_trim)
        add_gothic_arch(f"Class_2F_Arch_{i+1}", -12.85, wy, 11.4, 12.2, 2.3, 0.22, col_classroom, mat_trim, face_axis='X')
        
        add_box(f"Class_3F_Win_{i+1}", (0.12, 1.6, 1.5), (-12.92, wy, 14.1), col_classroom, mat_glass)
        add_box(f"Class_3F_Trim_{i+1}", (0.2, 2.2, 1.7), (-12.88, wy, 14.1), col_classroom, mat_trim)
        
    # Central Cross-Gable Pavilion
    add_box("Class_Pavilion_Mass", (1.4, 6.8, 6.0), (-12.4, 22.0, 16.5), col_classroom, mat_stone_wings)
    add_box("Class_Pavilion_Barge_L", (0.35, 4.4, 0.3), (-12.2, 20.4, 19.4), col_classroom, mat_trim, rot=(math.radians(38), 0, 0))
    add_box("Class_Pavilion_Barge_R", (0.35, 4.4, 0.3), (-12.2, 23.6, 19.4), col_classroom, mat_trim, rot=(math.radians(-38), 0, 0))
    
    # 8-Spoke Rose / Wheel Window
    bpy.ops.mesh.primitive_torus_add(major_radius=0.95, minor_radius=0.12, location=(-12.2, 22.0, 18.8), rotation=(0, math.radians(90), 0))
    pav_rose = bpy.context.active_object
    pav_rose.name = "Class_Pavilion_Rose_Rim"
    pav_rose.data.materials.append(mat_trim)
    for cl in pav_rose.users_collection:
        cl.objects.unlink(pav_rose)
    col_classroom.objects.link(pav_rose)
    add_box("Class_Pavilion_Rose_Glass", (0.1, 1.7, 1.7), (-12.25, 22.0, 18.8), col_classroom, mat_glass)
    for sp_i in range(4):
        ang = sp_i * 45
        add_box(f"Class_Rose_Spoke_{sp_i+1}", (0.14, 1.8, 0.08), (-12.18, 22.0, 18.8), col_classroom, mat_trim, rot=(math.radians(ang), 0, 0))
    add_box("Class_Pavilion_Cross_V", (0.28, 0.28, 1.2), (-12.2, 22.0, 21.2), col_classroom, mat_trim)
    add_box("Class_Pavilion_Cross_H", (0.28, 0.8, 0.28), (-12.2, 22.0, 21.3), col_classroom, mat_trim)
    
    for p_id, py_off in enumerate([-1.6, 0.0, 1.6]):
        add_box(f"Class_Pavilion_Win_{p_id}", (0.12, 0.85, 2.4), (-12.22, 22.0 + py_off, 16.5), col_classroom, mat_glass)
        add_box(f"Class_Pavilion_Win_Trim_{p_id}", (0.2, 1.1, 2.5), (-12.18, 22.0 + py_off, 16.5), col_classroom, mat_trim)
        
    # 6 Steep Triangular Roof Dormers
    dormer_y = [5.5, 11.0, 16.5, 27.5, 33.0, 38.5]
    for idx, dy in enumerate(dormer_y):
        add_box(f"Class_Dormer_Wall_{idx+1}", (2.2, 2.5, 2.6), (-13.8, dy, 17.2), col_classroom, mat_stone_wings)
        add_box(f"Class_Dormer_Barge_L_{idx+1}", (0.15, 1.6, 0.2), (-12.65, dy - 0.6, 18.2), col_classroom, mat_trim, rot=(math.radians(40), 0, 0))
        add_box(f"Class_Dormer_Barge_R_{idx+1}", (0.15, 1.6, 0.2), (-12.65, dy + 0.6, 18.2), col_classroom, mat_trim, rot=(math.radians(-40), 0, 0))
        add_box(f"Class_Dormer_Win_L_{idx+1}", (0.12, 0.55, 1.2), (-12.68, dy - 0.45, 17.0), col_classroom, mat_glass)
        add_box(f"Class_Dormer_Win_R_{idx+1}", (0.12, 0.55, 1.2), (-12.68, dy + 0.45, 17.0), col_classroom, mat_glass)
        add_box(f"Class_Dormer_Win_Trim_{idx+1}", (0.15, 1.8, 1.4), (-12.66, dy, 17.0), col_classroom, mat_trim)
        add_box(f"Class_Dormer_Roof_{idx+1}", (2.4, 2.6, 1.4), (-14.0, dy, 18.2), col_classroom, mat_roof)

    # ========================================================
    # 04. WORLD SKY, LIGHTS & CAMERAS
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
        
    cam_ground = setup_tracked_cam("Cam_Courtyard_Vista", (0.0, 36.5, 3.8), (0.0, 0.0, 8.8), fov_deg=66)
    cam_aerial = setup_tracked_cam("Cam_Aerial_Overview", (0.0, 44.0, 22.0), (0.0, 7.0, 5.5), fov_deg=60)
    
    scene.camera = cam_ground
    
    # Save Blend files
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
