#!/usr/bin/env blender -b --factory-startup --
# Blender 3D overlay scenes (Workbench, transparent film).
# Usage: blender -b --factory-startup --python blender_overlays.py -- <scene> <frames> <outdir>
import bpy, sys, os

argv = sys.argv[sys.argv.index("--") + 1:]
SCENE, NFRAMES, OUTDIR = argv[0], int(argv[1]), argv[2]
os.makedirs(OUTDIR, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.fps = 30
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = os.path.join(OUTDIR, "frame_")
sc.frame_start, sc.frame_end = 1, NFRAMES
sh = sc.display.shading
sh.type = 'SOLID'; sh.color_type = 'MATERIAL'  # Blender 4.0 Workbench enums
try: sh.light = 'STUDIO'
except Exception: pass

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1.0); return m

def box(name, x, height, color, grow_start, grow_end):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, height / 2))
    o = bpy.context.active_object; o.name = name
    o.scale = (1.15, 1.15, height)
    o.data.materials.append(mat(name, color))
    bev = o.modifiers.new("bev", 'BEVEL'); bev.width = 0.05; bev.segments = 2
    # grow animation: scale z + location z keyframed so the bar rises from baseline z=0
    o.location.z = height * 0.015; o.scale.z = height * 0.03
    o.keyframe_insert("scale", frame=grow_start); o.keyframe_insert("location", frame=grow_start)
    o.location.z = height / 2; o.scale.z = height
    o.keyframe_insert("scale", frame=grow_end); o.keyframe_insert("location", frame=grow_end)
    return o

def stack_box(name, x, y0, height, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0, y0 + height / 2))
    o = bpy.context.active_object; o.name = name
    o.scale = (1.15, 1.15, height)
    o.data.materials.append(mat(name, color))
    bev = o.modifiers.new("bev", 'BEVEL'); bev.width = 0.05; bev.segments = 2
    return o

def text(body, x, y, z, size, color, name="txt"):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size
    cu.extrude = 0.05; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.materials.append(mat(name + body[:8], color))
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    o.location = (x, -0.75, z); o.rotation_euler = (1.5708, 0, 0)  # face camera (-Y)
    return o

BLUE = (0.18, 0.49, 0.96); RED = (0.90, 0.28, 0.30); AMBER = (1.0, 0.69, 0.0); GREEN = (0.20, 0.78, 0.45); WHITE = (1, 1, 1)

if SCENE == "federal":
    box("tx", -1.7, 2.6, BLUE, 8, 52); box("ca", 1.7, 2.6, RED, 16, 60)
    text("$13,170", 0, 0, 3.55, 0.85, WHITE)
    text("LAYER 1 · FEDERAL", 0, 0, 4.35, 0.42, AMBER)
    text("TEXAS", -1.7, 0, 0.28, 0.34, WHITE); text("CALIFORNIA", 1.7, 0, 0.28, 0.34, WHITE)
elif SCENE == "fica":
    box("ss", -2.3, 2.6, AMBER, 8, 55); box("med", -0.2, 0.61, RED, 30, 70)
    stack_box("tot1", 2.1, 0.0, 2.6, AMBER); stack_box("tot2", 2.1, 2.6, 0.61, RED)
    text("$7,650 FICA", 0, 0, 3.95, 0.62, WHITE)
    text("LAYER 2 · BOTH STATES", 0, 0, 4.6, 0.38, AMBER)
    text("SS $6,200", -2.3, 0, 0.3, 0.34, WHITE)
    text("MED $1,450", 0.35, 0, 0.3, 0.34, WHITE)
    text("TOTAL", 2.1, 0, 0.3, 0.3, WHITE)
elif SCENE == "equation":
    box("ca", -2.4, 2.4, RED, 8, 55); box("sdi", 0.0, 0.6, AMBER, 35, 75)
    box("tot", 2.4, 3.0, GREEN, 60, 110)
    text("$5,208", -2.4, 0, 3.0, 0.5, WHITE); text("$1,300", 0, 0, 1.25, 0.5, WHITE); text("$6,508", 2.4, 0, 3.6, 0.62, WHITE)
    text("CA TAX", -2.4, 0, 0.28, 0.32, WHITE); text("SDI", 0, 0, 0.28, 0.32, WHITE); text("THE GAP", 2.4, 0, 0.28, 0.32, WHITE)
    text("THE WHOLE GAP", 0, 0, 4.45, 0.5, AMBER)
else:
    raise SystemExit("unknown scene " + SCENE)

# camera: pulled back + aimed at z=1.9 so titles/numbers stay in frame (v1 cropped them)
target = bpy.data.objects.new("tgt", None); bpy.context.collection.objects.link(target)
target.location = (0, 0, 1.9)
cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 42
cam = bpy.data.objects.new("cam", cam_data)
bpy.context.collection.objects.link(cam); sc.camera = cam
cam.location = (-1.6, -14.5, 4.0); cam.rotation_euler = (1.22, 0, -0.10)
cam.keyframe_insert("location", frame=1); cam.keyframe_insert("rotation_euler", frame=1)
cam.location = (1.6, -14.5, 4.6); cam.rotation_euler = (1.18, 0, 0.10)
cam.keyframe_insert("location", frame=NFRAMES); cam.keyframe_insert("rotation_euler", frame=NFRAMES)
con = cam.constraints.new('TRACK_TO'); con.target = target; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'

bpy.ops.render.render(animation=True)
print("RENDERED", SCENE, NFRAMES, "frames ->", OUTDIR)
