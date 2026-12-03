import bpy, bmesh, mathutils, math, os

print("=== Creating Master Colonnade Pillar & Arcade Module ===")

# Reset to empty scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Append materials from Quad.blend
quad_blend_path = os.path.abspath("Quad.blend")
mat_names = ["Stylised Rock wall.013", "Pillars.020", "Black.010"]

with bpy.data.libraries.load(quad_blend_path, link=False) as (data_from, data_to):
    data_to.materials = [m for m in mat_names if m in data_from.materials]

mat_stone = bpy.data.materials.get("Stylised Rock wall.013")
mat_trim = bpy.data.materials.get("Pillars.020")

if not mat_stone:
    mat_stone = bpy.data.materials.new("Stylised Rock wall.013")
    mat_stone.diffuse_color = (0.2, 0.2, 0.22, 1.0)
if not mat_trim:
    mat_trim = bpy.data.materials.new("Pillars.020")
    mat_trim.diffuse_color = (0.76, 0.64, 0.48, 1.0)

# Master Collection
col = bpy.data.collections.new("Modular_Colonnade_Pillar")
bpy.context.scene.collection.children.link(col)

# Bay Dimensions (Matches the 5.0m width of the window module!)
Bay_W = 5.0
Bay_D = 0.8
Bay_H = 5.0

pillar_w = 0.85
capital_h = 3.4   # Height where arch springs from capital
arch_span = Bay_W - pillar_w
arch_r = arch_span / 2.0
arch_peak = capital_h + arch_r  # Semicircular / rounded gothic arch

# -------------------------------------------------------------------------
# Part A: The Classical / Gothic Pillar
# -------------------------------------------------------------------------
pillar_mesh = bpy.data.meshes.new("Pillar_Mesh")
pillar_obj = bpy.data.objects.new("Arcade_Pillar", pillar_mesh)
col.objects.link(pillar_obj)
pillar_obj.data.materials.append(mat_trim)

bm = bmesh.new()

# Pillar is positioned at the left side of the bay: x = -Bay_W/2 + pillar_w/2
px = -Bay_W / 2.0 + pillar_w / 2.0

# 1. Lower Plinth (Base Block)
# Stepped base: 1.0m x 1.0m x 0.25m
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(pillar_w * 1.15, Bay_D * 1.15, 0.25), verts=bm.verts)
bmesh.ops.translate(bm, vec=(px, 0, 0.125), verts=bm.verts)

# 2. Torus / Molding Step
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(pillar_w * 1.05, Bay_D * 1.05, 0.15), verts=bm.verts)
bmesh.ops.translate(bm, vec=(px, 0, 0.25 + 0.075), verts=bm.verts)

# 3. Column Shaft (Octagonal / Chamfered)
# From z = 0.4 to z = 3.0
shaft_h = 2.6
shaft_r = pillar_w * 0.45
cyl = bmesh.ops.create_cone(
    bm,
    cap_ends=True,
    cap_tris=False,
    segments=8, # Octagonal gothic pillar
    radius1=shaft_r,
    radius2=shaft_r * 0.95, # Slight classical entasis taper
    depth=shaft_h
)
bmesh.ops.translate(bm, vec=(px, 0, 0.4 + shaft_h/2.0), verts=cyl['verts'])

# 4. Flared Capital (The Top of the Column)
# Necking ring
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(pillar_w * 0.95, Bay_D * 0.95, 0.12), verts=bm.verts)
bmesh.ops.translate(bm, vec=(px, 0, 3.0 + 0.06), verts=bm.verts)

# Flared echinus block
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(pillar_w * 1.15, Bay_D * 1.15, 0.22), verts=bm.verts)
bmesh.ops.translate(bm, vec=(px, 0, 3.12 + 0.11), verts=bm.verts)

# Abacus (Top slab of capital supporting the arch)
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(pillar_w * 1.25, Bay_D * 1.25, 0.15), verts=bm.verts)
bmesh.ops.translate(bm, vec=(px, 0, 3.34 + 0.075), verts=bm.verts)

