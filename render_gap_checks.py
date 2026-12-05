import bpy
import math

scene = bpy.context.scene
col_cam = bpy.data.collections.get('05_Cameras_and_Lights')

def setup_cam(name, loc, tgt, fov=62):
    old_c = bpy.data.objects.get(name)
    if old_c: bpy.data.objects.remove(old_c, do_unlink=True)
    old_t = bpy.data.objects.get(name + '_Target')
    if old_t: bpy.data.objects.remove(old_t, do_unlink=True)
    cd = bpy.data.cameras.new(name)
    co = bpy.data.objects.new(name, cd)
    col_cam.objects.link(co)
    co.location = loc
    cd.angle = math.radians(fov)
    cd.clip_end = 1000
    to = bpy.data.objects.new(name + '_Target', None)
    to.location = tgt
    col_cam.objects.link(to)
    tt = co.constraints.new(type='TRACK_TO')
    tt.target = to
    tt.track_axis = 'TRACK_NEGATIVE_Z'
    tt.up_axis = 'UP_Y'
    return co

c1 = setup_cam('Cam_Verify_Classroom_Base', (2.0, 26.0, 1.8), (-12.0, 20.0, 3.0), fov=66)
c2 = setup_cam('Cam_Verify_SE_Corner', (-2.0, 26.0, 2.2), (11.5, 41.0, 4.5), fov=64)
c3 = setup_cam('Cam_Verify_Colonnade_Base', (-2.0, 26.0, 2.0), (13.5, 16.0, 4.0), fov=66)

scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 1600
scene.render.resolution_y = 900

for cam, fname in [
    (c1, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_1_classroom.png'),
    (c2, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_2_se_corner.png'),
    (c3, r'c:\Users\tanma\OneDrive\Documents\blender\verify_gap_fix_3_colonnade.png'),
]:
    scene.camera = cam
    scene.render.filepath = fname
    bpy.ops.render.render(write_still=True)
    print('Rendered', fname)
