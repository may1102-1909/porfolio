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
    
    # In Quad_Backup.blend:
    # Scale in Quad_Backup was (86.737, 76.931, 76.931)
    # The mesh has local coords:
    # Local X span = 1.108606, Local Y span = 0.975411, Local Z span = 0.252313
    # Wait, in Quad_Backup.blend, dimensions were:
    # X (depth) = 19.41, Y (width) = 96.16, Z (height) = 75.04
    # Wait! In local coords:
    # Local X span was 1.1086, scaled by 86.737 gives 96.16 (Width!)
    # Local Y span was 0.9754, scaled by 76.931 gives 75.04 (Height!)
    # Local Z span was 0.2523, scaled by 76.931 gives 19.41 (Depth!)
    
    # So in the original mesh:
    # Local X is WIDTH!
    # Local Y is HEIGHT!
    # Local Z is DEPTH!
    # And in Quad_Backup, the object had NO rotation, but wait: why was X depth in world?
    # Because in Quad_Backup, did it have rotation?
    # Let's check: in Quad_Backup, obj.rotation_euler was (0,0,0).
    # But wait, why did X span 19.41 and Y span 96.16?
    # Let's check: local X span was 1.1086 * 86.737 = 96.16!
    # So in Quad_Backup, X was 96.16, Y was 75.04, Z was 19.41!
    pass
