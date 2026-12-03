import bpy
import bmesh

bpy.ops.wm.open_mainfile(filepath=r'c:\Users\tanma\OneDrive\Documents\blender\Quad.blend')
lobby = bpy.data.objects.get('South_Entrance_Wing_Front')
bm = bmesh.new()
bm.from_mesh(lobby.data)

print(f'Total faces in lobby: {len(bm.faces)}')
# Check normals of faces facing south/north
north_facing = [f for f in bm.faces if f.normal.y < -0.7]
print(f'Faces facing courtyard (-Y): {len(north_facing)}')

# Sample a few faces facing -Y: what are their X, Z, material_index, area?
large_flat_wall = [f for f in north_facing if f.calc_area() > 0.05 and f.material_index == 2]
print(f'Large flat wall faces facing courtyard with material_index==2: {len(large_flat_wall)}')

bm.free()
