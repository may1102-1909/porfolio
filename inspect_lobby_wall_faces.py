import bpy
import bmesh

lobby = bpy.data.objects.get('South_Entrance_Wing_Front')
bm = bmesh.new()
bm.from_mesh(lobby.data)

# Let's inspect face groups or coordinates
# For example, what are the bounds of faces facing -Y?
wall_candidates = [f for f in bm.faces if abs(f.normal.y + 1.0) < 0.15]
print(f'Faces with normal.y close to -1: {len(wall_candidates)}')

# Area distribution
areas = [f.calc_area() for f in wall_candidates]
print(f'Max area: {max(areas):.4f}, Min area: {min(areas):.4f}, Average area: {sum(areas)/len(areas):.4f}')

# How many faces have area > 0.05?
large_wall = [f for f in wall_candidates if f.calc_area() > 0.04]
print(f'Wall faces with area > 0.04: {len(large_wall)}')

# Check Y coordinates of these faces
y_coords = [f.calc_center_median().y for f in large_wall]
print(f'Y range of large wall faces: min={min(y_coords):.3f}, max={max(y_coords):.3f}')

bm.free()
