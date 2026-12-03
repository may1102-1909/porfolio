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
    
    # 2. Collections Setup (Clean Hierarchy for Blender Outliner)
    col_ground = bpy.data.collections.new("00_Courtyard_Ground")
    col_chapel = bpy.data.collections.new("01_Chapel_Facade")
    col_colonnade = bpy.data.collections.new("02_Colonnade_Wing_Left")
    col_classroom = bpy.data.collections.new("03_Classroom_Wing_Right")
    col_cam = bpy.data.collections.new("04_Cameras_and_Lights")
    
    for c in [col_ground, col_chapel, col_colonnade, col_classroom, col_cam]:
        scene.collection.children.link(c)
        
    # 3. Procedural Master Materials (Optimized for EEVEE Next & Cycles)
    def make_mat(name, base_color, roughness=0.7, metallic=0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        return mat
        
    # Kurla Basalt Stone (Procedural Kurla grey/charcoal masonry with bump)
    mat_stone = bpy.data.materials.new("Mat_BasaltStone")
    mat_stone.use_nodes = True
    tree = mat_stone.node_tree
    bsdf_stone = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    tex_coord = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs['Scale'].default_value = 14.0
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.65
    tree.links.new(tex_coord.outputs['Object'], noise.inputs['Vector'])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.17, 0.17, 0.18, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.33, 0.32, 0.31, 1.0)
    tree.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    tree.links.new(ramp.outputs['Color'], bsdf_stone.inputs['Base Color'])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs['Strength'].default_value = 0.35
    bump.inputs['Distance'].default_value = 0.025
    tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], bsdf_stone.inputs['Normal'])
    bsdf_stone.inputs['Roughness'].default_value = 0.86
    
    # Porbandar Limestone Trim (Warm cream/buff stone)
    mat_trim = make_mat("Mat_CreamTrim", (0.89, 0.85, 0.75, 1.0), roughness=0.6)
    
    # Mangalore Terracotta Roof Tiles
    mat_roof = make_mat("Mat_TerracottaRoof", (0.65, 0.23, 0.13, 1.0), roughness=0.72)
    
    # Leaded Tinted Gothic Glass (Reflective)
    mat_glass = make_mat("Mat_GothicGlass", (0.07, 0.12, 0.18, 1.0), roughness=0.08)
    bsdf_glass = next(n for n in mat_glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf_glass.inputs['Coat Weight'].default_value = 0.65
    bsdf_glass.inputs['Coat Roughness'].default_value = 0.02
    bsdf_glass.inputs['IOR'].default_value = 1.52
    
    # Courtyard Paving & Court Markings
    mat_paving = make_mat("Mat_CourtyardPaving", (0.42, 0.41, 0.40, 1.0), roughness=0.88)
    mat_line = make_mat("Mat_CourtWhiteLine", (0.96, 0.96, 0.96, 1.0), roughness=0.32)
    mat_timber = make_mat("Mat_DarkTimber", (0.24, 0.13, 0.08, 1.0), roughness=0.68)
    mat_shutters = make_mat("Mat_TimberShutters", (0.32, 0.19, 0.12, 1.0), roughness=0.64)
    mat_curb = make_mat("Mat_StoneCurb", (0.50, 0.49, 0.47, 1.0), roughness=0.75)
    mat_metal_hoop = make_mat("Mat_HoopOrange", (0.88, 0.28, 0.08, 1.0), roughness=0.45)
    mat_metal_post = make_mat("Mat_SteelPost", (0.28, 0.30, 0.32, 1.0), roughness=0.4, metallic=0.7)
    
    # Helper: Add Box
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

    # Helper: Add pointed Gothic arch frame between two jambs
    def add_gothic_arch(name_prefix, center_x, center_y, spring_z, apex_z, span, depth, col, mat, face_axis='Y'):
        half_span = span / 2.0
        h_rise = apex_z - spring_z
        rafter_len = math.sqrt(half_span**2 + h_rise**2)
        angle = math.atan2(half_span, h_rise)
        
        if face_axis == 'Y':
            add_box(f"{name_prefix}_Arch_L", (depth, depth, rafter_len),
                    (center_x - half_span/2.0, center_y, spring_z + h_rise/2.0),
                    col, mat, rot=(0, angle, 0))
            add_box(f"{name_prefix}_Arch_R", (depth, depth, rafter_len),
                    (center_x + half_span/2.0, center_y, spring_z + h_rise/2.0),
                    col, mat, rot=(0, -angle, 0))
        elif face_axis == 'X':
            add_box(f"{name_prefix}_Arch_L", (depth, depth, rafter_len),
                    (center_x, center_y - half_span/2.0, spring_z + h_rise/2.0),
                    col, mat, rot=(-angle, 0, 0))
            add_box(f"{name_prefix}_Arch_R", (depth, depth, rafter_len),
                    (center_x, center_y + half_span/2.0, spring_z + h_rise/2.0),
                    col, mat, rot=(angle, 0, 0))

    # ========================================================
    # 00. COURTYARD GROUND & BASKETBALL COURT
    # ========================================================
    add_box("Courtyard_Paving", (28.0, 46.0, 0.2), (0.0, 22.0, -0.1), col_ground, mat_paving)
    
    # Perimeter Stone Curbs
    add_box("Courtyard_Curb_L", (0.35, 45.8, 0.25), (13.65, 22.0, 0.12), col_ground, mat_curb)
    add_box("Courtyard_Curb_R", (0.35, 45.8, 0.25), (-13.65, 22.0, 0.12), col_ground, mat_curb)
    add_box("Courtyard_Curb_Front", (27.6, 0.35, 0.25), (0.0, 0.35, 0.12), col_ground, mat_curb)
    
    def add_line(name, dim, loc):
        return add_box(name, dim, loc, col_ground, mat_line)
        
    # Regulation Court Lines (28m x 15m)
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
    
    # Key & Free-Throw Circle & 3-Point Arc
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
    
    # Basketball Goal Post & Backboard (Chapel End, Y = 1.35m)
    add_box("Basketball_Post_L", (0.12, 0.12, 3.8), (-0.8, 1.35, 1.9), col_ground, mat_metal_post)
    add_box("Basketball_Post_R", (0.12, 0.12, 3.8), (0.8, 1.35, 1.9), col_ground, mat_metal_post)
    add_box("Basketball_Support_Arm_L", (0.08, 0.45, 0.08), (-0.8, 1.5, 3.0), col_ground, mat_metal_post, rot=(math.radians(25), 0, 0))
    add_box("Basketball_Support_Arm_R", (0.08, 0.45, 0.08), (0.8, 1.5, 3.0), col_ground, mat_metal_post, rot=(math.radians(25), 0, 0))
    add_box("Basketball_Backboard", (1.8, 0.08, 1.05), (0.0, 1.68, 3.05), col_ground, mat_trim)
    add_box("Basketball_Target_Box", (0.59, 0.09, 0.45), (0.0, 1.68, 2.95), col_ground, mat_metal_hoop)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.02, location=(0.0, 1.92, 2.75))
    b_ring = bpy.context.active_object
    b_ring.name = "Basketball_Hoop_Ring"
    b_ring.data.materials.append(mat_metal_hoop)
    for cl in b_ring.users_collection:
        cl.objects.unlink(b_ring)
    col_ground.objects.link(b_ring)

    # ========================================================
    # 01. CENTER CHAPEL FACADE (5 Bays, Gothic, Symmetrical)
    # Front at Y = 0, facing +Y into courtyard
    # ========================================================
    add_box("Chapel_Main_Mass", (26.0, 10.0, 16.5), (0.0, -5.0, 8.25), col_chapel, mat_stone)
    
    # Stepped Center Gable (4 steps rising to 21.6m)
    step_widths = [5.2, 4.4, 3.4, 2.2]
    step_heights = [17.5, 18.8, 20.0, 21.2]
    for i in range(4):
        add_box(f"Chapel_Gable_Step_{i+1}", (step_widths[i], 10.2, 1.4), (0.0, -5.0, step_heights[i]), col_chapel, mat_stone)
        add_box(f"Chapel_Gable_Trim_{i+1}", (step_widths[i] + 0.35, 0.45, 0.22), (0.0, 0.12, step_heights[i] + 0.65), col_chapel, mat_trim)
        
    # Crowning Celtic Cross on peak (Z = 22.8m)
    add_box("Chapel_Crowning_Cross_V", (0.35, 0.35, 1.6), (0.0, 0.15, 22.7), col_chapel, mat_trim)
    add_box("Chapel_Crowning_Cross_H", (1.1, 0.35, 0.35), (0.0, 0.15, 22.8), col_chapel, mat_trim)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.05, location=(0.0, 0.15, 22.8), rotation=(math.radians(90), 0, 0))
    cross_ring = bpy.context.active_object
    cross_ring.name = "Chapel_Cross_Ring"
    cross_ring.data.materials.append(mat_trim)
    for cl in cross_ring.users_collection:
        cl.objects.unlink(cross_ring)
    col_chapel.objects.link(cross_ring)
    
    # Working Clock Face & Carved Rosette Medallion
    add_box("Chapel_Clock_Frame", (1.2, 0.12, 1.2), (0.0, 0.18, 20.4), col_chapel, mat_trim)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=0.18, location=(0.0, 0.24, 20.4), rotation=(math.radians(90), 0, 0))
    clock_obj = bpy.context.active_object
    clock_obj.name = "Chapel_Clock_Face"
    clock_obj.data.materials.append(mat_trim)
    for cl in clock_obj.users_collection:
        cl.objects.unlink(clock_obj)
    col_chapel.objects.link(clock_obj)
    # Clock hands
    add_box("Chapel_Clock_Hand_H", (0.04, 0.04, 0.3), (0.0, 0.28, 20.52), col_chapel, mat_stone)
    add_box("Chapel_Clock_Hand_M", (0.38, 0.04, 0.04), (0.16, 0.28, 20.4), col_chapel, mat_stone)
    
    bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.12, location=(0.0, 0.22, 18.4), rotation=(math.radians(90), 0, 0))
    rosette_rim = bpy.context.active_object
    rosette_rim.name = "Chapel_Rosette_Rim"
    rosette_rim.data.materials.append(mat_trim)
    for cl in rosette_rim.users_collection:
        cl.objects.unlink(rosette_rim)
    col_chapel.objects.link(rosette_rim)
    
    # 6 Buttress Piers with Stepped Weatherings & Crocketed Pinnacles
    pier_x = [-13.0, -7.8, -2.6, 2.6, 7.8, 13.0]
    for i, px in enumerate(pier_x):
        # Shaft
        add_box(f"Buttress_Shaft_{i+1}", (0.85, 0.85, 16.5), (px, 0.35, 8.25), col_chapel, mat_trim)
        # 1st Stepped Weathering Dripstone at Z = 5.2m
        add_box(f"Buttress_Weath_1_{i+1}", (0.92, 0.45, 0.35), (px, 0.6, 5.2), col_chapel, mat_trim, rot=(math.radians(35), 0, 0))
        # 2nd Stepped Weathering Dripstone at Z = 11.0m
        add_box(f"Buttress_Weath_2_{i+1}", (0.92, 0.45, 0.35), (px, 0.6, 11.0), col_chapel, mat_trim, rot=(math.radians(35), 0, 0))
        # Top Plinth
        add_box(f"Pinnacle_Plinth_{i+1}", (0.95, 0.95, 0.5), (px, 0.35, 16.75), col_chapel, mat_trim)
        # Octagonal Pinnacle Shaft
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.42, depth=1.2, location=(px, 0.35, 17.6))
        p_shaft = bpy.context.active_object
        p_shaft.name = f"Pinnacle_Shaft_{i+1}"
        p_shaft.data.materials.append(mat_trim)
        for cl in p_shaft.users_collection:
            cl.objects.unlink(p_shaft)
        col_chapel.objects.link(p_shaft)
        # Pointed Spire
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.44, radius2=0.02, depth=2.2, location=(px, 0.35, 19.3))
        p_spire = bpy.context.active_object
        p_spire.name = f"Pinnacle_Spire_{i+1}"
        p_spire.data.materials.append(mat_trim)
        for cl in p_spire.users_collection:
            cl.objects.unlink(p_spire)
        col_chapel.objects.link(p_spire)
        
    # Parapet Rail with Gothic Crenellations
    add_box("Chapel_Parapet_Cornice", (26.4, 0.85, 0.45), (0.0, 0.15, 16.6), col_chapel, mat_trim)
    for mx in [-11.8, -10.4, -9.0, -6.6, -5.2, -3.8, 3.8, 5.2, 6.6, 9.0, 10.4, 11.8]:
        add_box(f"Chapel_Merlon_{mx}", (1.0, 0.35, 0.65), (mx, 0.15, 17.1), col_chapel, mat_trim)
        
    # Central Bay: Grouped Triple Lancets with Colonnettes & Balustrade
    add_box("Center_Lancet_Mid_Glass", (0.9, 0.15, 8.4), (0.0, 0.1, 10.4), col_chapel, mat_glass)
    add_box("Center_Lancet_Mid_Trim", (1.1, 0.22, 8.6), (0.0, 0.05, 10.4), col_chapel, mat_trim)
    add_box("Center_Lancet_L_Glass", (0.75, 0.15, 7.2), (-1.25, 0.1, 9.8), col_chapel, mat_glass)
    add_box("Center_Lancet_L_Trim", (0.95, 0.22, 7.4), (-1.25, 0.05, 9.8), col_chapel, mat_trim)
    add_box("Center_Lancet_R_Glass", (0.75, 0.15, 7.2), (1.25, 0.1, 9.8), col_chapel, mat_glass)
    add_box("Center_Lancet_R_Trim", (0.95, 0.22, 7.4), (1.25, 0.05, 9.8), col_chapel, mat_trim)
    # Slender Colonnettes with caps
    add_box("Center_Colonnette_L", (0.18, 0.35, 8.6), (-0.62, 0.05, 10.3), col_chapel, mat_trim)
    add_box("Center_Colonnette_R", (0.18, 0.35, 8.6), (0.62, 0.05, 10.3), col_chapel, mat_trim)
    add_box("Center_Colonnette_Cap_L", (0.28, 0.42, 0.3), (-0.62, 0.05, 14.2), col_chapel, mat_trim)
    add_box("Center_Colonnette_Cap_R", (0.28, 0.42, 0.3), (0.62, 0.05, 14.2), col_chapel, mat_trim)
    # Pierced Balustrade Band at Z = 5.2m
    add_box("Center_Balustrade_Band", (4.8, 0.5, 0.65), (0.0, 0.15, 5.2), col_chapel, mat_trim)
    for bx_i in range(8):
        add_box(f"Center_Balustrade_Slot_{bx_i+1}", (0.28, 0.55, 0.35), (-2.1 + bx_i * 0.6, 0.16, 5.2), col_chapel, mat_stone)
        
    # Ground Floor Central Entrance Portal (behind basketball hoop)
    add_box("Center_Portal_Arch", (3.6, 0.45, 4.4), (0.0, 0.1, 2.2), col_chapel, mat_trim)
    add_box("Center_Portal_Void", (2.8, 3.2, 4.0), (0.0, -1.2, 2.0), col_chapel, mat_stone)
    add_box("Center_Portal_Door", (2.7, 0.2, 3.8), (0.0, -2.6, 1.9), col_chapel, mat_timber)
    
    # 4 Flanking Bays: Pointed Gothic Lancets with Tracery & Timber Doors
    for i, bx in enumerate([-10.4, -5.2, 5.2, 10.4]):
        # Ground floor portal & timber door
        add_box(f"GF_Portal_Arch_{i+1}", (3.6, 0.4, 4.2), (bx, 0.1, 2.1), col_chapel, mat_trim)
        add_box(f"GF_Timber_Door_{i+1}", (2.8, 0.22, 3.8), (bx, 0.04, 1.9), col_chapel, mat_timber)
        
        # Upper Gothic Traceried Window
        add_box(f"Upper_Win_Sill_{i+1}", (3.6, 0.55, 0.4), (bx, 0.18, 5.6), col_chapel, mat_trim)
        add_box(f"Upper_Win_Jamb_L_{i+1}", (0.35, 0.38, 6.4), (bx - 1.55, 0.1, 8.8), col_chapel, mat_trim)
        add_box(f"Upper_Win_Jamb_R_{i+1}", (0.35, 0.38, 6.4), (bx + 1.55, 0.1, 8.8), col_chapel, mat_trim)
        add_box(f"Upper_Win_Mullion_{i+1}", (0.26, 0.35, 6.2), (bx, 0.1, 8.7), col_chapel, mat_trim)
        
        # Pointed Gothic Arch Frame (pointed apex at Z = 14.8m)
        add_gothic_arch(f"Upper_Win_Gothic_{i+1}", bx, 0.12, 12.0, 14.8, 3.1, 0.35, col_chapel, mat_trim, face_axis='Y')
        
        # Rosette Tracery Circle
        bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.08, location=(bx, 0.12, 13.4), rotation=(math.radians(90), 0, 0))
        win_ros = bpy.context.active_object
        win_ros.name = f"Upper_Win_Rosette_{i+1}"
        win_ros.data.materials.append(mat_trim)
        for cl in win_ros.users_collection:
            cl.objects.unlink(win_ros)
        col_chapel.objects.link(win_ros)
        
        # Glass Panes
        add_box(f"Upper_Win_Glass_{i+1}", (3.1, 0.12, 8.8), (bx, 0.04, 10.2), col_chapel, mat_glass)

    # ========================================================
    # 02. COLONNADE WING (SCREEN LEFT at +X, X = 13.0 to 23.0)
    # Open ground cloister arcade, arched windows, timber shutters,
    # overhanging eaves with bracket rafters, and corner turret!
    # ========================================================
    add_box("Colonnade_Wing_Main_Mass", (10.0, 44.0, 16.5), (18.0, 22.0, 8.25), col_colonnade, mat_stone)
    # Ground Floor Cloister Walkway Void
    add_box("Colonnade_Cloister_Void", (3.2, 43.6, 4.3), (14.6, 22.0, 2.15), col_colonnade, mat_stone)
    # Cloister Corridor Inner Wall with doors
    for di in range(8):
        add_box(f"Col_Inner_Door_{di+1}", (0.2, 1.8, 3.2), (16.2, 4.0 + di * 5.0, 1.6), col_colonnade, mat_timber)
    
    # 10 Cloister Bays with Columns and Gothic Pointed Arches
    for i in range(10):
        ay = 3.0 + i * 4.2
        # Ground Floor Paired Columns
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
        
        # Column Cap & Plinth
        add_box(f"Col_Cap_{i+1}", (0.55, 2.5, 0.35), (13.1, ay, 3.35), col_colonnade, mat_trim)
        add_box(f"Col_Base_{i+1}", (0.55, 2.5, 0.25), (13.1, ay, 0.12), col_colonnade, mat_trim)
        
        # Pointed Cloister Arch between piers
        add_gothic_arch(f"Cloister_Arch_{i+1}", 13.08, ay, 3.4, 4.4, 3.8, 0.32, col_colonnade, mat_trim, face_axis='X')
        
        # 1st Floor: Arched Window Pair
        add_box(f"Col_1F_Win_L_{i+1}", (0.12, 0.75, 2.3), (12.92, ay - 0.7, 6.8), col_colonnade, mat_glass)
        add_box(f"Col_1F_Win_R_{i+1}", (0.12, 0.75, 2.3), (12.92, ay + 0.7, 6.8), col_colonnade, mat_glass)
        add_box(f"Col_1F_Trim_{i+1}", (0.18, 2.4, 2.6), (12.9, ay, 6.8), col_colonnade, mat_trim)
        add_gothic_arch(f"Col_1F_Arch_{i+1}", 12.88, ay, 7.9, 8.8, 2.4, 0.22, col_colonnade, mat_trim, face_axis='X')
        
        # 2nd Floor: Arched Window with Open Louvered Timber Shutters
        add_box(f"Col_2F_Win_{i+1}", (0.12, 1.4, 2.5), (12.92, ay, 10.8), col_colonnade, mat_glass)
        add_box(f"Col_2F_Trim_{i+1}", (0.18, 2.2, 2.8), (12.9, ay, 10.8), col_colonnade, mat_trim)
        add_gothic_arch(f"Col_2F_Arch_{i+1}", 12.88, ay, 12.0, 12.9, 2.2, 0.22, col_colonnade, mat_trim, face_axis='X')
        # Open Timber Shutters with horizontal louvers
        add_box(f"Col_Shutter_L_{i+1}", (0.08, 0.65, 2.3), (12.82, ay - 1.25, 10.7), col_colonnade, mat_shutters, rot=(0, 0, math.radians(-35)))
        add_box(f"Col_Shutter_R_{i+1}", (0.08, 0.65, 2.3), (12.82, ay + 1.25, 10.7), col_colonnade, mat_shutters, rot=(0, 0, math.radians(35)))
        
        # 3rd Floor: Upper Casement Window Row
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
        add_box(f"Col_Eaves_Bracket_{b_idx+1}", (0.8, 0.18, 0.45), (12.6, by, 16.35), col_colonnade, mat_timber)
        
    # Octagonal Corner Turret Tower at junction with Chapel (X = 13.5, Y = 1.0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.65, depth=18.5, location=(13.5, 1.0, 9.25))
    turret_body = bpy.context.active_object
    turret_body.name = "Col_Turret_Body"
    turret_body.data.materials.append(mat_stone)
    for cl in turret_body.users_collection:
        cl.objects.unlink(turret_body)
    col_colonnade.objects.link(turret_body)
    
    # Turret Arrow Slit Windows
    for ti, tz in enumerate([6.5, 11.5, 15.5]):
        add_box(f"Turret_Slit_{ti+1}", (0.1, 0.25, 1.2), (12.0, 1.0, tz), col_colonnade, mat_glass)
    
    # Turret Cornice & Balustrade
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.9, depth=0.6, location=(13.5, 1.0, 18.8))
    turret_cornice = bpy.context.active_object
    turret_cornice.name = "Col_Turret_Cornice"
    turret_cornice.data.materials.append(mat_trim)
    for cl in turret_cornice.users_collection:
        cl.objects.unlink(turret_cornice)
    col_colonnade.objects.link(turret_cornice)
    
    # Turret Octagonal Spire (rises to Z = 24.5m)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.85, radius2=0.04, depth=5.4, location=(13.5, 1.0, 21.8))
    turret_spire = bpy.context.active_object
    turret_spire.name = "Col_Turret_Spire"
    turret_spire.data.materials.append(mat_trim)
    for cl in turret_spire.users_collection:
        cl.objects.unlink(turret_spire)
    col_colonnade.objects.link(turret_spire)
    # Turret Peak Finial Cross
    add_box("Turret_Finial_Cross", (0.15, 0.15, 0.8), (13.5, 1.0, 24.8), col_colonnade, mat_trim)

    # ========================================================
    # 03. CLASSROOM WING (SCREEN RIGHT at -X, X = -23.0 to -13.0)
    # Basalt masonry, cream trims, steep terracotta hip roof,
    # 6 triangular dormers, and central rose window pavilion!
    # ========================================================
    add_box("Classroom_Wing_Main_Mass", (10.0, 44.0, 15.5), (-18.0, 22.0, 7.75), col_classroom, mat_stone)
    
    # Steep Pitched Terracotta Hip Roof (Z = 15.5 to 20.5m)
    add_box("Classroom_Roof_Base", (10.2, 44.4, 4.8), (-18.0, 22.0, 17.9), col_classroom, mat_roof)
    add_box("Classroom_Roof_Ridge", (1.2, 42.0, 0.45), (-18.0, 22.0, 20.4), col_classroom, mat_roof)
    
    # Horizontal Cream Stone String Courses
    add_box("Classroom_String_GF", (0.35, 44.2, 0.28), (-12.85, 22.0, 4.2), col_classroom, mat_trim)
    add_box("Classroom_String_1F", (0.35, 44.2, 0.28), (-12.85, 22.0, 8.4), col_classroom, mat_trim)
    add_box("Classroom_String_2F", (0.35, 44.2, 0.28), (-12.85, 22.0, 12.4), col_classroom, mat_trim)
    add_box("Classroom_String_Cornice", (0.55, 44.4, 0.45), (-12.8, 22.0, 15.5), col_classroom, mat_trim)
    
    # 10 Bays along Classroom Facade
    for i in range(10):
        wy = 3.0 + i * 4.2
        # Ground Floor Arched Portal / Window
        add_box(f"Class_GF_Win_{i+1}", (0.12, 1.8, 2.6), (-12.92, wy, 2.2), col_classroom, mat_glass)
        add_box(f"Class_GF_Trim_{i+1}", (0.2, 2.2, 2.9), (-12.88, wy, 2.2), col_classroom, mat_trim)
        add_gothic_arch(f"Class_GF_Arch_{i+1}", -12.85, wy, 3.4, 4.1, 2.2, 0.22, col_classroom, mat_trim, face_axis='X')
        
        # 1st Floor Double Arched Windows with Cream Stone Hood
        add_box(f"Class_1F_Win_L_{i+1}", (0.12, 0.75, 2.3), (-12.92, wy - 0.65, 6.4), col_classroom, mat_glass)
        add_box(f"Class_1F_Win_R_{i+1}", (0.12, 0.75, 2.3), (-12.92, wy + 0.65, 6.4), col_classroom, mat_glass)
        add_box(f"Class_1F_Trim_{i+1}", (0.2, 2.3, 2.6), (-12.88, wy, 6.4), col_classroom, mat_trim)
        add_gothic_arch(f"Class_1F_Arch_{i+1}", -12.85, wy, 7.5, 8.3, 2.3, 0.22, col_classroom, mat_trim, face_axis='X')
        
        # 2nd Floor Double Arched Windows with Dripstone Moulding
        add_box(f"Class_2F_Win_L_{i+1}", (0.12, 0.75, 2.2), (-12.92, wy - 0.65, 10.4), col_classroom, mat_glass)
        add_box(f"Class_2F_Win_R_{i+1}", (0.12, 0.75, 2.2), (-12.92, wy + 0.65, 10.4), col_classroom, mat_glass)
        add_box(f"Class_2F_Trim_{i+1}", (0.2, 2.3, 2.5), (-12.88, wy, 10.4), col_classroom, mat_trim)
        add_gothic_arch(f"Class_2F_Arch_{i+1}", -12.85, wy, 11.4, 12.2, 2.3, 0.22, col_classroom, mat_trim, face_axis='X')
        
        # 3rd Floor Window Row
        add_box(f"Class_3F_Win_{i+1}", (0.12, 1.6, 1.5), (-12.92, wy, 14.1), col_classroom, mat_glass)
        add_box(f"Class_3F_Trim_{i+1}", (0.2, 2.2, 1.7), (-12.88, wy, 14.1), col_classroom, mat_trim)
        
    # Central Cross-Gable Pavilion (centered at Y = 22.0m, width 6.8m)
    add_box("Class_Pavilion_Mass", (1.4, 6.8, 6.0), (-12.4, 22.0, 16.5), col_classroom, mat_stone)
    # Triangular Pediment Bargeboards
    add_box("Class_Pavilion_Barge_L", (0.35, 4.4, 0.3), (-12.2, 20.4, 19.4), col_classroom, mat_trim, rot=(math.radians(38), 0, 0))
    add_box("Class_Pavilion_Barge_R", (0.35, 4.4, 0.3), (-12.2, 23.6, 19.4), col_classroom, mat_trim, rot=(math.radians(-38), 0, 0))
    
    # 8-Spoke Rose / Wheel Window in Pediment (radius 1.0m, Z = 18.8m)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.95, minor_radius=0.12, location=(-12.2, 22.0, 18.8), rotation=(0, math.radians(90), 0))
    pav_rose = bpy.context.active_object
    pav_rose.name = "Class_Pavilion_Rose_Rim"
    pav_rose.data.materials.append(mat_trim)
    for cl in pav_rose.users_collection:
        cl.objects.unlink(pav_rose)
    col_classroom.objects.link(pav_rose)
    
    add_box("Class_Pavilion_Rose_Glass", (0.1, 1.7, 1.7), (-12.25, 22.0, 18.8), col_classroom, mat_glass)
    
    # Rose Spokes
    for sp_i in range(4):
        ang = sp_i * 45
        add_box(f"Class_Rose_Spoke_{sp_i+1}", (0.14, 1.8, 0.08), (-12.18, 22.0, 18.8), col_classroom, mat_trim, rot=(math.radians(ang), 0, 0))
        
    # Crowning Cross on Pavilion Peak (Z = 21.5m)
    add_box("Class_Pavilion_Cross_V", (0.28, 0.28, 1.2), (-12.2, 22.0, 21.2), col_classroom, mat_trim)
    add_box("Class_Pavilion_Cross_H", (0.28, 0.8, 0.28), (-12.2, 22.0, 21.3), col_classroom, mat_trim)
    
    # Triple Pavilion Windows below Rose
    for p_id, py_off in enumerate([-1.6, 0.0, 1.6]):
        add_box(f"Class_Pavilion_Win_{p_id}", (0.12, 0.85, 2.4), (-12.22, 22.0 + py_off, 16.5), col_classroom, mat_glass)
        add_box(f"Class_Pavilion_Win_Trim_{p_id}", (0.2, 1.1, 2.5), (-12.18, 22.0 + py_off, 16.5), col_classroom, mat_trim)
        
    # 6 Steep Triangular Roof Dormers (Facing Courtyard, NO fake spires!)
    dormer_y = [5.5, 11.0, 16.5, 27.5, 33.0, 38.5]
    for idx, dy in enumerate(dormer_y):
        add_box(f"Class_Dormer_Wall_{idx+1}", (2.2, 2.5, 2.6), (-13.8, dy, 17.2), col_classroom, mat_stone)
        add_box(f"Class_Dormer_Barge_L_{idx+1}", (0.15, 1.6, 0.2), (-12.65, dy - 0.6, 18.2), col_classroom, mat_trim, rot=(math.radians(40), 0, 0))
        add_box(f"Class_Dormer_Barge_R_{idx+1}", (0.15, 1.6, 0.2), (-12.65, dy + 0.6, 18.2), col_classroom, mat_trim, rot=(math.radians(-40), 0, 0))
        add_box(f"Class_Dormer_Win_L_{idx+1}", (0.12, 0.55, 1.2), (-12.68, dy - 0.45, 17.0), col_classroom, mat_glass)
        add_box(f"Class_Dormer_Win_R_{idx+1}", (0.12, 0.55, 1.2), (-12.68, dy + 0.45, 17.0), col_classroom, mat_glass)
        add_box(f"Class_Dormer_Win_Trim_{idx+1}", (0.15, 1.8, 1.4), (-12.66, dy, 17.0), col_classroom, mat_trim)
        add_box(f"Class_Dormer_Roof_{idx+1}", (2.4, 2.6, 1.4), (-14.0, dy, 18.2), col_classroom, mat_roof)

    # ========================================================
    # 04. WORLD SKY, WARM SUNLIGHT & CAMERAS
    # ========================================================
    world = bpy.data.worlds.new("Mumbai_Sky")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs['Color'].default_value = (0.62, 0.77, 0.94, 1.0)
        bg.inputs['Strength'].default_value = 0.85
        
    # Warm Mumbai Sunlight
    sun_data = bpy.data.lights.new(name="Sun_Mumbai", type='SUN')
    sun_data.energy = 4.8
    sun_data.color = (1.0, 0.97, 0.91)
    sun_obj = bpy.data.objects.new("Sun_Mumbai", sun_data)
    col_cam.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(-54), math.radians(18), math.radians(-32))
    
    # Secondary Soft Sky Fill Light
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
    
    # ========================================================
    # 05. SAVE TO BOTH BLENDER FILES
    # ========================================================
    # 1. St_Xaviers_College_Rebuild.blend
    rebuild_path = r"c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend"
    bpy.ops.wm.save_as_mainfile(filepath=rebuild_path)
    print(f"Successfully saved to {rebuild_path}")
    
    # 2. Quad.blend (The active project blend file)
    quad_path = r"c:\Users\tanma\OneDrive\Documents\blender\Quad.blend"
    bpy.ops.wm.save_as_mainfile(filepath=quad_path)
    print(f"Successfully saved to {quad_path}")
    
    # 3. Render high-res stills for direct verification
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    
    scene.camera = cam_ground
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered courtyard vista")
    
    scene.camera = cam_aerial
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered aerial overview")

if __name__ == "__main__":
    main()
