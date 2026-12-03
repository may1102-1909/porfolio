import bpy, mathutils, math, os, time, shutil

print("=== Starting Quad Reconstruction Video Pipeline ===")

# Directory setup
frames_dir = os.path.abspath("video_raw_frames")
if os.path.exists(frames_dir):
    shutil.rmtree(frames_dir)
os.makedirs(frames_dir, exist_ok=True)

# Scene objects
floor_obj = bpy.data.objects.get("quadBasketballFloorPhysicalFixed")
floor_obj2 = bpy.data.objects.get("quadBasketballFloorPhysicalFixed.001")
hall_obj = bpy.data.objects.get("quadHallPhysicalFixed")
reception_obj = bpy.data.objects.get("quadReceptionPhysicalFixed")
lobby_obj = bpy.data.objects.get("quadLobbyPhysicalFixed")
chapel_obj = bpy.data.objects.get("quadChapelPhysicalFixed")

all_objs = [floor_obj, floor_obj2, hall_obj, reception_obj, lobby_obj, chapel_obj]

# Add sunlight
sun = bpy.data.objects.get("ReconSun")
if not sun:
    sun_data = bpy.data.lights.new(name="ReconSun", type='SUN')
    sun_data.energy = 4.0
    sun = bpy.data.objects.new("ReconSun", sun_data)
    bpy.context.scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), math.radians(25), math.radians(45))

# Camera setup
cam = bpy.data.objects.get("ReconCam")
if not cam:
    cam_data = bpy.data.cameras.new("ReconCam")
    cam = bpy.data.objects.new("ReconCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
cam.data.clip_end = 3000
bpy.context.scene.camera = cam

# Set render resolution and fast samples
scene = bpy.context.scene
scene.render.resolution_x = 960
scene.render.resolution_y = 540
if hasattr(scene.eevee, 'render_samples'):
    scene.eevee.render_samples = 4
elif hasattr(scene.eevee, 'taa_render_samples'):
    scene.eevee.taa_render_samples = 4

scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 90
scene.render.filepath = os.path.join(frames_dir, "frame_")

# Keyframe visibility and camera animation
# Total frames: 180 (at 15 fps = 12 seconds)
scene.frame_start = 1
scene.frame_end = 180

def set_vis(obj, visible, frame):
    if not obj:
        return
    obj.hide_render = not visible
    obj.keyframe_insert(data_path="hide_render", frame=frame)

# Phase 1: Frame 1-25 -> Floor only
for f in range(1, 181):
    scene.frame_set(f)
    
    # Object visibility timeline
    is_floor = True
    is_hall = (f >= 25)
    is_reception = (f >= 55)
    is_lobby = (f >= 85)
    is_chapel = (f >= 115)
    
    set_vis(floor_obj, is_floor, f)
    set_vis(floor_obj2, is_floor, f)
    set_vis(hall_obj, is_hall, f)
    set_vis(reception_obj, is_reception, f)
    set_vis(lobby_obj, is_lobby, f)
    set_vis(chapel_obj, is_chapel, f)
    
    # Camera path: smooth orbit looking at (15, 10, 20)
    target = mathutils.Vector((15, 10, 20))
    # Angle sweeps from -40 deg to +120 deg
    angle = math.radians(-50 + (f / 180.0) * 160.0)
    radius = 240.0
    cam_z = 150.0 + 30.0 * math.sin(f / 30.0)
    
    cam_x = target.x + radius * math.sin(angle)
    cam_y = target.y - radius * math.cos(angle)
    cam.location = (cam_x, cam_y, cam_z)
    
    direction = target - cam.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam.rotation_euler = rot_quat.to_euler()
    cam.keyframe_insert(data_path="location", frame=f)
    cam.keyframe_insert(data_path="rotation_euler", frame=f)

print("Starting Blender render of 180 frames...")
t_start = time.time()
bpy.ops.render.render(animation=True)
print(f"Render completed in {time.time() - t_start:.1f}s")
