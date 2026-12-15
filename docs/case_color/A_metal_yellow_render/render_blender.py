import bpy, math, sys, numpy as np
from mathutils import Matrix, Vector
D='/tmp/rnd/'; OUT='/mnt/project-files/v1.8/render_A/'
import os; os.makedirs(OUT, exist_ok=True)
SCREEN='/mnt/project-files/v1.5/preview_v1.5_L2_2026-12-07.png'
M=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))   # model (x,y,z) -> blender (-x, z, y)
S=0.001  # mm -> m

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SAMPLES','96'))
    sc.cycles.use_denoising=True
    sc.render.resolution_x=1600; sc.render.resolution_y=1100
    sc.view_settings.exposure=0.0
    sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    return sc

def mat_metal():
    m=bpy.data.materials.new('stainless'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(0.80,0.80,0.82,1); b.inputs['Metallic'].default_value=1.0; b.inputs['Roughness'].default_value=0.10
    try: b.inputs['Anisotropic'].default_value=0.3
    except: pass
    return m
def mat_plastic(name,col,rough):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    try: b.inputs['Specular IOR Level'].default_value=0.3
    except: pass
    return m
def mat_screen():
    m=bpy.data.materials.new('screen'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(SCREEN)
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1.0
    mx.inputs[7].default_value=(0.80,0.80,0.78,1)
    nt.links.new(t.outputs['Color'], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value=0.6
    return m

def load(name, mat, extra=None):
    bpy.ops.wm.stl_import(filepath=D+name+'.stl')
    o=bpy.context.selected_objects[0]
    o.data.transform(Matrix.Scale(S,4)); o.data.transform(M)
    if extra is not None: o.data.transform(extra)
    o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth=False
    return o

def screen_plane(mat, extra=None):
    # active area 163.2 x 97.92 at model z=2.05, centre (0,0); border (inactive) 170.2 x 111.2 behind
    objs=[]
    for (w,h,cy,z,mm,uv) in [(163.2,97.92,0.0,2.05,mat,True),(170.2,111.2,-3.14,2.15,bord,False)]:
        bpy.ops.mesh.primitive_plane_add(size=1)
        o=bpy.context.active_object
        o.data.transform(Matrix.Diagonal((w*S,h*S,1,1)))
        # plane in XY facing +Z (model): model front faces -z, so flip
        o.data.transform(Matrix.Rotation(math.pi,4,'Y'))   # now normal -Z, x mirrored -> image mirrored; fix by uv below
        o.data.transform(Matrix.Translation((0,cy*S,z*S)))
        o.data.transform(M)
        if extra is not None: o.data.transform(extra)
        o.data.materials.append(mm); objs.append(o)
    return objs

def world():
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree
    bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ')
    cr=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],cr.inputs[0])
    cr.color_ramp.elements[0].position=0.45; cr.color_ramp.elements[0].color=(0.22,0.22,0.23,1)
    cr.color_ramp.elements[1].position=0.75; cr.color_ramp.elements[1].color=(0.95,0.95,0.97,1)
    nt.links.new(cr.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=0.35

def light(loc, size, energy, target=(0,0,0.06)):
    bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.active_object
    l.data.size=size; l.data.energy=energy*float(os.environ.get('LS','0.04'))
    d=Vector(target)-Vector(loc); l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()

def floor(z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0,0,z)); o=bpy.context.active_object
    o.data.materials.append(mat_plastic('floor',(0.55,0.54,0.52),0.6)); return o

def cam(loc, target, lens=55):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.active_object
    d=Vector(target)-Vector(loc); c.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    bpy.context.scene.camera=c

def build(stand, extra=None):
    global bord
    metal=mat_metal(); yel=mat_plastic('matte_yellow',(0.85,0.58,0.0),0.72)
    bord=mat_plastic('epd_border',(0.80,0.80,0.77),0.5)
    blk=mat_plastic('button',(0.03,0.03,0.03),0.3)
    objs=[load('front',metal,extra),load('plate',metal,extra),load('pod',yel,extra),load('lid',yel,extra),
          load(stand,yel,extra),load('btn',blk,extra)]
    objs+=screen_plane(mat_screen(),extra)
    return objs

def render(name):
    bpy.context.scene.render.filepath=OUT+name; bpy.ops.render.render(write_still=True)

job=sys.argv[sys.argv.index('--')+1]
reset(); world()
if job=='front':
    build('stand_c')
    floor(-0.0637-0.002) if False else None
    light((-0.35,-0.45,0.45),0.6,120); light((0.45,-0.35,0.15),0.5,60); light((0,0.4,0.5),0.8,80)
    cam((-0.26,-0.42,0.12),(0,0.01,-0.004),lens=50); render('A_front_3q.png')
elif job=='front_straight':
    build('stand_c')
    light((-0.3,-0.5,0.4),0.7,120); light((0.4,-0.4,0.0),0.5,50)
    cam((0,-0.55,0.0),(0,0,-0.004),lens=80); render('A_front.png')
elif job=='back':
    build('stand_c')
    light((0.35,0.45,0.45),0.6,120); light((-0.45,0.35,0.15),0.5,60); light((0,-0.4,0.5),0.8,60)
    cam((0.30,0.42,0.16),(0,0.015,-0.004),lens=50); render('A_back_3q.png')
elif job=='desk':
    # tilt so front bottom edge and stand foot both touch the floor
    import bmesh
    def verts(fn):
        bpy.ops.wm.stl_import(filepath=D+fn+'.stl'); o=bpy.context.selected_objects[0]
        v=np.array([(M@Vector(p.co*S)) for p in o.data.vertices]); bpy.data.objects.remove(o); return v
    case=np.vstack([verts('front'),verts('plate'),verts('pod')]); st=verts('stand_o')
    best=None
    for th in np.arange(5,40,0.1):
        R=Matrix.Rotation(math.radians(-th),3,'X')
        zc=min((R@Vector(p)).z for p in case[::5]); zs=min((R@Vector(p)).z for p in st[::3])
        if best is None or abs(zc-zs)<best[0]: best=(abs(zc-zs),th,zc)
    th,zc=best[1],best[2]; print('tilt',th)
    T=Matrix.Translation((0,0,-zc))@Matrix.Rotation(math.radians(-th),4,'X')
    build('stand_o',T); floor(0.0)
    light((-0.4,-0.5,0.55),0.7,90); light((0.5,-0.2,0.3),0.5,35); light((0.2,0.5,0.5),0.7,45)
    cam((-0.42,-0.36,0.22),(0,0.02,0.05),lens=50); render('A_desk_front.png')
    cam((0.40,0.38,0.20),(0,0.03,0.05),lens=50); render('A_desk_back.png')
    cam((0.55,0.03,0.07),(0,0.03,0.05),lens=50); render('A_desk_side.png')
