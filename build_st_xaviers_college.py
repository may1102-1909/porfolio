import bpy
import math
import mathutils

def main():
    # 1. Reset to completely fresh file
    bpy.ops.wm.read_homefile(use_empty=True)
    
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = 'METERS'
    
    # 2. Collections Setup
    col_ground = bpy.data.collections.new("00_Courtyard_Ground")
    col_chapel = bpy.data.collections.new("01_Chapel_Facade")
    col_left = bpy.data.collections.new("02_Left_Colonnade_Wing")
    col_right = bpy.data.collections.new("03_Right_Classroom_Wing")
    col_cam = bpy.data.collections.new("04_Cameras_and_Lights")
    
    for c in [col_ground, col_chapel, col_left, col_right, col_cam]:
        scene.collection.children.link(c)
        
    # 3. Materials Setup
    def make_mat(name, base_color, roughness=0.7, metallic=0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        return mat
        
    # Kurla Basalt Stone (Procedural noise & bump)
    mat_stone = bpy.data.materials.new("Mat_BasaltStone")
    mat_stone.use_nodes = True
    tree = mat_stone.node_tree
    bsdf_stone = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    tex_coord = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs['Scale'].default_value = 18.0
    noise.inputs['Detail'].default_value = 6.0
    tree.links.new(tex_coord.outputs['Object'], noise.inputs['Vector'])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.15, 0.15, 0.16, 1.0) # Deep charcoal basalt
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.30, 0.29, 0.28, 1.0) # Slate grey
    tree.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    tree.links.new(ramp.outputs['Color'], bsdf_stone.inputs['Base Color'])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.03
    tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], bsdf_stone.inputs['Normal'])
    bsdf_stone.inputs['Roughness'].default_value = 0.88
    
    # Porbandar Limestone Trim
    mat_trim = make_mat("Mat_CreamTrim", (0.88, 0.84, 0.74, 1.0), roughness=0.65)
    
    # Mangalore Terracotta Roof
    mat_roof = make_mat("Mat_TerracottaRoof", (0.64, 0.24, 0.14, 1.0), roughness=0.75)
    
    # Gothic Leaded Glass
    mat_glass = make_mat("Mat_GothicGlass", (0.06, 0.10, 0.16, 1.0), roughness=0.06)
    bsdf_glass = next(n for n in mat_glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf_glass.inputs['Coat Weight'].default_value = 0.5
    bsdf_glass.inputs['Coat Roughness'].default_value = 0.02
    bsdf_glass.inputs['IOR'].default_value = 1.52
    
    # Courtyard Paving & Court Markings
    mat_paving = make_mat("Mat_CourtyardPaving", (0.35, 0.35, 0.34, 1.0), roughness=0.85)
    mat_line = make_mat("Mat_CourtWhiteLine", (0.95, 0.95, 0.95, 1.0), roughness=0.35)
    mat_timber = make_mat("Mat_DarkTimber", (0.22, 0.12, 0.08, 1.0), roughness=0.7)
    
    # Box Helper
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

    # ========================================================
    # 00. COURTYARD GROUND & BASKETBALL COURT
    # ========================================================
    add_box("Courtyard_Paving", (28.0, 46.0, 0.2), (0.0, 22.0, -0.1), col_ground, mat_paving)
    
    # Basketball Regulation Court Lines (28m x 15m)
    def add_line(name, dim, loc):
        return add_box(name, dim, loc, col_ground, mat_line)
        
    add_line("Court_Sideline_L", (0.08, 28.0, 0.01), (-7.5, 22.0, 0.01))
    add_line("Court_Sideline_R", (0.08, 28.0, 0.01), (7.5, 22.0, 0.01))
    add_line("Court_Baseline_Front", (15.0, 0.08, 0.01), (0.0, 8.0, 0.01))
    add_line("Court_Baseline_Back", (15.0, 0.08, 0.01), (0.0, 36.0, 0.01))
    add_line("Court_Center_Line", (15.0, 0.08, 0.01), (0.0, 22.0, 0.01))
    
    # Center Jump Circle (radius 1.8m)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.04, location=(0.0, 22.0, 0.01))
    c_circle = bpy.context.active_object
    c_circle.name = "Court_Center_Circle"
    c_circle.scale = (1.0, 1.0, 0.25)
    c_circle.data.materials.append(mat_line)
    for cl in c_circle.users_collection:
        cl.objects.unlink(c_circle)
    col_ground.objects.link(c_circle)
    
    # Key & 3-Point Arc
    add_line("Court_Key_L", (0.08, 5.8, 0.01), (-2.45, 10.9, 0.01))
    add_line("Court_Key_R", (0.08, 5.8, 0.01), (2.45, 10.9, 0.01))
    add_line("Court_Key_Top", (4.9, 0.08, 0.01), (0.0, 13.8, 0.01))
    
    bpy.ops.mesh.primitive_torus_add(major_radius=1.8, minor_radius=0.04, location=(0.0, 13.8, 0.01))
    ft_circle = bpy.context.active_object
    ft_circle.name = "Court_FT_Circle"
    ft_circle.scale = (1.0, 1.0, 0.25)
    ft_circle.data.materials.append(mat_line)
    for cl in ft_circle.users_collection:
        cl.objects.unlink(ft_circle)
    col_ground.objects.link(ft_circle)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=6.75, minor_radius=0.04, location=(0.0, 9.575, 0.01))
    arc_3pt = bpy.context.active_object
    arc_3pt.name = "Court_3Pt_Arc"
    arc_3pt.scale = (1.0, 1.0, 0.25)
    arc_3pt.data.materials.append(mat_line)
    for cl in arc_3pt.users_collection:
        cl.objects.unlink(arc_3pt)
    col_ground.objects.link(arc_3pt)
    
    # Basketball Hoop & Backboard at Chapel End (mounted at Y = 1.25m)
    add_box("Basketball_Post_L", (0.12, 0.12, 3.8), (-0.8, 1.25, 1.9), col_ground, mat_trim)
    add_box("Basketball_Post_R", (0.12, 0.12, 3.8), (0.8, 1.25, 1.9), col_ground, mat_trim)
    add_box("Basketball_Backboard", (1.8, 0.08, 1.05), (0.0, 1.4, 3.05), col_ground, mat_trim)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.02, location=(0.0, 1.6, 2.75))
    b_ring = bpy.context.active_object
    b_ring.name = "Basketball_Hoop_Ring"
    b_ring.data.materials.append(mat_roof)
    for cl in b_ring.users_collection:
        cl.objects.unlink(b_ring)
    col_ground.objects.link(b_ring)

    # ========================================================
    # 01. CENTER CHAPEL FACADE (5 Bays, Symmetrical, Gothic)
    # ========================================================
    add_box("Chapel_Main_Mass", (26.0, 10.0, 16.5), (0.0, -5.0, 8.25), col_chapel, mat_stone)
    
    # Stepped Center Gable (4 steps rising to 21.6m)
    step_widths = [5.2, 4.4, 3.4, 2.2]
    step_heights = [17.5, 18.8, 20.0, 21.2]
    for i in range(4):
        add_box(f"Chapel_Gable_Step_{i+1}", (step_widths[i], 10.2, 1.4), (0.0, -5.0, step_heights[i]), col_chapel, mat_stone)
        add_box(f"Chapel_Gable_Trim_{i+1}", (step_widths[i] + 0.3, 0.4, 0.2), (0.0, 0.12, step_heights[i] + 0.65), col_chapel, mat_trim)
        
    # Crowning Celtic Cross on peak
    add_box("Chapel_Crowning_Cross_V", (0.35, 0.35, 1.6), (0.0, 0.15, 22.7), col_chapel, mat_trim)
    add_box("Chapel_Crowning_Cross_H", (1.1, 0.35, 0.35), (0.0, 0.15, 22.8), col_chapel, mat_trim)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.05, location=(0.0, 0.15, 22.8), rotation=(math.radians(90), 0, 0))
    cross_ring = bpy.context.active_object
    cross_ring.name = "Chapel_Cross_Ring"
    cross_ring.data.materials.append(mat_trim)
    for cl in cross_ring.users_collection:
        cl.objects.unlink(cross_ring)
    col_chapel.objects.link(cross_ring)
    
    # Clock Face & Carved Rosette Medallion
    bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.15, location=(0.0, 0.2, 20.4), rotation=(math.radians(90), 0, 0))
    clock_obj = bpy.context.active_object
    clock_obj.name = "Chapel_Clock_Face"
    clock_obj.data.materials.append(mat_trim)
    for cl in clock_obj.users_collection:
        cl.objects.unlink(clock_obj)
    col_chapel.objects.link(clock_obj)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.12, location=(0.0, 0.2, 18.4), rotation=(math.radians(90), 0, 0))
    rosette_rim = bpy.context.active_object
    rosette_rim.name = "Chapel_Rosette_Rim"
    rosette_rim.data.materials.append(mat_trim)
    for cl in rosette_rim.users_collection:
        cl.objects.unlink(rosette_rim)
    col_chapel.objects.link(rosette_rim)
    
    # 6 Buttress Piers & Crocketed Pinnacles
    pier_x = [-13.0, -7.8, -2.6, 2.6, 7.8, 13.0]
    for i, px in enumerate(pier_x):
        add_box(f"Buttress_Shaft_{i+1}", (0.8, 0.8, 16.5), (px, 0.35, 8.25), col_chapel, mat_trim)
        add_box(f"Pinnacle_Plinth_{i+1}", (0.9, 0.9, 0.5), (px, 0.35, 16.75), col_chapel, mat_trim)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.4, depth=1.2, location=(px, 0.35, 17.6))
        p_shaft = bpy.context.active_object
        p_shaft.name = f"Pinnacle_Shaft_{i+1}"
        p_shaft.data.materials.append(mat_trim)
        for cl in p_shaft.users_collection:
            cl.objects.unlink(p_shaft)
        col_chapel.objects.link(p_shaft)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.42, radius2=0.02, depth=2.0, location=(px, 0.35, 19.2))
        p_spire = bpy.context.active_object
        p_spire.name = f"Pinnacle_Spire_{i+1}"
        p_spire.data.materials.append(mat_trim)
        for cl in p_spire.users_collection:
            cl.objects.unlink(p_spire)
        col_chapel.objects.link(p_spire)
        
    # Parapet Rail with Gothic Crenellations
    add_box("Chapel_Parapet_Cornice", (26.4, 0.8, 0.4), (0.0, 0.15, 16.6), col_chapel, mat_trim)
    for mx in [-11.8, -10.4, -9.0, -6.6, -5.2, -3.8, 3.8, 5.2, 6.6, 9.0, 10.4, 11.8]:
        add_box(f"Chapel_Merlon_{mx}", (1.0, 0.3, 0.6), (mx, 0.15, 17.1), col_chapel, mat_trim)
        
    # Central Bay Grouped Triple Lancets (Z = 5.8 to 15.5)
    add_box("Center_Lancet_Mid_Glass", (0.9, 0.15, 8.4), (0.0, 0.08, 10.4), col_chapel, mat_glass)
    add_box("Center_Lancet_Mid_Trim", (1.1, 0.22, 8.6), (0.0, 0.04, 10.4), col_chapel, mat_trim)
    add_box("Center_Lancet_L_Glass", (0.75, 0.15, 7.2), (-1.25, 0.08, 9.8), col_chapel, mat_glass)
    add_box("Center_Lancet_L_Trim", (0.95, 0.22, 7.4), (-1.25, 0.04, 9.8), col_chapel, mat_trim)
    add_box("Center_Lancet_R_Glass", (0.75, 0.15, 7.2), (1.25, 0.08, 9.8), col_chapel, mat_glass)
    add_box("Center_Lancet_R_Trim", (0.95, 0.22, 7.4), (1.25, 0.04, 9.8), col_chapel, mat_trim)
    add_box("Center_Colonnette_L", (0.18, 0.35, 8.6), (-0.62, 0.02, 10.3), col_chapel, mat_trim)
    add_box("Center_Colonnette_R", (0.18, 0.35, 8.6), (0.62, 0.02, 10.3), col_chapel, mat_trim)
    add_box("Center_Balustrade_Band", (4.8, 0.45, 0.6), (0.0, 0.12, 5.2), col_chapel, mat_trim)
    
    # Ground Floor Central Portal Arch (portal where hoop stands)
    add_box("Center_Portal_Arch", (3.6, 0.4, 4.4), (0.0, 0.08, 2.2), col_chapel, mat_trim)
    add_box("Center_Portal_Void", (2.8, 3.0, 4.0), (0.0, -1.2, 2.0), col_chapel, mat_stone)
    
    # 4 Flanking Bays: Gothic Traceried Windows & Portals
    for i, bx in enumerate([-10.4, -5.2, 5.2, 10.4]):
        add_box(f"GF_Portal_Arch_{i+1}", (3.6, 0.35, 4.2), (bx, 0.08, 2.1), col_chapel, mat_trim)
        add_box(f"GF_Timber_Door_{i+1}", (2.8, 0.2, 3.8), (bx, 0.02, 1.9), col_chapel, mat_timber)
        
        # Upper Gothic Traceried Window
        add_box(f"Upper_Win_Sill_{i+1}", (3.6, 0.5, 0.35), (bx, 0.15, 5.6), col_chapel, mat_trim)
        add_box(f"Upper_Win_Jamb_L_{i+1}", (0.32, 0.35, 6.2), (bx - 1.55, 0.08, 8.8), col_chapel, mat_trim)
        add_box(f"Upper_Win_Jamb_R_{i+1}", (0.32, 0.35, 6.2), (bx + 1.55, 0.08, 8.8), col_chapel, mat_trim)
        add_box(f"Upper_Win_Mullion_{i+1}", (0.24, 0.32, 6.0), (bx, 0.08, 8.7), col_chapel, mat_trim)
        add_box(f"Upper_Win_Arch_L_{i+1}", (2.4, 0.35, 0.32), (bx - 0.8, 0.08, 13.5), col_chapel, mat_trim, rot=(0, math.radians(45), 0))
        add_box(f"Upper_Win_Arch_R_{i+1}", (2.4, 0.35, 0.32), (bx + 0.8, 0.08, 13.5), col_chapel, mat_trim, rot=(0, math.radians(-45), 0))
        
        bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.08, location=(bx, 0.08, 13.2), rotation=(math.radians(90), 0, 0))
        win_ros = bpy.context.active_object
        win_ros.name = f"Upper_Win_Rosette_{i+1}"
        win_ros.data.materials.append(mat_trim)
        for cl in win_ros.users_collection:
            cl.objects.unlink(win_ros)
        col_chapel.objects.link(win_ros)
        
        add_box(f"Upper_Win_Glass_{i+1}", (3.1, 0.1, 8.8), (bx, 0.02, 10.2), col_chapel, mat_glass)

    # ========================================================
    # 02. LEFT WING (Colonnade / Arcade Wing)
    # ========================================================
    add_box("Left_Wing_Main_Mass", (10.0, 44.0, 16.5), (-18.0, 22.0, 8.25), col_left, mat_stone)
    add_box("Left_Cloister_Void", (3.0, 43.6, 4.3), (-14.5, 22.0, 2.15), col_left, mat_stone)
    
    # 10 Colonnade Bays
    for i in range(10):
        ay = 3.0 + i * 4.2
        add_box(f"Left_Col_Base_{i+1}", (0.6, 0.6, 0.4), (-13.0, ay - 2.1, 0.2), col_left, mat_trim)
        add_box(f"Left_Col_Pillar_{i+1}", (0.42, 0.42, 3.2), (-13.0, ay - 2.1, 2.0), col_left, mat_trim)
        add_box(f"Left_Col_Cap_{i+1}", (0.58, 0.58, 0.35), (-13.0, ay - 2.1, 3.75), col_left, mat_trim)
        add_box(f"Left_Arch_Spandrel_{i+1}", (0.5, 3.8, 0.7), (-13.0, ay, 4.2), col_left, mat_trim)
        
    # Horizontal Stringcourses & Cornice
    add_box("Left_Belt_1", (0.4, 44.2, 0.3), (-12.9, 22.0, 4.6), col_left, mat_trim)
    add_box("Left_Belt_2", (0.4, 44.2, 0.3), (-12.9, 22.0, 8.6), col_left, mat_trim)
    add_box("Left_Belt_3", (0.4, 44.2, 0.3), (-12.9, 22.0, 12.6), col_left, mat_trim)
    add_box("Left_Cornice", (0.6, 44.4, 0.4), (-12.85, 22.0, 16.6), col_left, mat_trim)
    
    # Timber Corbel Brackets along eaves
    for i in range(22):
        cy = 1.0 + i * 2.0
        add_box(f"Left_Bracket_{i+1}", (0.5, 0.2, 0.3), (-12.75, cy, 16.4), col_left, mat_trim)
        
    # Upper floor window rows
    for i in range(10):
        ay = 3.0 + i * 4.2
        # 1F double-lancet
        add_box(f"Left_1F_Win_L_{i+1}", (0.15, 0.75, 2.4), (-12.95, ay - 0.55, 6.6), col_left, mat_glass)
        add_box(f"Left_1F_Win_R_{i+1}", (0.15, 0.75, 2.4), (-12.95, ay + 0.55, 6.6), col_left, mat_glass)
        add_box(f"Left_1F_Trim_{i+1}", (0.2, 2.4, 2.8), (-12.92, ay, 6.6), col_left, mat_trim)
        
        # 2F arched pair with open shutters
        add_box(f"Left_2F_Win_L_{i+1}", (0.15, 0.75, 2.4), (-12.95, ay - 0.55, 10.6), col_left, mat_glass)
        add_box(f"Left_2F_Win_R_{i+1}", (0.15, 0.75, 2.4), (-12.95, ay + 0.55, 10.6), col_left, mat_glass)
        add_box(f"Left_2F_Trim_{i+1}", (0.2, 2.4, 2.8), (-12.92, ay, 10.6), col_left, mat_trim)
        add_box(f"Left_2F_Shutter_L_{i+1}", (0.4, 0.1, 2.2), (-12.7, ay - 1.25, 10.6), col_left, mat_timber, rot=(0, 0, math.radians(45)))
        add_box(f"Left_2F_Shutter_R_{i+1}", (0.4, 0.1, 2.2), (-12.7, ay + 1.25, 10.6), col_left, mat_timber, rot=(0, 0, math.radians(-45)))
        
        # 3F arched pair
        add_box(f"Left_3F_Win_{i+1}", (0.15, 1.8, 2.2), (-12.95, ay, 14.5), col_left, mat_glass)
        add_box(f"Left_3F_Trim_{i+1}", (0.2, 2.2, 2.5), (-12.92, ay, 14.5), col_left, mat_trim)
        
    # Corner Octagonal Gothic Turret at junction
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=2.4, depth=18.0, location=(-13.5, -0.5, 9.0))
    turret = bpy.context.active_object
    turret.name = "Left_Corner_Turret_Shaft"
    turret.data.materials.append(mat_stone)
    for cl in turret.users_collection:
        cl.objects.unlink(turret)
    col_left.objects.link(turret)
    
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=2.5, depth=3.5, location=(-13.5, -0.5, 19.75))
    turret_belfry = bpy.context.active_object
    turret_belfry.name = "Left_Turret_Belfry"
    turret_belfry.data.materials.append(mat_trim)
    for cl in turret_belfry.users_collection:
        cl.objects.unlink(turret_belfry)
    col_left.objects.link(turret_belfry)
    
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=2.55, radius2=0.08, depth=5.5, location=(-13.5, -0.5, 24.25))
    turret_spire = bpy.context.active_object
    turret_spire.name = "Left_Turret_Spire"
    turret_spire.data.materials.append(mat_trim)
    for cl in turret_spire.users_collection:
        cl.objects.unlink(turret_spire)
    col_left.objects.link(turret_spire)

    # ========================================================
    # 03. RIGHT WING (Classroom Wing with Dormers & Pavilion)
    # ========================================================
    add_box("Right_Wing_Main_Mass", (10.0, 44.0, 15.5), (18.0, 22.0, 7.75), col_right, mat_stone)
    add_box("Right_Wing_Pitched_Roof", (9.6, 44.2, 5.0), (18.0, 22.0, 18.0), col_right, mat_roof)
    add_box("Right_Roof_Ridge", (1.2, 44.4, 0.4), (18.0, 22.0, 20.6), col_right, mat_roof)
    
    add_box("Right_Belt_1", (0.4, 44.2, 0.3), (12.9, 22.0, 4.5), col_right, mat_trim)
    add_box("Right_Belt_2", (0.4, 44.2, 0.3), (12.9, 22.0, 8.5), col_right, mat_trim)
    add_box("Right_Belt_3", (0.4, 44.2, 0.3), (12.9, 22.0, 12.5), col_right, mat_trim)
    add_box("Right_Cornice", (0.6, 44.4, 0.4), (12.85, 22.0, 15.6), col_right, mat_trim)
    
    # Window bays along right wing (10 bays)
    for i in range(10):
        ay = 3.0 + i * 4.2
        add_box(f"Right_GF_Win_{i+1}", (0.15, 1.8, 3.2), (12.95, ay, 2.2), col_right, mat_trim)
        add_box(f"Right_GF_Door_{i+1}", (0.18, 1.5, 2.9), (12.94, ay, 2.1), col_right, mat_timber)
        
        add_box(f"Right_1F_Win_L_{i+1}", (0.15, 0.7, 2.4), (12.95, ay - 0.5, 6.5), col_right, mat_glass)
        add_box(f"Right_1F_Win_R_{i+1}", (0.15, 0.7, 2.4), (12.95, ay + 0.5, 6.5), col_right, mat_glass)
        add_box(f"Right_1F_Trim_{i+1}", (0.2, 2.2, 2.8), (12.92, ay, 6.5), col_right, mat_trim)
        
        add_box(f"Right_2F_Win_L_{i+1}", (0.15, 0.7, 2.4), (12.95, ay - 0.5, 10.5), col_right, mat_glass)
        add_box(f"Right_2F_Win_R_{i+1}", (0.15, 0.7, 2.4), (12.95, ay + 0.5, 10.5), col_right, mat_glass)
        add_box(f"Right_2F_Trim_{i+1}", (0.2, 2.2, 2.8), (12.92, ay, 10.5), col_right, mat_trim)
        
        add_box(f"Right_3F_Win_L_{i+1}", (0.15, 0.65, 2.2), (12.95, ay - 0.45, 14.1), col_right, mat_glass)
        add_box(f"Right_3F_Win_R_{i+1}", (0.15, 0.65, 2.2), (12.95, ay + 0.45, 14.1), col_right, mat_glass)
        add_box(f"Right_3F_Trim_{i+1}", (0.2, 2.0, 2.5), (12.92, ay, 14.1), col_right, mat_trim)
        
    # Central Cross-Gabled Pavilion
    add_box("Right_Pavilion_Wall", (2.8, 8.0, 6.5), (13.6, 22.0, 18.25), col_right, mat_stone)
    add_box("Right_Pavilion_Coping_L", (1.2, 5.2, 0.4), (13.6, 19.5, 20.8), col_right, mat_trim, rot=(math.radians(40), 0, 0))
    add_box("Right_Pavilion_Coping_R", (1.2, 5.2, 0.4), (13.6, 24.5, 20.8), col_right, mat_trim, rot=(math.radians(-40), 0, 0))
    add_box("Right_Pavilion_Cross_V", (0.35, 0.35, 1.8), (13.5, 22.0, 23.2), col_right, mat_trim)
    add_box("Right_Pavilion_Cross_H", (0.35, 1.2, 0.35), (13.5, 22.0, 23.4), col_right, mat_trim)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=1.3, minor_radius=0.15, location=(12.2, 22.0, 19.5), rotation=(0, math.radians(90), 0))
    right_rose = bpy.context.active_object
    right_rose.name = "Right_Pavilion_Rose_Rim"
    right_rose.data.materials.append(mat_trim)
    for cl in right_rose.users_collection:
        cl.objects.unlink(right_rose)
    col_right.objects.link(right_rose)
    
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        add_box(f"Right_Rose_Spoke_{ang}", (0.1, 0.12, 1.1), (12.2, 22.0 + 0.55 * math.cos(rad), 19.5 + 0.55 * math.sin(rad)), col_right, mat_trim, rot=(rad, 0, 0))
        
    bpy.ops.mesh.primitive_cylinder_add(radius=1.25, depth=0.1, location=(12.25, 22.0, 19.5), rotation=(0, math.radians(90), 0))
    r_rose_glass = bpy.context.active_object
    r_rose_glass.name = "Right_Pavilion_Rose_Glass"
    r_rose_glass.data.materials.append(mat_glass)
    for cl in r_rose_glass.users_collection:
        cl.objects.unlink(r_rose_glass)
    col_right.objects.link(r_rose_glass)
    
    for py_off, p_id in [(-1.2, "L"), (0.0, "C"), (1.2, "R")]:
        add_box(f"Right_Pavilion_Win_{p_id}", (0.15, 0.8, 2.2), (12.2, 22.0 + py_off, 16.5), col_right, mat_glass)
        add_box(f"Right_Pavilion_Win_Trim_{p_id}", (0.2, 1.1, 2.5), (12.18, 22.0 + py_off, 16.5), col_right, mat_trim)
        
    # 6 Roof Dormers (Facing Courtyard, NO fake spires!)
    dormer_y = [5.5, 11.0, 16.5, 27.5, 33.0, 38.5]
    for idx, dy in enumerate(dormer_y):
        add_box(f"Right_Dormer_Wall_{idx+1}", (2.2, 2.5, 2.6), (13.8, dy, 17.2), col_right, mat_stone)
        add_box(f"Right_Dormer_Barge_L_{idx+1}", (0.15, 1.6, 0.2), (12.65, dy - 0.6, 18.2), col_right, mat_trim, rot=(math.radians(40), 0, 0))
        add_box(f"Right_Dormer_Barge_R_{idx+1}", (0.15, 1.6, 0.2), (12.65, dy + 0.6, 18.2), col_right, mat_trim, rot=(math.radians(-40), 0, 0))
        add_box(f"Right_Dormer_Win_L_{idx+1}", (0.12, 0.55, 1.2), (12.68, dy - 0.45, 17.0), col_right, mat_glass)
        add_box(f"Right_Dormer_Win_R_{idx+1}", (0.12, 0.55, 1.2), (12.68, dy + 0.45, 17.0), col_right, mat_glass)
        add_box(f"Right_Dormer_Win_Trim_{idx+1}", (0.15, 1.8, 1.4), (12.66, dy, 17.0), col_right, mat_trim)
        add_box(f"Right_Dormer_Roof_{idx+1}", (2.4, 2.6, 1.4), (14.0, dy, 18.2), col_right, mat_roof)

    # ========================================================
    # 04. CAMERAS, SUNLIGHT & WORLD SKY
    # ========================================================
    def setup_cam(name, loc, target_pos, fov_deg=55):
        cam_data = bpy.data.cameras.new(name)
        cam_obj = bpy.data.objects.new(name, cam_data)
        col_cam.objects.link(cam_obj)
        cam_obj.location = loc
        cam_data.angle = math.radians(fov_deg)
        cam_data.clip_end = 1500
        direction = mathutils.Vector(target_pos) - mathutils.Vector(loc)
        rot_quat = direction.to_track_quat('-Z', 'Y')
        cam_obj.rotation_euler = rot_quat.to_euler()
        return cam_obj
        
    cam_ground = setup_cam("Cam_Courtyard_Vista", (0.0, 36.0, 3.2), (0.0, 0.0, 9.5), fov_deg=65)
    cam_aerial = setup_cam("Cam_Aerial_Overview", (0.0, 48.0, 25.0), (0.0, 14.0, 6.0), fov_deg=60)
    
    scene.camera = cam_ground
    
    # Warm Mumbai Sun
    sun_data = bpy.data.lights.new(name="Sun_Mumbai", type='SUN')
    sun_data.energy = 4.5
    sun_data.color = (1.0, 0.96, 0.90)
    sun_obj = bpy.data.objects.new("Sun_Mumbai", sun_data)
    col_cam.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(52), math.radians(18), math.radians(-35))
    
    # Sky Background
    if scene.world:
        scene.world.use_nodes = True
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs['Color'].default_value = (0.55, 0.72, 0.95, 1.0)
            bg.inputs['Strength'].default_value = 1.0
            
    # Save Blend file
    blend_path = r"c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend"
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved custom clean rebuild to {blend_path}")
    
    # Export GLB to quad.glb for localhost:8000
    glb_path = r"c:\Users\tanma\OneDrive\Documents\blender\quad.glb"
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB')
    print(f"Exported clean quad.glb to {glb_path}")
    
    # Render verification images
    scene.render.image_settings.file_format = 'PNG'
    
    # 1. Ground View
    scene.camera = cam_ground
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered st_xaviers_courtyard_vista.png")
    
    # 2. Aerial View
    scene.camera = cam_aerial
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered st_xaviers_aerial_overview.png")

if __name__ == "__main__":
    main()
