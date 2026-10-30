import bpy,math,json
from mathutils import Vector
scene=bpy.data.scenes['Modelo VIII - Architectural Model'];bpy.context.window.scene=scene
OUT='/Users/foleyfamily/Documents/Codex/2026-10-28/k/outputs'
FT=.3048
if STAGE=='exterior':
 scene.camera=bpy.data.objects['Camera - Front perspective']
 scene.render.filepath=OUT+'/house-exterior-v2.png'
 bpy.ops.render.render(write_still=True)
 print('Exterior render saved')

if STAGE in ['ground','upper']:
 # Temporary presentation copies, clipped at about sill height for readable interior plans.
 # Original model objects are never cut or modified.
 floor=0 if STAGE=='ground'else 8.5
 cutZ=(floor+3.3)*FT
 originals=[];copies=[]
 temp=bpy.data.collections.new('Temporary floor-plan rendering');scene.collection.children.link(temp)
 for o in list(scene.objects):
  if o.type not in {'MESH','CURVE'}:continue
  originals.append((o,o.hide_render));o.hide_render=True
  bounds=[o.matrix_world@Vector(v)for v in o.bound_box]
  low=min(v.z for v in bounds);high=max(v.z for v in bounds)
  if low>cutZ or (high<(floor-.6)*FT and not (STAGE=='upper' and o.name.startswith('Stair'))):continue
  cp=o.copy();cp.data=o.data.copy();temp.objects.link(cp);cp.hide_render=False
  copies.append(cp)
  if high>cutZ and cp.type=='MESH':
   import bmesh
   bm=bmesh.new();bm.from_mesh(cp.data)
   # Cut in local coordinates using world-space z plane transformed to local space.
   plane=cp.matrix_world.inverted()@Vector((0,0,cutZ))
   normal=cp.matrix_world.to_3x3().transposed()@Vector((0,0,1))
   r=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=plane,plane_no=normal,clear_outer=True,clear_inner=False,dist=.00001)
   edges=[e for e in r['geom_cut']if isinstance(e,bmesh.types.BMEdge)]
   if edges:
    try:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    except Exception:pass
   bm.to_mesh(cp.data);bm.free()
 # Small labels sit on the floor and face up.
 labels=([('CARPORT',14,10),('LIVING',5.5,27),('DINING',5.5,42),('FAMILY',18.5,43),('KITCHEN',19,32),('PORCH',2,18),('WC',8.8,23)]if STAGE=='ground'else [('MASTER',18.4,7),('BATH',7.5,7),('W.I.C.',19,17.3),('BEDROOM 3',5.5,27),('BEDROOM 2',5.5,45),('BEDROOM 1',18.5,45),('LAUNDRY',20,37.4),('BATH',20,30.7),('HALL',13.1,30)])
 ink=bpy.data.materials.get('Dark bronze aluminum')
 for label,x,y in labels:
  data=bpy.data.curves.new('Plan label','FONT');data.body=label;data.align_x='CENTER';data.size=.45*FT
  ob=bpy.data.objects.new('Plan label '+label,data);temp.objects.link(ob);ob.location=(x*FT,y*FT,(floor+.08)*FT);data.materials.append(ink)
 scene.camera=bpy.data.objects['Camera - Ground floor plan'if STAGE=='ground'else'Camera - Upper floor plan']
 # Tall page aspect fits the 25 ft x 53 ft footprint.
 old=(scene.render.resolution_x,scene.render.resolution_y)
 scene.render.resolution_x=950;scene.render.resolution_y=1500
 scene.camera.data.ortho_scale=60*FT
 scene.render.filepath=OUT+'/house-'+STAGE+'-floor-v2.png'
 try:bpy.ops.render.render(write_still=True)
 finally:
  for ob,h in originals:ob.hide_render=h
  # Retain cutaway geometry in its own scene for easy user review.
  title='Review - Ground floor' if STAGE=='ground' else 'Review - Upper floor'
  previous=bpy.data.scenes.get(title)
  if previous:bpy.data.scenes.remove(previous)
  review=bpy.data.scenes.new(title)
  scene.collection.children.unlink(temp)
  temp.name=title+' geometry'
  review.collection.children.link(temp)
  for ob in scene.objects:
   if ob.type=='LIGHT' or ob==scene.camera:review.collection.objects.link(ob)
  review.camera=scene.camera;review.world=scene.world
  review.render.engine=scene.render.engine
  if hasattr(review,'cycles'):
   review.cycles.samples=32;review.cycles.use_denoising=True
  review.view_settings.view_transform=scene.view_settings.view_transform
  review.render.resolution_x=950;review.render.resolution_y=1500
  review.render.resolution_percentage=100
  review.unit_settings.system='IMPERIAL';review.unit_settings.scale_length=1
  review['Purpose']='Cutaway review view. Edit the main architectural scene for full-height components.'
  scene.render.resolution_x,scene.render.resolution_y=old
  scene.camera=bpy.data.objects['Camera - Front perspective']
 print(STAGE,'floor plan render saved')

if STAGE=='validate':
 import bmesh,os
 report={'objects':len(scene.objects),'meshes':0,'nonmanifold':[],'levels_ft':{k:scene[k]for k in ['First floor elevation ft','Second floor elevation ft','Roof elevation ft']},'floor_slabs':{}}
 for o in scene.objects:
  if o.type!='MESH':continue
  report['meshes']+=1
  if any(s in o.name for s in ['slab','Roof finish']):
   bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
   volume=bm.calc_volume(signed=True)*o.scale.x*o.scale.y*o.scale.z
   report['floor_slabs'][o.name]={'volume_m3':volume,'vertices':len(bm.verts),'manifold':all(e.is_manifold for e in bm.edges)}
   if not all(e.is_manifold for e in bm.edges):report['nonmanifold'].append(o.name)
   bm.free()
 report['opening_assemblies']=scene.get('opening_count',0)
 for file in ['house-exterior.png','house-ground-floor.png','house-upper-floor.png']:
  report[file]=os.path.getsize(OUT+'/'+file)if os.path.exists(OUT+'/'+file)else None
 with open('/Users/foleyfamily/Documents/Codex/2026-10-28/k/work/house/model-checks.json','w')as f:json.dump(report,f,indent=2)
 scene.camera=bpy.data.objects['Camera - Front perspective']
 bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Modelo-VIII-first-house.blend')
 print(json.dumps(report,indent=2))
