import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
d = r'C:\Users\Andrew Fenson\3d-print\openpuck-enclosure'
for n in ('base', 'lid'):
    bpy.ops.wm.stl_import(filepath=d + '\\openpuck_' + n + '.stl')
    o = bpy.context.selected_objects[0]
    o.name = 'openpuck_' + n
lid = bpy.data.objects['openpuck_lid']
lid.location.x = 0
lid.location.z = 40   # lift the lid above the base so both are visible
for a in bpy.context.screen.areas:
    if a.type == 'VIEW_3D':
        with bpy.context.temp_override(area=a, region=a.regions[-1]):
            bpy.ops.view3d.view_all()
print([(o.name, tuple(round(v, 1) for v in o.dimensions)) for o in bpy.data.objects])
