import bpy
import math

scene = bpy.context.scene
col_cam = bpy.data.collections.get("05_Cameras_and_Lights")

def setup_tracked_cam(name, loc, target_pos, fov_deg=65):
    # Remove existing camera/target if any
    old_cam = bpy.data.objects.get(name)
    if old_cam:
        bpy.data.objects.remove(old_cam, do_unlink=True)
    old_tgt = bpy.data.objects.get(f"{name}_Target")
    if old_tgt:
        bpy.data.objects.remove(old_tgt, do_unlink=True)
        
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

# 1. South Entrance Wing (looking at Phase 4 from elevated chapel porch)
cam_south = setup_tracked_cam("Cam_South_Elevated", (0.0, 4.0, 9.0), (0.0, 43.0, 6.0), fov_deg=65)
scene.camera = cam_south
scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\test_south_wing_elevated.png"
bpy.ops.render.render(write_still=True)

# 2. Colonnade Wing Elevation (looking East at Phase 2)
cam_col = setup_tracked_cam("Cam_Colonnade_Elevation", (-6.0, 21.0, 5.0), (14.0, 21.0, 7.0), fov_deg=70)
scene.camera = cam_col
scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\test_colonnade_wing.png"
bpy.ops.render.render(write_still=True)

# 3. Classroom Wing Elevation (looking West at Phase 3)
cam_cls = setup_tracked_cam("Cam_Classroom_Elevation", (6.0, 21.0, 5.0), (-13.0, 21.0, 7.0), fov_deg=70)
scene.camera = cam_cls
scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\test_classroom_wing.png"
bpy.ops.render.render(write_still=True)

# 4. Birds-eye Quadrangle (showing all 4 wings)
cam_all = setup_tracked_cam("Cam_All_Wings_Aerial", (0.0, -10.0, 38.0), (0.0, 22.0, 2.0), fov_deg=60)
scene.camera = cam_all
scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\test_all_wings_aerial.png"
bpy.ops.render.render(write_still=True)

print("Rendered all 4 phase check views!")
