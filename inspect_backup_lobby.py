import bpy

bpy.ops.wm.open_mainfile(filepath=r'c:\Users\tanma\OneDrive\Documents\blender\Quad_Backup.blend')
lobby = bpy.data.objects.get('quadLobbyPhysicalFixed')
if lobby:
    slot_counts = {}
    for p in lobby.data.polygons:
        slot_counts[p.material_index] = slot_counts.get(p.material_index, 0) + 1
    print('Backup Lobby polygon material distribution:', slot_counts)
    for i, m in enumerate(lobby.data.materials):
        print(f'Slot {i}: {m.name if m else None}')
