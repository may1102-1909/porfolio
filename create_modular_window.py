import bpy, bmesh, mathutils, math, os

print("=== Creating Master Gothic Window Module ===")

# Reset to empty scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# 1. Append materials from Quad.blend
quad_blend_path = os.path.abspath("Quad.blend")
mat_names = ["Stylised Rock wall.013", "Pillars.020", "New Glass.002", "Black.010"]

with bpy.data.libraries.load(quad_blend_path, link=False) as (data_from, data_to):
    data_to.materials = [m for m in mat_names if m in data_from.materials]

mat_stone = bpy.data.materials.get("Stylised Rock wall.013")
mat_trim = bpy.data.materials.get("Pillars.020")
mat_glass = bpy.data.materials.get("New Glass.002")
mat_metal = bpy.data.materials.get("Black.010")

# If any material missing, create fallback PBR
if not mat_stone:
    mat_stone = bpy.data.materials.new("Stylised Rock wall.013")
    mat_stone.diffuse_color = (0.2, 0.2, 0.22, 1.0)
if not mat_trim:
    mat_trim = bpy.data.materials.new("Pillars.020")
    mat_trim.diffuse_color = (0.76, 0.64, 0.48, 1.0)
if not mat_glass:
    mat_glass = bpy.data.materials.new("New Glass.002")
    mat_glass.diffuse_color = (0.2, 0.3, 0.4, 0.5)
if not mat_metal:
    mat_metal = bpy.data.materials.new("Black.010")
    mat_metal.diffuse_color = (0.05, 0.05, 0.05, 1.0)

# Create a master collection
col = bpy.data.collections.new("Modular_Gothic_Window")
bpy.context.scene.collection.children.link(col)

# -------------------------------------------------------------------------
# Part A: The Stone Wall with Gothic Opening
# -------------------------------------------------------------------------
wall_mesh = bpy.data.meshes.new("Wall_Segment_Mesh")
wall_obj = bpy.data.objects.new("Wall_Segment", wall_mesh)
col.objects.link(wall_obj)
wall_obj.data.materials.append(mat_stone)

bm = bmesh.new()
# Wall dimensions: 5.0m wide, 0.6m thick, 4.5m high
W, D, H = 5.0, 0.6, 4.5
win_w = 2.0     # Window width
sill_h = 1.0    # Sill height from bottom
spring_h = 2.8  # Height where the arch curves start
peak_h = 3.8    # Arch tip height

# Generate profile vertices for front and back
# We build an arched cut inside a rectangle
num_arch_segments = 6 # On each side of arch
arch_pts = []
for i in range(num_arch_segments + 1):
    t = i / num_arch_segments
    # Left curve of pointed arch: center at +win_w/2, radius R
    # In Gothic lancet arch: center is at (+win_w/2, spring_h), radius = win_w
    # angle goes from pi to acos(0.5) = pi - pi/3 = 2pi/3
    # Left side: x from -win_w/2 to 0, z from spring_h to peak_h
    # Simple smooth bezier/ellipse interpolation:
    x = -win_w/2 * (1.0 - math.sin(t * math.pi / 2))
    z = spring_h + (peak_h - spring_h) * math.sin(t * math.pi / 2)
    arch_pts.append((x, z))

# Right side: mirror left
for i in range(1, num_arch_segments + 1):
    t = 1.0 - (i / num_arch_segments)
    x = win_w/2 * (1.0 - math.sin(t * math.pi / 2))
    z = spring_h + (peak_h - spring_h) * math.sin(t * math.pi / 2)
    arch_pts.append((x, z))

# Outer wall boundary: (-W/2, 0), (W/2, 0), (W/2, H), (-W/2, H)
# Inner opening bottom: (-win_w/2, sill_h), (win_w/2, sill_h)
# Create 3D mesh via extrusion
for y_pos in [-D/2, D/2]:
    # We will build front face then back face then bridge
    pass

# Easiest clean way: Box with Boolean or BMesh direct construction
# Let's make the Wall box, and carve the exact Gothic arch cutter!
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(W, D, H), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, H/2), verts=bm.verts)
bm.to_mesh(wall_mesh)
bm.free()

# Cutter object
cutter_mesh = bpy.data.meshes.new("Cutter_Mesh")
cutter_obj = bpy.data.objects.new("Cutter", cutter_mesh)
bm = bmesh.new()

# Create 2D arch polygon
arch_poly_2d = [(-win_w/2, sill_h)]
arch_poly_2d.extend(arch_pts)
arch_poly_2d.append((win_w/2, sill_h))

# Extrude in Y
front_verts = [bm.verts.new((x, -D*1.5, z)) for x, z in arch_poly_2d]
back_verts = [bm.verts.new((x, D*1.5, z)) for x, z in arch_poly_2d]