bm.to_mesh(pillar_mesh)
bm.free()

# Add Bevel Modifier to pillar for smooth stone edges
bev_p = pillar_obj.modifiers.new("Bevel", type='BEVEL')
bev_p.width = 0.02
bev_p.segments = 2

# -------------------------------------------------------------------------
# Part B: The Spandrel Wall & Walkway Arch
# -------------------------------------------------------------------------
wall_mesh = bpy.data.meshes.new("Arcade_Wall_Mesh")
wall_obj = bpy.data.objects.new("Arcade_Wall_Segment", wall_mesh)
col.objects.link(wall_obj)
wall_obj.data.materials.append(mat_stone)

bm = bmesh.new()
# Base wall block covering the 5m x 5m bay
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(Bay_W, Bay_D, Bay_H), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, Bay_H / 2.0), verts=bm.verts)
bm.to_mesh(wall_mesh)
bm.free()

# Cutter for the open walk-through archway
cutter_mesh = bpy.data.meshes.new("Arch_Cutter_Mesh")
cutter_obj = bpy.data.objects.new("Arch_Cutter", cutter_mesh)
col.objects.link(cutter_obj)

bm = bmesh.new()
# Arch center is between the two pillars:
# Left pillar edge is at x = -Bay_W/2 + pillar_w = -2.5 + 0.85 = -1.65
# Right pillar edge is at x = +Bay_W/2 = 2.5
# arch width = 4.15m, center = (-1.65 + 2.5)/2 = 0.425
arc_x_start = -Bay_W/2.0 + pillar_w
arc_x_end = Bay_W/2.0
arc_center_x = (arc_x_start + arc_x_end) / 2.0
arc_r = (arc_x_end - arc_x_start) / 2.0

arc_steps = 16
arc_pts = [(arc_x_start, 0.0), (arc_x_start, capital_h)]
for i in range(arc_steps + 1):
    a = math.pi - (i / arc_steps) * math.pi
    x = arc_center_x + arc_r * math.cos(a)
    z = capital_h + arc_r * math.sin(a)
    arc_pts.append((x, z))
arc_pts.append((arc_x_end, capital_h))
arc_pts.append((arc_x_end, 0.0))

# 3D extrusion of arch cutter
vf = [bm.verts.new((x, -Bay_D * 1.5, z)) for x, z in arc_pts]
vb = [bm.verts.new((x, Bay_D * 1.5, z)) for x, z in arc_pts]
bm.faces.new(vf)
bm.faces.new(list(reversed(vb)))
for i in range(len(vf)):
    i_next = (i + 1) % len(vf)
    bm.faces.new([vf[i], vf[i_next], vb[i_next], vb[i]])

bm.to_mesh(cutter_mesh)
bm.free()

cutter_obj.hide_viewport = True
cutter_obj.hide_render = True

# Boolean cut out the arch
bool_mod = wall_obj.modifiers.new("ArchCut", type='BOOLEAN')
bool_mod.object = cutter_obj
bool_mod.operation = 'DIFFERENCE'
bpy.context.view_layer.objects.active = wall_obj
bpy.ops.object.modifier_apply(modifier="ArchCut")
bpy.data.objects.remove(cutter_obj, do_unlink=True)

# -------------------------------------------------------------------------
# Part C: Sandstone Arch Trim (Voussoirs / Archivolt)
# -------------------------------------------------------------------------
trim_mesh = bpy.data.meshes.new("Archivolt_Trim_Mesh")
trim_obj = bpy.data.objects.new("Archivolt_Trim", trim_mesh)
col.objects.link(trim_obj)
trim_obj.data.materials.append(mat_trim)

bm = bmesh.new()
trim_thick = 0.25
proj = 0.06

