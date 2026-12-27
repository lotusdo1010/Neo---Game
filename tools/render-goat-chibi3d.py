"""Render the chibi Tet goat running cycle with Blender 5.x.
Run from the project root with Blender in background mode.
"""
import bpy, math, os
from mathutils import Vector

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
out = os.path.abspath("assets/goat-chibi3d")
os.makedirs(out, exist_ok=True)

def material(name, color, rough=.38, metal=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

fur = material("Ivory fur", (.91,.76,.51), .52)
lightfur = material("Cream highlights", (1,.88,.66), .48)
hoof = material("Dark walnut hooves", (.15,.065,.026), .28)
gold = material("Warm gold", (.95,.53,.10), .24, .56)
horn = material("Golden horn", (.58,.30,.08), .32, .28)
red = material("Vermilion silk", (.63,.028,.018), .3)
darkred = material("Crimson edging", (.25,.012,.009), .38)
eye = material("Obsidian eyes", (.025,.012,.007), .14)
pink = material("Warm blush", (.75,.28,.18), .45)

def finish(obj, mat, parent=None):
    obj.data.materials.append(mat)
    if obj.type == "MESH":
        for p in obj.data.polygons: p.use_smooth = True
    if parent: obj.parent = parent
    return obj

def ball(name, pos, size, mat, parent=None, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=24, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    if rot: obj.rotation_euler = rot
    return finish(obj, mat, parent)

def tube(name, coords, radius, mat, radii=None, parent=None):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 24
    curve.bevel_depth = radius
    curve.bevel_resolution = 5
    curve.resolution_u = 24
    sp = curve.splines.new("BEZIER")
    sp.bezier_points.add(len(coords)-1)
    for i, (p, co) in enumerate(zip(sp.bezier_points, coords)):
        p.co = co
        p.handle_left_type = "AUTO"
        p.handle_right_type = "AUTO"
        if radii: p.radius = radii[i]
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    finish(obj, mat, parent)
    return obj

# A soft, chibi silhouette inspired by the supplied reference.
from mathutils import Vector
forward = Vector((.44, -.898, 0))
right = Vector((.898, .44, 0))
head = Vector((.70, -.04, 1.48))
def face_pos(horizontal, depth, z):
    return head + right*horizontal + forward*depth + Vector((0,0,z))

ball("Round fleece body", (-.30,0,1.01), (.78,.44,.50), fur)
# A few broad fleece lobes soften the silhouette.
for x,z,s in [(-.83,1.16,.22),(-.58,1.40,.23),(-.27,1.44,.23),(.03,1.40,.22),(.27,1.26,.22)]:
    ball("Fleece tuft", (x,0,z), (s,.39,s*.80), lightfur)
ball("Puff tail", (-1.02,0,1.18), (.22,.20,.22), lightfur)
ball("Neck", (.42,0,1.18), (.32,.32,.39), fur)
# Collar follows the neck, with a gold bell on the visible side.
pts=[(.42+.27*math.cos(t), .33*math.sin(t), 1.23+.07*math.cos(t))
     for t in [2*math.pi*i/32 for i in range(33)]]
tube("Red collar",pts,.065,red)
ball("Bell mount", (.49,-.34,1.20), (.065,.065,.065), gold)
ball("Gold bell", (.50,-.37,1.08), (.125,.105,.14), gold)
ball("Bell clapper", (.50,-.37,.95), (.047,.045,.047), hoof)
tube("Bell seam",[(.41,-.44,1.04),(.50,-.47,1.02),(.59,-.44,1.04)],.012,horn)

# Head faces slightly toward the viewer, as in the reference.
ball("Large round head", head, (.54,.47,.54), lightfur)
for side in (-1,1):
    ear=face_pos(side*.58,.015,.02)
    ball("Round ear", ear, (.29,.13,.15), fur, rot=(0,side*.10,.45))
    inner=ear+forward*.095
    ball("Pink inner ear", inner, (.19,.055,.09), pink, rot=(0,side*.10,.45))
    root=face_pos(side*.25,0,.40)
    coords=[root, root+Vector((0,0,.16))-forward*.035,
            root+Vector((0,0,.29))-forward*.10]
    tube("Little horn",coords,.105,horn,[1,.72,.08])
    # Glossy dot eyes and rosy cheeks.
    p=face_pos(side*.205,.425,.00)
    ball("Eye",p,(.078,.078,.095),eye)
    ball("Eye sparkle",p+forward*.056+Vector((0,0,.035)),(.025,.025,.025),lightfur)
    p=face_pos(side*.32,.38,-.14)
    ball("Blush",p,(.105,.075,.06),pink)
nose=face_pos(0,.48,-.13)
ball("Tiny nose",nose,(.085,.075,.063),hoof)
mouth=face_pos(0,.46,-.22)
tube("Smile",[mouth-right*.10+Vector((0,0,.025)),mouth,
              mouth+right*.10+Vector((0,0,.025))],.017,hoof)
# Cloud-like forelock.
for u,z,r in [(-.25,.35,.19),(-.07,.43,.22),(.14,.41,.21),(.30,.31,.16)]:
    ball("Forelock curl",face_pos(u,.10,z),(r,r,r*.9),lightfur)
curl=face_pos(0,.39,.32)
tube("Forelock curl line",[curl-right*.12,curl+Vector((0,0,.045)),
                           curl+right*.10,curl+right*.06-Vector((0,0,.035))],
     .018,horn)

legs=[]
for x,y,phase in [(-.72,-.24,0),(.08,-.24,math.pi),
                   (-.72,.24,math.pi),(.08,.24,0)]:
    pivot=bpy.data.objects.new("Leg pivot",None)
    bpy.context.collection.objects.link(pivot)
    pivot.location=(x,y,.83)
    ball("Short leg",(0,0,-.22),(.16,.15,.28),fur,pivot)
    ball("Hoof",(.035,0,-.57),(.18,.15,.14),hoof,pivot)
    legs.append((pivot,phase))

def point_at(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

bpy.ops.object.camera_add(location=(3.6,-7.5,3.5))
camera=bpy.context.object
camera.data.type="ORTHO"
camera.data.ortho_scale=3.5
point_at(camera,(-.02,0,1.18))
scene.camera=camera
def area(name,loc,target,power,color,size):
    bpy.ops.object.light_add(type="AREA",location=loc)
    o=bpy.context.object; o.name=name
    o.data.energy=power; o.data.color=color; o.data.shape="DISK"; o.data.size=size
    point_at(o,target)
area("Soft key",(1,-4,7),(0,0,1),580,(1,.88,.72),5)
area("Fill",(-4,-1,4),(0,0,1),360,(.78,.87,1),4)
area("Rim",(2,4,5),(0,0,1),650,(1,.76,.43),3)
scene.world.color=(.25,.25,.25)
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.threads_mode="FIXED"
scene.render.threads=8
scene.render.resolution_x=384
scene.render.resolution_y=288
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGBA"
scene.view_settings.view_transform="AgX"
for frame in range(8):
    t=2*math.pi*frame/8
    for pivot,phase in legs:
        pivot.rotation_euler[1]=.60*math.sin(t+phase)
    scene.render.filepath=os.path.join(out,f"run-{frame}.png")
    bpy.ops.render.render(write_still=True)
