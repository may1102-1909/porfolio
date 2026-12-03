import bpy
import math

# Open Quad.blend
bpy.ops.wm.open_mainfile(filepath=r"c:\Users\tanma\OneDrive\Documents\blender\Quad.blend")

scene = bpy.context.scene

# 1. Clear out 01_Chapel_Facade collection
col_chapel = bpy.data.collections.get("01_Chapel_Facade")
if col_chapel:
    for obj in list(col_chapel.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
else:
    col_chapel = bpy.data.collections.new("01_Chapel_Facade")
    scene.collection.children.link(col_chapel)

# 2. Append quadChapelPhysicalFixed and all materials from Quad_Backup.blend
backup_path = r"c:\Users\tanma\OneDrive\Documents\blender\Quad_Backup.blend"

with bpy.data.libraries.load(backup_path, link=False) as (data_from, data_to):
    data_to.objects = ['quadChapelPhysicalFixed']
    data_to.materials = [m for m in data_from.materials if m in ['Pillars.020', 'Stylised Rock wall.013', 'New Glass.002', 'Black.010', 'Material.017']]

chapel_obj = None
for obj in data_to.objects:
    if obj.name.startswith('quadChapelPhysicalFixed'):
        chapel_obj = obj
        break

if chapel_obj:
    col_chapel.objects.link(chapel_obj)
    
    # Set rotation mode to XYZ
    chapel_obj.rotation_mode = 'XYZ'
    # Rotation: (90 deg, 0, 180 deg) so front faces +Y and tunnels extend into -Y (backwards)
    chapel_obj.rotation_euler = (math.radians(90), 0, math.radians(180))
    
    # Scale: local X span = 1.1086065769195557
    s = 26.0 / 1.1086065769195557
    chapel_obj.scale = (s, s, s)
    
    # Location
    chapel_obj.location = (0.0, 0.0, 0.5073494911193848 * s)
    
    bpy.context.view_layer.update()
    print("Placed quadChapelPhysicalFixed successfully!")
    print("Dimensions:", chapel_obj.dimensions)
    print("Location:", chapel_obj.location)

# 3. Update Quad colors (Sandstone trims + dark tarmac court + Kurla basalt)
mat_paving = bpy.data.materials.get("Mat_CourtyardPaving")
if mat_paving and mat_paving.node_tree:
    bsdf = next(n for n in mat_paving.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.08, 0.08, 0.09, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.88

mat_trim = bpy.data.materials.get("Mat_CreamTrim")
if mat_trim and mat_trim.node_tree:
    bsdf = next(n for n in mat_trim.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.604, 0.352, 0.138, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.55

# Also update Mat_BasaltStone on wings to use Stylised Rock wall.013 or rich dark basalt
mat_stone = bpy.data.materials.get("Mat_BasaltStone")
mat_rock = bpy.data.materials.get("Stylised Rock wall.013")

# 4. Save to Quad.blend and St_Xaviers_College_Rebuild.blend
blend_quad = r"c:\Users\tanma\OneDrive\Documents\blender\Quad.blend"
blend_rebuild = r"c:\Users\tanma\OneDrive\Documents\blender\St_Xaviers_College_Rebuild.blend"

# Set camera and render
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

cam = bpy.data.objects.get("Cam_Courtyard_Vista")
if cam:
    scene.camera = cam

render_path = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_courtyard_vista.png"
scene.render.filepath = render_path
bpy.ops.render.render(write_still=True)
print("Rendered courtyard vista")

cam_aerial = bpy.data.objects.get("Cam_Aerial_Overview")
if cam_aerial:
    scene.camera = cam_aerial
    scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\st_xaviers_aerial_overview.png"
    bpy.ops.render.render(write_still=True)
    print("Rendered aerial overview")

scene.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=blend_quad)
bpy.ops.wm.save_as_mainfile(filepath=blend_rebuild)
print("Saved both blend files successfully!")
