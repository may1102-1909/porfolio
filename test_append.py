import bpy
import math

# Open Quad.blend
bpy.ops.wm.open_mainfile(filepath=r"c:\Users\tanma\OneDrive\Documents\blender\Quad.blend")

# Append quadChapelPhysicalFixed from Quad_Backup.blend
backup_path = r"c:\Users\tanma\OneDrive\Documents\blender\Quad_Backup.blend"

# Check what objects are available in Quad_Backup.blend
with bpy.data.libraries.load(backup_path, link=False) as (data_from, data_to):
    data_to.objects = ['quadChapelPhysicalFixed']
    data_to.materials = ['Pillars.020', 'Stylised Rock wall.013', 'New Glass.002', 'Black.010', 'Material.017']

chapel_ref = None
for obj in data_to.objects:
    if obj.name == 'quadChapelPhysicalFixed':
        chapel_ref = obj
        break

if chapel_ref:
    print("Successfully appended quadChapelPhysicalFixed!")
    print(f"Dimensions: {chapel_ref.dimensions}")
    print(f"Location: {chapel_ref.location}")
    print(f"Rotation: {chapel_ref.rotation_euler}")
    print(f"Materials: {[m.name for m in chapel_ref.data.materials]}")
else:
    print("Failed to append quadChapelPhysicalFixed")
