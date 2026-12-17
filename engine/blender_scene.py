import bpy, math, sys, argparse
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
p=argparse.ArgumentParser(); p.add_argument("--output",required=True); p.add_argument("--prompt",default="")
a=p.parse_args(args)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples=8
scene.render.resolution_x=640; scene.render.resolution_y=360; scene.render.resolution_percentage=100
scene.render.fps=12; scene.frame_start=1; scene.frame_end=72
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"; scene.render.ffmpeg.constant_rate_factor="MEDIUM"
scene.world.color=(0.025,0.035,0.06)
def mat(name,color,metal=0,rough=.45):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.metallic=metal; m.roughness=rough; return m
dark=mat("Graphite polymer",(0.035,.055,.08),.55,.28); cyan=mat("Safety cyan",(.02,.55,.68),.45,.25)
orange=mat("Safety orange",(.95,.25,.035),.15,.3); glass=mat("Rotor",(.12,.19,.24),.6,.2)
floor=mat("Workshop floor",(.055,.075,.095),.15,.6); white=mat("Markings",(.65,.8,.84),.1,.4)
def cube(name,loc,scale,material,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
 if bevel:
  mod=o.modifiers.new("Soft machined edges","BEVEL"); mod.width=bevel; mod.segments=3
  o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 return o
def cyl(name,loc,radius,depth,material,vertices=32):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(material); return o
# floor and workbench
cube("Floor",(0,0,-.22),(12,9,.35),floor,.1)
cube("Workbench",(0,0,.05),(5,2.5,.25),dark,.12)
for x in [-2.2,2.2]:
 for y in [-.95,.95]: cube("Workbench leg",(x,y,-.65),(.16,.16,1.25),dark,.03)
# safety cage boundary
for x in [-2.8,2.8]:
 for y in [-1.8,1.8]: cube("Safety cage post",(x,y,1.25),(.07,.07,2.5),cyan,.02)
for z in [.15,2.35]:
 for y in [-1.8,1.8]: cube("Safety cage rail",(0,y,z),(5.6,.06,.06),cyan,.02)
 for x in [-2.8,2.8]: cube("Safety cage rail",(x,0,z),(.06,3.6,.06),cyan,.02)
# quadcopter assembly
drone=bpy.data.objects.new("Civilian quadcopter root",None); scene.collection.objects.link(drone)
def parent(o): o.parent=drone
body=cube("Drone central body",(0,0,0),(.72,.48,.19),dark,.11); parent(body)
top=cube("Top cyan panel",(0,0,.105),(.36,.28,.035),cyan,.04); parent(top)
for x in [-1,1]:
 for y in [-1,1]:
  arm=cube("Drone arm",(x*.48,y*.36,0),(.92,.10,.09),dark,.04); arm.rotation_euler[2]=math.atan2(y*.36,x*.48); parent(arm)
  motor=cyl("Motor",(x*.92,y*.67,.04),.14,.13,orange); parent(motor)
  hub=cyl("Propeller hub",(x*.92,y*.67,.13),.055,.07,glass); parent(hub)
  blade=cube("Propeller blade",(x*.92,y*.67,.18),(.68,.055,.018),glass,.025); parent(blade)
  blade2=cube("Propeller blade",(x*.92,y*.67,.18),(.68,.055,.018),glass,.025); blade2.rotation_euler[2]=math.pi/2; parent(blade2)
# small camera lens
lens=cyl("Front camera lens",(0,-.255,-.035),.095,.07,cyan); lens.rotation_euler[0]=math.pi/2; parent(lens)
# animation: workbench -> safe hover within cage
for frame,z in [(1,.55),(24,.55),(42,1.15),(72,1.15)]:
 drone.location=(0,0,z); drone.keyframe_insert(data_path="location",frame=frame)
for frame,angle in [(1,0),(72,math.tau*8)]:
 drone.rotation_euler[2]=angle; drone.keyframe_insert(data_path="rotation_euler",frame=frame)
for obj in scene.objects:
 if obj.name=="Propeller blade":
  for frame,ang in [(1,0),(72,math.tau*16)]:
   obj.rotation_euler[2]=ang; obj.keyframe_insert(data_path="rotation_euler",frame=frame)
# lights
def area(name,loc,power,size,color,target):
 bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color; l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
area("Key softbox",(1,-3,5),650,5,(.65,.85,1),(0,0,0))
area("Warm rim",(-3,2,3),500,4,(1,.42,.2),(0,0,1))
area("Top fill",(2,3,5),450,3,(.2,.65,1),(0,0,1))
# camera animated dolly
bpy.ops.object.camera_add(location=(4,-6,3.1)); cam=bpy.context.object; scene.camera=cam
for frame,loc,target in [(1,(4,-6,3.1),(0,0,.65)),(24,(3.3,-5,2.5),(0,0,.7)),(48,(2.5,-4.4,2.4),(0,0,1)),(72,(2.1,-4,2.2),(0,0,1.1))]:
 cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler(); cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame)
cam.data.lens=42
scene.view_settings.view_transform="Standard"
scene.render.filepath=a.output
scene.render.image_settings.color_mode="RGB"
# Use linear interpolation for smooth camera and drone moves
for ob in scene.objects:
 if ob.animation_data and ob.animation_data.action:
  for fc in ob.animation_data.action.fcurves:
   for kp in fc.keyframe_points: kp.interpolation="BEZIER"
print("Rendering procedural 3D civilian drone demonstration:",a.prompt,flush=True)
bpy.ops.render.render(animation=True)
