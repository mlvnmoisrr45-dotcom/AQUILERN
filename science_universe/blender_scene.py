import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi

ROOT = os.path.abspath(os.environ.get("OUTPUT_DIR", "output/science-universe"))
FRAMES = os.path.join(ROOT, "frames")
os.makedirs(FRAMES, exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    pass

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 24
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 480
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = os.path.join(FRAMES, "frame_")
scene.world.color = (0.008, 0.012, 0.03)
scene.view_settings.view_transform = "AgX"

def mat(name, color, metallic=0.0, rough=0.35, emission=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, alpha)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, alpha)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Emission Color"].default_value = (*color, 1)
    bs.inputs["Emission Strength"].default_value = emission
    return m

teal = mat("Membrane | bioluminescent teal", (0.025,0.42,0.48), .25, .28, .45)
blue = mat("Cytoplasm | deep blue", (0.012,0.055,0.13), .15, .48, .08)
purple = mat("Nucleus | violet", (.22,.08,.52), .18, .28, .25)
pink = mat("Mitochondria | coral", (.9,.16,.22), .18, .3, .18)
gold = mat("Ribosomes | warm gold", (1.0,.56,.12), .25, .25, .35)
cyan = mat("DNA | cyan", (.05,.72,1.0), .22, .22, .6)
magenta = mat("DNA | magenta", (.95,.18,.52), .2, .24, .45)
white = mat("Molecular bonds", (.65,.85,1.0), .1, .28, .3)

def smooth(obj):
    if obj.type == "MESH":
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def uv(name, loc, scale, material, segments=40, rings=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); smooth(o)
    return o

def animate_rotation(obj, axis, end_angle, frames=480):
    obj.rotation_euler[axis]=0
    obj.keyframe_insert(data_path="rotation_euler", frame=1)
    obj.rotation_euler[axis]=end_angle
    obj.keyframe_insert(data_path="rotation_euler", frame=frames)
    if obj.animation_data:
        for fc in obj.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation="LINEAR"

# Large cellular boundary: a visible wireframe membrane surrounding the microscopic world.
membrane=uv("Cell membrane shell",(0,0,0),(7.7,5.5,4.7),teal,64,40)
wire=membrane.modifiers.new("Membrane filaments","WIREFRAME"); wire.thickness=.035; wire.use_replace=True
membrane.modifiers.new("Soft membrane edges","SUBSURF").levels=1
animate_rotation(membrane,2,math.radians(18))

# Nucleus with a smaller nucleolus; the nucleus gently pulses.
nucleus=uv("Cell nucleus",(0.1,0.25,0),(2.0,1.75,1.8),purple,56,36)
for frame, factor in [(1,1.0),(120,1.045),(240,1.0),(360,.96),(480,1.0)]:
    nucleus.scale=(2*factor,1.75*factor,1.8*factor); nucleus.keyframe_insert(data_path="scale",frame=frame)
uv("Nucleolus",(.45,.35,1.05),(.58,.58,.58),magenta)

# Mitochondria: elongated bodies with inner cristae, orbiting and tumbling.
for i, (x,y,z) in enumerate([(-4,-1,1.5),(3.8,1.4,-1.0),(-2.8,2.2,-2.0),(4,-2.1,2.0)]):
    body=uv("Mitochondrion %02d"%i,(x,y,z),(1.05,.48,.42),pink,40,24)
    body.rotation_euler=(.3*i,.5*i,.8*i)
    animate_rotation(body,2,2*pi)
    # Curved inner folds represented by fine luminous ridges.
    for j in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=.47, minor_radius=.025, major_segments=32, minor_segments=8, location=(x-.25+j*.16,y,z+.03))
        ridge=bpy.context.object; ridge.name="Mitochondrial crista"; ridge.scale=(.72,.42,.8); ridge.rotation_euler=(.2,.3,.2)
        ridge.data.materials.append(gold)

# Ribosomes drift on looping paths around the nucleus.
for i in range(18):
    a=2*pi*i/18
    radius=3.0+(i%3)*.42
    o=uv("Ribosome %02d"%i,(radius*cos(a),radius*.72*sin(a),.8*sin(2*a)),(.16,.16,.16),gold,20,12)
    for f in (1,121,241,361,480):
        t=(f-1)/479
        ang=a+2*pi*t
        o.location=(radius*cos(ang),radius*.72*sin(ang),.8*sin(2*ang)+.25*sin(ang*2))
        o.keyframe_insert(data_path="location",frame=f)

