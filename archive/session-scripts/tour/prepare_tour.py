import bpy,math,json
from mathutils import Vector
FT=.3048
ROOT='/Users/foleyfamily/Documents/Codex/2026-10-28/k'
base=bpy.data.scenes['Modelo VIII - Architectural Model']
name='Marketing Walkthrough'
if bpy.data.scenes.get(name):raise RuntimeError('Tour scene already exists')
s=bpy.data.scenes.new(name);bpy.context.window.scene=s
# Geometry remains shared and untouched. Staging and animation belong to the tour only.
for c in base.collection.children:s.collection.children.link(c)
for o in base.collection.objects:s.collection.objects.link(o)
s.world=base.world
s.unit_settings.system=base.unit_settings.system;s.unit_settings.scale_length=1
staging=bpy.data.collections.new('Tour only - virtual staging and lighting');s.collection.children.link(staging)

def material(name,col,rough=.6,metal=0):
 m=bpy.data.materials.new('Tour | '+name);m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 n.inputs['Base Color'].default_value=(*col,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 m.diffuse_color=(*col,1);return m
ivory=material('Ivory upholstery',(.68,.64,.55),.95)
linen=material('White linen',(.85,.84,.79),.96)
sage=material('Sage accent',(.22,.32,.27),.9)
oak=material('Natural oak',(.34,.21,.105),.55)
charcoal=material('Charcoal metal',(.045,.05,.048),.4,.4)
rug=material('Warm woven rug',(.43,.38,.30),1)
leaf=material('Foliage',(.08,.19,.09),.8)
pot=material('Clay planter',(.38,.25,.17),.9)

def cube(name,center,size,mat,rounding=.04):
 x,y,z=center;dx,dy,dz=size
 verts=[((x+u*dx/2)*FT,(y+v*dy/2)*FT,(z+w*dz/2)*FT)for u,v,w in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();mesh.materials.append(mat)
 o=bpy.data.objects.new('Tour | '+name,mesh);staging.objects.link(o)
 if rounding:
  mod=o.modifiers.new('Soft edges','BEVEL');mod.width=rounding*FT;mod.segments=3
 return o

def uvball(name,center,size,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=Vector(center)*FT)
 o=bpy.context.object;o.name='Tour | '+name
 for c in list(o.users_collection):c.objects.unlink(o)
 staging.objects.link(o);o.scale=Vector(size)*FT;o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 return o

def bed(name,x,y,z,width=5.2):
 cube(name+' rug',(x,y,z+.045),(width+2.1,8.3,.07),rug,.02)
 cube(name+' base',(x,y,z+.6),(width,6.6,1),oak,.09)
 cube(name+' mattress',(x,y,z+1.3),(width+.05,6.55,.55),linen,.15)
 cube(name+' headboard',(x,y+3.25,z+2.05),(width+.25,.22,3.7),oak,.06)
 cube(name+' throw',(x,y-1.7,z+1.62),(width+.09,2.3,.12),sage,.045)
 for dx in [-width/4,width/4]:cube(name+' pillow',(x+dx,y+2.2,z+1.78),(width/2-.18,1.5,.35),linen,.12)
 for dx in [-width/2-.85,width/2+.85]:
  cube(name+' side table',(x+dx,y+2.2,z+1),(1.25,1.3,1.8),oak,.035)

def sofa(name,x,y,z,alongY=True):
 if alongY:
  cube(name+' plinth',(x,y,z+.45),(2.7,6.6,.5),oak)
  cube(name+' seat',(x+.15,y,z+1),(2.7,6.5,.65),ivory,.13)
  cube(name+' back',(x-1.05,y,z+1.9),(.5,6.5,2),ivory,.12)
  for dy in [-3.05,3.05]:cube(name+' arm',(x,y+dy,z+1.5),(2.9,.4,1.4),ivory,.12)
  for dy in [-1.8,1.8]:cube(name+' cushion',(x-.7,y+dy,z+2.0),(.32,1.4,1.2),sage,.12)
 else:
  cube(name+' base',(x,y,z+.65),(6.4,2.8,1),ivory,.13)
  cube(name+' back',(x,y+1.1,z+1.8),(6.4,.45,2.2),ivory,.12)
  for dx in [-3,3]:cube(name+' arm',(x+dx,y,z+1.4),(.4,2.8,1.5),ivory,.12)

def plant(x,y,z,scale=1):
 cube('Planter',(x,y,z+.55*scale),(.9*scale,.9*scale,1.1*scale),pot,.08)
 for dx,dy,dz in [(-.3,0,1.9),(.25,.2,2.2),(0,-.3,2.6),(.2,0,3)]:uvball('Plant leaves',(x+dx*scale,y+dy*scale,z+dz*scale),(.5*scale,.3*scale,.75*scale),leaf)

# Subtle virtual furniture for scale; not supplied architectural specifications.
sofa('Living sofa',2.6,31.5,0)
cube('Living rug',(7,31.5,.05),(6,8,.08),rug)
cube('Living coffee table',(7,31.5,1.2),(2.5,3.5,.2),oak)
for x in [6,8]:
 for y in [30.2,32.8]:cube('Table leg',(x,y,.65),(.12,.12,1.1),charcoal,.02)
plant(2,38,0,.8)
cube('Dining table',(6,44.2,2.5),(3.7,6,.22),oak,.1)
for x in [4.7,7.3]:
 for y in [42,46.4]:cube('Dining table leg',(x,y,1.25),(.2,.2,2.5),charcoal,.02)
for x in [3.2,8.8]:
 for y in [42.3,44.2,46.1]:
  cube('Dining chair seat',(x,y,1.4),(1.45,1.45,.16),ivory,.08)
  cube('Dining chair back',(x+(-.62 if x<6 else .62),y,2),(.15,1.45,1.8),oak,.05)
  for dx in [-.55,.55]:
   for dy in [-.55,.55]:cube('Chair leg',(x+dx,y+dy,.65),(.08,.08,1.3),oak,.01)
sofa('Family sofa',19,48,0,False)
cube('Family rug',(19,44.5,.05),(6,5,.08),rug)
cube('Family coffee table',(19,44.5,1.1),(3,1.8,.2),oak)
plant(23.5,49.5,0,.8)
bed('Bedroom 1',20,47,8.5)
bed('Bedroom 2',5.6,47,8.5)
bed('Bedroom 3',5.5,27.4,8.5)
bed('Master suite',20,8.0,8.5,6.1)
plant(11.7,3.5,8.5,.65)

# Broad fill lights keep the interior legible with the roof in place.
for label,x,y,z,power in [('Living',6,31,7.5,170),('Dining',6,44,7.5,160),('Family',19,44,7.5,140),('Kitchen',18,34,7.5,180),('Powder',8.5,22.5,7.5,45),('Stair lower',20,24,7.4,70),('Stair upper',20,24,16,100),('Upper hall',13,32,16,100),('Laundry',20,36.5,16,60),('Shared bath',20,31,16,60),('Bedroom 1',19,47,16,140),('Bedroom 2',6,47,16,140),('Bedroom 3',6,28,16,140),('Master',18,8,16,180),('Master bath',7.5,8.5,16,80)]:
 d=bpy.data.lights.new('Tour fill | '+label,'AREA');d.energy=power;d.shape='DISK';d.size=1.7;d.color=(1,.91,.79)
 o=bpy.data.objects.new(d.name,d);staging.objects.link(o);o.location=Vector((x,y,z))*FT
 # Omnidirectional low fill also lights ceiling and upper wall surfaces.
 d=bpy.data.lights.new('Tour ambient | '+label,'POINT');d.energy=power*.12;d.shadow_soft_size=1.0;d.color=(1,.95,.87)
 o=bpy.data.objects.new(d.name,d);staging.objects.link(o);o.location=Vector((x,y,z-2))*FT

# Each shot has a gentle positional move and a controlled gaze, with cuts between rooms.
shots=[
 ('Exterior arrival',6,[(-37,-59,26),(-27,-43,18)],[(12.6,22,8),(12.6,20,8)],38),
 ('Living room',5,[(7.8,24,5.3),(8.8,29,5.3)],[(7.5,36,3.8),(15,37.5,4)],22),
 ('Kitchen',5,[(11.5,30.8,5.3),(11.5,35,5.3)],[(20,34,3.6),(20,36.5,3.6)],22),
 ('Dining and family spaces',4,[(11.7,39,5.3),(12.5,41,5.3)],[(7,45,3.4),(17.5,46,3.4)],22),
 ('Powder room',2,[(9.8,24.2,5.2),(9.4,24,5.2)],[(7.8,22,2.8),(8,21.8,2.8)],18),
 ('Staircase',4,[(15.2,26.7,5.6),(22.3,26.7,9.4),(22.3,23.1,9.5),(14.1,23.1,13.8)],[(22.5,26.7,6),(22.3,22.6,9.5),(15,23.1,12),(13,31,13.8)],22),
 ('Upstairs laundry',3,[(15.4,37.5,13.8),(16.2,37.5,13.8)],[(21,35,11.3),(22,35.5,11.3)],20),
 ('Shared bathroom',3,[(15.5,29.5,13.6),(16,29.5,13.6)],[(21.7,31,11.2),(22,31.6,11.3)],18),
 ('Bedroom one',3,[(13,44,13.8),(14.3,43.6,13.8)],[(20,47,11.3),(20,47.5,11.3)],22),
 ('Bedroom two',3,[(9.8,41.5,13.8),(9.5,42.5,13.8)],[(5.2,47,11.3),(5,47.2,11.3)],22),
 ('Bedroom three',3,[(9.8,31.3,13.8),(9.7,30.1,13.8)],[(5.5,26.8,11.3),(5,26.4,11.3)],22),
 ('Primary suite',5,[(12.3,13.4,13.8),(12.5,9.8,13.8)],[(20,8,11.3),(20,6.8,11.3)],22),
 ('Primary bathroom',3,[(9.3,12.2,13.7),(9.1,9,13.7)],[(5.7,11.5,11.5),(6.5,6,11)],18),
 ('Rear elevation',5,[(46,91,26),(8,93,23)],[(12.6,29,8),(12.6,30,8)],38),
 ('Welcome home',5,[(-28,-44,18),(-15,-45,15)],[(12.6,21,8),(12.6,20,8)],38),
]
fps=12;start=1;manifest=[]
d=bpy.data.cameras.new('Tour camera');cam=bpy.data.objects.new('Tour camera',d);staging.objects.link(cam);s.camera=cam
d.clip_start=.025;d.clip_end=1000
for title,seconds,points,targets,lens in shots:
 frames=round(seconds*fps);end=start+frames-1
 manifest.append({'title':title,'start_frame':start,'end_frame':end,'duration':seconds,'start_seconds':(start-1)/fps})
 marker=s.timeline_markers.new(title,frame=start);marker.camera=cam
 for j in range(frames):
  t=j/(frames-1);u=t*(len(points)-1);i=min(len(points)-2,int(u));v=u-i;v=v*v*(3-2*v)
  p=Vector(points[i]).lerp(Vector(points[i+1]),v);target=Vector(targets[i]).lerp(Vector(targets[i+1]),v)
  cam.location=p*FT;cam.rotation_euler=(target-p).to_track_quat('-Z','Y').to_euler();d.lens=lens
  f=start+j;cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);d.keyframe_insert(data_path='lens',frame=f)
 start=end+1
s.frame_start=1;s.frame_end=start-1;s.render.fps=fps
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
try:s.render.engine='BLENDER_EEVEE'
except TypeError as e:print(e)
if hasattr(s,'eevee'):
 s.eevee.taa_render_samples=24
 s.eevee.use_raytracing=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
s.view_settings.view_transform='AgX';s.view_settings.exposure=.3
s.render.film_transparent=False
s['Tour staging']='Furniture, lighting and decor are virtual staging; finishes and fixture details are provisional.'
s['Tour duration seconds']=(s.frame_end-s.frame_start+1)/fps
s.frame_set(1)
with open(ROOT+'/work/tour/shots.json','w')as f:json.dump({'fps':fps,'frames':s.frame_end,'shots':manifest},f,indent=2)
text=bpy.data.texts.new('MARKETING TOUR NOTES');text.write('Camera tour with virtual staging. Provisional architectural visualization; refer to model-notes.md for source assumptions. Output target: 1280x720, 24 fps after motion interpolation. No recorded narration or music. The original architectural model is unchanged.\n')
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/outputs/Modelo-VIII-marketing-tour.blend')
print('Prepared',len(shots),'shots;',s.frame_end,'frames;',s['Tour duration seconds'],'seconds')