for sign_y in [-1, 1]:
    yf = sign_y * (Bay_D / 2.0 + proj)
    yw = sign_y * (Bay_D / 2.0)
    
    # Inner curved arc
    in_pts = []
    out_pts = []
    for i in range(arc_steps + 1):
        a = math.pi - (i / arc_steps) * math.pi
        ix = arc_center_x + arc_r * math.cos(a)
        iz = capital_h + arc_r * math.sin(a)
        ox = arc_center_x + (arc_r + trim_thick) * math.cos(a)
        oz = capital_h + (arc_r + trim_thick) * math.sin(a)
        in_pts.append((ix, iz))
        out_pts.append((ox, oz))
    
    for i in range(len(in_pts) - 1):
        v1 = bm.verts.new((in_pts[i][0], yf, in_pts[i][1]))
        v2 = bm.verts.new((in_pts[i+1][0], yf, in_pts[i+1][1]))
        v3 = bm.verts.new((out_pts[i+1][0], yf, out_pts[i+1][1]))
        v4 = bm.verts.new((out_pts[i][0], yf, out_pts[i][1]))
        
        w1 = bm.verts.new((in_pts[i][0], yw, in_pts[i][1]))
        w2 = bm.verts.new((in_pts[i+1][0], yw, in_pts[i+1][1]))
        w3 = bm.verts.new((out_pts[i+1][0], yw, out_pts[i+1][1]))
        w4 = bm.verts.new((out_pts[i][0], yw, out_pts[i][1]))
        
        if sign_y < 0:
            bm.faces.new([v1, v2, v3, v4])
            bm.faces.new([v4, v3, w3, w4])
            bm.faces.new([w1, w2, v2, v1])
        else:
            bm.faces.new([v4, v3, v2, v1])
            bm.faces.new([w4, w3, v3, v4])
            bm.faces.new([v1, v2, w2, w1])

bm.to_mesh(trim_mesh)
bm.free()

# -------------------------------------------------------------------------
# Part D: Upper Sandstone Cornice / Belt Course (Where Floor 2 Sits!)
# -------------------------------------------------------------------------
cornice_mesh = bpy.data.meshes.new("Cornice_Mesh")
cornice_obj = bpy.data.objects.new("Belt_Course_Cornice", cornice_mesh)
col.objects.link(cornice_obj)
cornice_obj.data.materials.append(mat_trim)

bm = bmesh.new()
# Projects out +0.12m on front and back at the very top (z = 4.85 to 5.0m)
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(Bay_W, Bay_D + 0.24, 0.18), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, Bay_H - 0.09), verts=bm.verts)
bm.to_mesh(cornice_mesh)
bm.free()

bev_c = cornice_obj.modifiers.new("Bevel", type='BEVEL')
bev_c.width = 0.03
bev_c.segments = 2

# -------------------------------------------------------------------------
# UV Unwrap All
# -------------------------------------------------------------------------
bpy.ops.object.select_all(action='DESELECT')
for obj in [pillar_obj, wall_obj, trim_obj, cornice_obj]:
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(island_margin=0.01)
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.select_set(False)

# -------------------------------------------------------------------------
# Studio Lighting & Camera Framing
# -------------------------------------------------------------------------
cam_data = bpy.data.cameras.new("PillarCam")
cam = bpy.data.objects.new("PillarCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
cam.location = (-4.8, -9.0, 3.2)
direction = mathutils.Vector((0, 0, 2.5)) - cam.location
cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()

# Lights
sun_data = bpy.data.lights.new("Sun", 'SUN')
sun_data.energy = 4.5
sun = bpy.data.objects.new("Sun", sun_data)
bpy.context.scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(52), math.radians(22), math.radians(45))

fill_data = bpy.data.lights.new("Fill", 'AREA')
fill_data.energy = 180
fill_data.size = 5.0
fill = bpy.data.objects.new("Fill", fill_data)
bpy.context.scene.collection.objects.link(fill)
fill.location = (4, -5, 3)

bpy.context.scene.render.resolution_x = 960
bpy.context.scene.render.resolution_y = 720
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.context.scene.render.filepath = os.path.abspath("modular_pillar_preview.png")
bpy.ops.render.render(write_still=True)

output_blend = os.path.abspath("Modular_Colonnade_Pillar.blend")
bpy.ops.wm.save_as_mainfile(filepath=output_blend)
print("Saved Modular_Colonnade_Pillar.blend successfully!")