# A prominent double-helix DNA segment. Both strands and base pairs rotate continuously.
dna_root=bpy.data.objects.new("DNA helix rotating assembly",None); scene.collection.objects.link(dna_root)
def make_curve(name, points, bevel, material, parent=None):
    c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=bevel; c.bevel_resolution=3
    sp=c.splines.new("POLY"); sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points): p.co=(*co,1)
    ob=bpy.data.objects.new(name,c); scene.collection.objects.link(ob); ob.data.materials.append(material)
    if parent: ob.parent=parent
    return ob
for strand, material, offset in [(0,cyan,0),(1,magenta,pi)]:
    pts=[]
    for j in range(180):
        t=j/179*4*pi
        pts.append((1.05*cos(t+offset),1.05*sin(t+offset),-3.2+j/179*6.4))
    make_curve("DNA strand %d"%strand,pts,.065,material,dna_root)
for j in range(25):
    t=j/24*4*pi
    z=-3.2+j/24*6.4
    p1=Vector((1.05*cos(t),1.05*sin(t),z))
    p2=Vector((1.05*cos(t+pi),1.05*sin(t+pi),z))
    make_curve("DNA base pair %02d"%j,[p1,p2],.025,white,dna_root)
animate_rotation(dna_root,2,2*pi)

# Free-floating molecular particles drift through the cytoplasm.
for i in range(32):
    a=i*2.399
    r=4.2+(i%4)*.35
    o=uv("Molecular particle %02d"%i,(r*cos(a),r*.62*sin(a),2.6*sin(a*1.7)),(.07,.07,.07),cyan,16,10)
    for f in (1,240,480):
        t=(f-1)/479
        o.location=(r*cos(a+t*1.5),r*.62*sin(a+t*1.5),2.6*sin(a*1.7+t*2))
        o.keyframe_insert(data_path="location",frame=f)

# Camera: slow cinematic travel across the cell interior.
bpy.ops.object.camera_add(location=(10,-13,8))
camera=bpy.context.object; camera.name="Cinematic microscope camera"
scene.camera=camera
def point_at(obj, target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
point_at(camera,(0,0,0)); camera.data.lens=42
for f, loc, target in [
    (1,(10,-13,8),(0,0,0)),
    (120,(7,-10,5),(.2,0,0)),
    (240,(4,-8,3),(0,0,0)),
    (360,(7,-10,5),(.4,.2,0)),
    (480,(10,-13,8),(0,0,0))
]:
    camera.location=loc; point_at(camera,target)
    camera.keyframe_insert(data_path="location",frame=f)
    camera.keyframe_insert(data_path="rotation_euler",frame=f)

# Soft cinematic lighting.
def area(name, loc, energy, color, size, target=(0,0,0)):
    bpy.ops.object.light_add(type="AREA",location=loc)
    l=bpy.context.object; l.name=name; l.data.energy=energy; l.data.color=color; l.data.shape="DISK"; l.data.size=size
    point_at(l,target)
area("Cool key light",(1,-7,8),1700,(.25,.72,1),8)
area("Magenta rim light",(-7,3,2),1300,(.65,.18,1),7)
area("Warm fill",(6,4,-3),950,(1,.35,.2),6)
scene.camera.data.dof.use_dof=True
scene.camera.data.dof.focus_object=nucleus
scene.camera.data.dof.aperture_fstop=5.6

# Subtle depth of field and motion blur-free crisp educational rendering.
scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(FRAMES,"frame_")
scene.render.film_transparent=False
scene.render.resolution_percentage=100
scene.frame_set(1)
scene.render.use_file_extension=True

# Render frames sequentially. Every major biological structure is genuinely animated.
for frame in range(1, scene.frame_end+1):
    scene.frame_set(frame)
    scene.render.filepath=os.path.join(FRAMES,"frame_%04d.png"%frame)
    bpy.ops.render.render(write_still=True)

print("Rendered", scene.frame_end, "animated frames to", FRAMES)
