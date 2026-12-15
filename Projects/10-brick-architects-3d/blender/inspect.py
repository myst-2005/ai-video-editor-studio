import bpy, collections
sc = bpy.context.scene
print("SCENE", sc.name, sc.render.engine, sc.frame_start, sc.frame_end, sc.render.resolution_x, sc.render.resolution_y, "cam", sc.camera.name if sc.camera else None)
objs = [o for o in bpy.data.objects]
print("OBJECTS", len(objs), collections.Counter(o.type for o in objs))
prefix = collections.Counter()
for o in objs:
    prefix[o.name.split("_")[0].split(".")[0]] += 1
print("PREFIXES", prefix.most_common(60))
print("COLLECTIONS", [(c.name, len(c.objects)) for c in bpy.data.collections][:40])
anim = [o.name for o in objs if o.animation_data and o.animation_data.action][:30]
print("ANIMATED", len(anim), anim)
import mathutils
def bbox(o):
    cs = [o.matrix_world @ mathutils.Vector(c) for c in o.bound_box]
    return [round(min(c[i] for c in cs),2) for i in range(3)], [round(max(c[i] for c in cs),2) for i in range(3)]
for o in sorted([o for o in objs if o.type=="MESH"], key=lambda o: -o.dimensions.length)[:25]:
    print(" ", o.name, bbox(o), len(o.data.polygons), o.hide_render)
