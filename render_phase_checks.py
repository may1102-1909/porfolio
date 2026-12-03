import bpy
import math

scene = bpy.context.scene
col_cam = bpy.data.collections.get("05_Cameras_and_Lights")

def setup_cam(name, loc, rot):
    cam_data = bpy.data.cameras.new(name)
    cam_obj = bpy.data.objects.new(name, cam_data)
    col_cam.objects.link(cam_obj)
    cam_obj.location = loc
    cam_obj.rotation_euler = rot
    cam_data.clip_end = 1000
    return cam_obj

# South Wing view (looking South from middle of quad)
cam_south = setup_cam("Cam_South", (0.0, 15.0, 4.0), (math.radians(78), 0, math.radians(180)))
scene.camera = cam_south
scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\test_south_wing.png"
bpy.ops.render.render(write_still=True)

# High Birds Eye Overview (looking down showing all 4 sides)
cam_birds = setup_cam("Cam_BirdsEye", (0.0, 21.0, 42.0), (math.radians(20), 0, math.radians(180)))
scene.camera = cam_birds
scene.render.filepath = r"c:\Users\tanma\OneDrive\Documents\blender\test_birds_eye.png"
bpy.ops.render.render(write_still=True)

print("Rendered test_south_wing.png and test_birds_eye.png")
