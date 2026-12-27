"""Render the Tet goat running cycle with Blender 5.x.
Run from the project root with Blender in background mode.
"""
import bpy, math, os
from mathutils import Vector

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
out = os.path.abspath("assets/goat3d")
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

# Rounded body and sculpted head, facing +X.
ball("Body", (0,0,1.20), (.86,.47,.55), fur)
ball("Fluffy chest", (.58,0,1.34), (.38,.39,.48), lightfur)
ball("Neck", (.77,0,1.58), (.29,.32,.43), fur, rot=(0,.30,0))
ball("Head", (1.02,0,1.86), (.43,.38,.43), lightfur)
ball("Muzzle", (1.34,0,1.70), (.31,.29,.22), fur)
ball("Nose", (1.60,0,1.78), (.095,.16,.10), hoof)
ball("Beard", (1.14,0,1.44), (.13,.15,.24), lightfur, rot=(0,-.28,0))
ball("Tail", (-.86,0,1.42), (.24,.20,.23), lightfur, rot=(0,-.35,0))
# Ears, eyes, cheeks, horns on both sides.
for side in (-1,1):
    ball("Ear", (.80, side*.43,1.96), (.26,.12,.13), fur,
         rot=(side*.20, -.18, side*.35))
    ball("Inner ear", (.79, side*.50,1.98), (.16,.055,.075), pink,
         rot=(side*.20, -.18, side*.35))
    ball("Eye rim", (1.23,side*.325,1.99), (.145,.085,.17), horn)
    ball("Eye", (1.26,side*.373,2.00), (.112,.064,.135), eye)
    ball("Eye glint", (1.29,side*.418,2.065), (.036,.022,.04), lightfur)
    ball("Blush", (1.20,side*.352,1.79), (.12,.032,.065), pink)
    tube("Curved horn", [(.91,side*.20,2.16),(.80,side*.25,2.42),
                          (.67,side*.27,2.59),(.59,side*.26,2.60)],
         .13, horn, [1,.82,.43,.035])
    tube("Horn highlight", [(.91,side*.20-.02,2.20),(.82,side*.25-.02,2.42),
                              (.70,side*.27-.02,2.56)],
         .024, gold, [1,.8,.1])
# Forehead tuft.
for x,y,z,r in [(1.00,0,2.22,.15),(1.14,-.08,2.20,.12),(1.13,.09,2.20,.12)]:
    ball("Forelock", (x,y,z), (r,r,r*.82), lightfur)

# Collar and bell.
pts = [(.76+.22*math.cos(t), .33*math.sin(t), 1.55+.08*math.cos(t))
       for t in [2*math.pi*i/32 for i in range(33)]]
tube("Red collar", pts, .063, red)
ball("Bell loop", (.80,-.35,1.54), (.07,.065,.07), gold)
ball("Bell", (.81,-.37,1.41), (.13,.115,.15), gold)
ball("Bell clapper", (.81,-.37,1.28), (.05,.05,.05), hoof)

# Curved silk saddle, fitted to the body.
def saddle_point(x, theta, lift=.035):
    q = math.sqrt(max(.01, 1-(x/.88)**2))
    return (x, (.47*q+lift)*math.sin(theta),
            1.20+(.55*q+lift)*math.cos(theta))
verts=[]; faces=[]
nx, nt = 18, 28
for i in range(nx+1):
    x = -.62 + .98*i/nx
    for j in range(nt+1):
        t = -1.64 + 3.28*j/nt
        verts.append(saddle_point(x,t))
for i in range(nx):
    for j in range(nt):
        a=i*(nt+1)+j
        faces.append((a,a+1,a+nt+2,a+nt+1))
mesh=bpy.data.meshes.new("Saddle cloth mesh")
mesh.from_pydata(verts,[],faces); mesh.update()
cloth=bpy.data.objects.new("Red silk saddle",mesh)
bpy.context.collection.objects.link(cloth)
finish(cloth, red)
for x in (-.62,.36):
    tube("Gold piping", [saddle_point(x,-1.64+3.28*j/32,.055) for j in range(33)], .025, gold)
for t in (-1.64,1.64):
    tube("Gold hem", [saddle_point(-.62+.98*i/24,t,.055) for i in range(25)], .025, gold)
# Embossed flower on each side of the saddle.
for side in (-1,1):
    x,y,z = saddle_point(-.13,side*1.13,.07)
    for i in range(5):
        a=2*math.pi*i/5
        ball("Gold petal", (x+.095*math.cos(a),y,z+.095*math.sin(a)),
             (.064,.038,.064), gold)
    ball("Flower center", (x,y+side*.025,z), (.05,.04,.05), darkred)

# Independent leg pivots for a looping gallop.
legs=[]
for x,y,phase in [(-.52,-.27,0),(.48,-.27,math.pi),
                   (-.52,.27,math.pi),(.48,.27,0)]:
    pivot=bpy.data.objects.new("Leg pivot",None)
    bpy.context.collection.objects.link(pivot)
    pivot.location=(x,y,1.02)
    ball("Upper leg", (0,0,-.22), (.16,.15,.30), fur, pivot)
    ball("Lower leg", (.03,0,-.57), (.105,.105,.24), lightfur, pivot)
    ball("Hoof", (.075,0,-.82), (.18,.14,.13), hoof, pivot)
    ball("Hoof rim", (.068,0,-.73), (.15,.125,.045), gold, pivot)
    legs.append((pivot,phase))

def point_at(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

bpy.ops.object.camera_add(location=(4.2,-8.5,4.1))
camera=bpy.context.object
camera.data.type="ORTHO"
camera.data.ortho_scale=4.25
point_at(camera, (.18,0,1.28))
scene.camera=camera

def area(name, loc, target, power, color, size):
    bpy.ops.object.light_add(type="AREA",location=loc)
    o=bpy.context.object; o.name=name
    o.data.energy=power; o.data.color=color; o.data.shape="DISK"; o.data.size=size
    point_at(o,target)
area("Warm key", (1,-4,7), (0,0,1.2), 650, (1,.87,.69), 5)
area("Soft fill", (-4,-1,4), (0,0,1.2), 420, (.75,.86,1), 4)
area("Golden rim", (2,4,5), (0,0,1.3), 750, (1,.72,.36), 3)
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
        pivot.rotation_euler[1]=.58*math.sin(t+phase)
    scene.render.filepath=os.path.join(out, f"run-{frame}.png")
    bpy.ops.render.render(write_still=True)