# Faces
bm.faces.new(front_verts)
bm.faces.new(list(reversed(back_verts)))
N = len(front_verts)
for i in range(N):
    i_next = (i + 1) % N
    bm.faces.new([front_verts[i], front_verts[i_next], back_verts[i_next], back_verts[i]])

bm.to_mesh(cutter_mesh)
bm.free()

col.objects.link(cutter_obj)
cutter_obj.hide_viewport = True
cutter_obj.hide_render = True

# Apply Boolean difference to wall
bool_mod = wall_obj.modifiers.new("WindowHole", type='BOOLEAN')
bool_mod.object = cutter_obj
bool_mod.operation = 'DIFFERENCE'
bpy.context.view_layer.objects.active = wall_obj
bpy.ops.object.modifier_apply(modifier="WindowHole")
bpy.data.objects.remove(cutter_obj, do_unlink=True)

# -------------------------------------------------------------------------
# Part B: Sandstone Ornamental Arch Trim (Casing)
# -------------------------------------------------------------------------
trim_mesh = bpy.data.meshes.new("Sandstone_Trim_Mesh")
trim_obj = bpy.data.objects.new("Sandstone_Trim", trim_mesh)
col.objects.link(trim_obj)
trim_obj.data.materials.append(mat_trim)

bm = bmesh.new()
# Arch trim profile: inner radius follows opening, outer radius is +0.25m wider, projects +0.08m out
trim_w = 0.22
proj = 0.08

for sign_y in [-1, 1]:
    y_front = sign_y * (D/2 + proj)
    y_wall = sign_y * (D/2)
    
    # Bottom straight trim
    # Outer arch points:
    outer_arch = []
    for x, z in arch_pts:
        dx = x
        dz = z - spring_h
        norm = math.hypot(dx, dz)
        if norm > 0.01:
            ox = x + (dx / norm) * trim_w
            oz = z + (dz / norm) * trim_w
        else:
            ox = x
            oz = z + trim_w
        outer_arch.append((ox, oz))
    
    # Outer full path including straight bottom sides
    inner_full = [(-win_w/2, sill_h)] + arch_pts + [(win_w/2, sill_h)]
    outer_full = [(-win_w/2 - trim_w, sill_h)] + outer_arch + [(win_w/2 + trim_w, sill_h)]
    
    # Build quad strips
    for i in range(len(inner_full) - 1):
        p1_in = inner_full[i]
        p2_in = inner_full[i+1]
        p1_out = outer_full[i]
        p2_out = outer_full[i+1]
        
        # Front face
        v1 = bm.verts.new((p1_in[0], y_front, p1_in[1]))
        v2 = bm.verts.new((p2_in[0], y_front, p2_in[1]))
        v3 = bm.verts.new((p2_out[0], y_front, p2_out[1]))
        v4 = bm.verts.new((p1_out[0], y_front, p1_out[1]))
        
        # Wall anchor face
        w1 = bm.verts.new((p1_in[0], y_wall, p1_in[1]))
        w2 = bm.verts.new((p2_in[0], y_wall, p2_in[1]))
        w3 = bm.verts.new((p2_out[0], y_wall, p2_out[1]))
        w4 = bm.verts.new((p1_out[0], y_wall, p1_out[1]))
        
        if sign_y < 0:
            bm.faces.new([v1, v2, v3, v4])
            # Outer bevel rim
            bm.faces.new([v4, v3, w3, w4])
            # Inner reveal rim
            bm.faces.new([w1, w2, v2, v1])
        else:
            bm.faces.new([v4, v3, v2, v1])
            bm.faces.new([w4, w3, v3, v4])
            bm.faces.new([v1, v2, w2, w1])

bm.to_mesh(trim_mesh)
bm.free()

# -------------------------------------------------------------------------
# Part C: Projecting Sandstone Window Sill
# -------------------------------------------------------------------------
sill_mesh = bpy.data.meshes.new("Window_Sill_Mesh")
sill_obj = bpy.data.objects.new("Window_Sill", sill_mesh)
col.objects.link(sill_obj)
sill_obj.data.materials.append(mat_trim)

bm = bmesh.new()
# Sill width: win_w + 2*trim_w + 0.1m, depth D + 0.2m, height 0.16m
sw = win_w + 2*trim_w + 0.1
sd = D + 0.22
sh = 0.16
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(sw, sd, sh), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, sill_h - sh/2), verts=bm.verts)
bm.to_mesh(sill_mesh)
bm.free()

# Bevel modifier on sill
bev = sill_obj.modifiers.new("Bevel", type='BEVEL')
bev.width = 0.03
bev.segments = 2

# -------------------------------------------------------------------------
# Part D: Gothic Tracery & Frame (Black Metal / Wood)
# -------------------------------------------------------------------------
frame_mesh = bpy.data.meshes.new("Gothic_Muntin_Mesh")
frame_obj = bpy.data.objects.new("Gothic_Muntin", frame_mesh)
col.objects.link(frame_obj)
frame_obj.data.materials.append(mat_metal)

bm = bmesh.new()
# Center mullion pillar (vertical divider in middle of window)
mw, md, mh = 0.08, 0.12, (peak_h - sill_h)
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(mw, md, mh), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, sill_h + mh/2), verts=bm.verts)

# Horizontal transom bar at spring height
tw, td, th = win_w, 0.08, 0.08
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(tw, td, th), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, spring_h), verts=bm.verts)

# Sub-arch left and right (dual lancets)
for sign_x in [-0.5, 0.5]:
    sub_w = win_w / 2 - 0.05
    sub_x = sign_x * (win_w / 4)
    # Small circular rose / petal rosette at top
    pass

# Rosette circle near top
circle_r = 0.35
c_res = 12
c_pts = []
for i in range(c_res):
    a = (i / c_res) * 2 * math.pi
    c_pts.append((circle_r * math.cos(a), circle_r * math.sin(a)))

# Create rosette ring
for i in range(c_res):
    i_next = (i + 1) % c_res
    p1 = c_pts[i]
    p2 = c_pts[i_next]
    # Small rod
    v1 = bm.verts.new((p1[0], -0.04, spring_h + 0.45 + p1[1]))
    v2 = bm.verts.new((p2[0], -0.04, spring_h + 0.45 + p2[1]))
    v3 = bm.verts.new((p2[0], 0.04, spring_h + 0.45 + p2[1]))
    v4 = bm.verts.new((p1[0], 0.04, spring_h + 0.45 + p1[1]))
    bm.faces.new([v1, v2, v3, v4])

bm.to_mesh(frame_mesh)
bm.free()

# -------------------------------------------------------------------------
# Part E: Glass Pane
# -------------------------------------------------------------------------
glass_mesh = bpy.data.meshes.new("Window_Glass_Mesh")
glass_obj = bpy.data.objects.new("Window_Glass", glass_mesh)
col.objects.link(glass_obj)
glass_obj.data.materials.append(mat_glass)

bm = bmesh.new()
# Thin glass polygon matching window opening
gw = win_w - 0.02
v_front = [bm.verts.new((x * 0.98, -0.01, z)) for x, z in arch_pts]
v_front = [bm.verts.new((-gw/2, -0.01, sill_h))] + v_front + [bm.verts.new((gw/2, -0.01, sill_h))]
bm.faces.new(v_front)

v_back = [bm.verts.new((x * 0.98, 0.01, z)) for x, z in arch_pts]
v_back = [bm.verts.new((-gw/2, 0.01, sill_h))] + v_back + [bm.verts.new((gw/2, 0.01, sill_h))]
bm.faces.new(list(reversed(v_back)))

bm.to_mesh(glass_mesh)
bm.free()

# -------------------------------------------------------------------------
# Set Up Camera & Render Studio Preview
# -------------------------------------------------------------------------
cam_data = bpy.data.cameras.new("StudioCam")
cam = bpy.data.objects.new("StudioCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
cam.location = (-3.2, -5.5, 3.2)
cam.rotation_euler = (math.radians(72), 0, math.radians(-30))

# Studio Lighting
key_data = bpy.data.lights.new("KeyLight", 'AREA')
key_data.energy = 400
key_data.size = 3.0
key_light = bpy.data.objects.new("KeyLight", key_data)
bpy.context.scene.collection.objects.link(key_light)
key_light.location = (-4, -4, 5)
key_light.rotation_euler = (math.radians(45), 0, math.radians(-45))

fill_data = bpy.data.lights.new("FillLight", 'AREA')
fill_data.energy = 150
fill_data.size = 4.0
fill_light = bpy.data.objects.new("FillLight", fill_data)
bpy.context.scene.collection.objects.link(fill_light)
fill_light.location = (4, -4, 3)

# Render preview
bpy.context.scene.render.resolution_x = 960
bpy.context.scene.render.resolution_y = 720
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.context.scene.render.filepath = os.path.abspath("modular_window_preview.png")

bpy.ops.render.render(write_still=True)

# Save .blend file
output_blend = os.path.abspath("Modular_Gothic_Window.blend")
bpy.ops.wm.save_as_mainfile(filepath=output_blend)
print("Saved Modular_Gothic_Window.blend successfully!")
