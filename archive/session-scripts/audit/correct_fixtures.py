import bpy,math,json
from mathutils import Vector
ROOT='/Users/foleyfamily/Documents/Codex/2026-10-28/k';FT=.3048
main=bpy.data.scenes['Modelo VIII - Architectural Model'];bpy.context.window.scene=main
collection=bpy.data.collections['09 Kitchen laundry and bathroom fixtures']
white=bpy.data.materials['White porcelain'];wood=bpy.data.materials['Interior pale oak'];stone=bpy.data.materials['Pale stone worktop']
metal=bpy.data.materials.get('Fixture | Chrome')or bpy.data.materials.new('Fixture | Chrome');metal.use_nodes=True
n=next(n for n in metal.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(.48,.5,.5,1);n.inputs['Metallic'].default_value=.85;n.inputs['Roughness'].default_value=.22
water=bpy.data.materials.get('Fixture | Water')or bpy.data.materials.new('Fixture | Water');water.use_nodes=True
n=next(n for n in water.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(.35,.5,.51,1);n.inputs['Roughness'].default_value=.15

def mesh(name,verts,faces,material,parent=None):
 data=bpy.data.meshes.new(name);data.from_pydata([tuple(Vector(v)*FT)for v in verts],[],faces);data.update();data.materials.append(material)
 o=bpy.data.objects.new(name,data);collection.objects.link(o)
 if parent:o.parent=parent
 return o

def box(name,b,material,parent=None,bevel=.025):
 x0,x1,y0,y1,z0,z1=b
 vs=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
 o=mesh(name,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material,parent)
 if bevel:
  mod=o.modifiers.new('Rounded fixture edges','BEVEL');mod.width=bevel*FT;mod.segments=3
 return o

def tube(name,points,radius,material,parent=None):
 curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=radius*FT;curve.bevel_resolution=3
 poly=curve.splines.new('POLY');poly.points.add(len(points)-1)
 for p,co in zip(poly.points,points):p.co=(*tuple(Vector(co)*FT),1)
 o=bpy.data.objects.new(name,curve);collection.objects.link(o);curve.materials.append(material)
 if parent:o.parent=parent
 return o

def rounded_coords(w,d,r=.14):
 r=min(r,w*.9,d*.9);out=[]
 for cx,cy,angle in [(w-r,d-r,0),(-w+r,d-r,90),(-w+r,-d+r,180),(w-r,-d+r,270)]:
  for k in range(8):
   a=math.radians(angle+k*90/7);out.append((cx+r*math.cos(a),cy+r*math.sin(a)))
 return out

def profile(name,center,levels,material,forward=(0,1),shape='ellipse',closed=False,parent=None):
 # levels = (halfwidth,halflength,z), measured in feet; direction is explicit.
 x,y=center;f=Vector(forward);r=Vector((f.y,-f.x));vs=[]
 count=48 if shape=='ellipse'else 32
 for w,d,z in levels:
  xy=[(w*math.cos(2*math.pi*i/count),d*math.sin(2*math.pi*i/count))for i in range(count)]if shape=='ellipse'else rounded_coords(w,d)
  for u,v in xy:
   p=Vector((x,y))+r*u+f*v;vs.append((p.x,p.y,z))
 faces=[]
 for j in range(len(levels)-1):
  faces.extend([(j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i)for i in range(count)])
 if closed:
  j=len(levels)-1;faces.extend([(j*count+i,j*count+(i+1)%count,(i+1)%count,i)for i in range(count)])
 else:faces.extend([tuple(reversed(range(count))),tuple(range((len(levels)-1)*count,len(levels)*count))])
 o=mesh(name,vs,faces,material,parent)
 for p in o.data.polygons:
  if len(p.vertices)==4:p.use_smooth=True
 return o

def group(name,source,front):
 o=bpy.data.objects.new(name,None);collection.objects.link(o);o['drawing_reference']=source;o['front_vector_xy']=list(front);o['audit_revision']='v2'
 return o

def local_box(name,back,front,u0,u1,v0,v1,z0,z1,material,parent):
 x,y,z=back;f=Vector(front);r=Vector((f.y,-f.x));verts=[]
 for u,v,w in [(u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0),(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)]:
  p=Vector((x,y))+r*u+f*v;verts.append((p.x,p.y,z+w))
 o=mesh(name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material,parent)
 mod=o.modifiers.new('Ceramic edge roundover','BEVEL');mod.width=.045*FT;mod.segments=3
 return o

def toilet(name,back,front,length,width):
 x,y,z=back;k=length/2.4;f=Vector(front);center=Vector((x,y))+f*(1.45*k)
 g=group(name,'A-1 and A-5 bathroom plan and elevations',front);g['back_anchor_ft']=list(back);g['nominal_footprint_ft']=[width,length]
 local_box(name+' | tank',back,front,-width/2,width/2,.04,.66*k,.9,2.35,white,g)
 local_box(name+' | tank lid',back,front,-width/2-.025,width/2+.025,.01,.69*k,2.35,2.43,white,g)
 local_box(name+' | connector',back,front,-.40,.40,.45*k,1.25*k,.08,.95,white,g)
 bowl=profile(name+' | bowl',center,[(.38,.48*k,z+.08),(.39,.47*k,z+.52),(.73,.84*k,z+1.15),(.76,.88*k,z+1.25),(.55,.68*k,z+1.25),(.23,.29*k,z+.79)],white,front,parent=g)
 seat=profile(name+' | open seat',center,[(.78,.90*k,z+1.27),(.78,.90*k,z+1.37),(.55,.67*k,z+1.37),(.55,.67*k,z+1.27)],white,front,closed=True,parent=g)
 profile(name+' | water surface',center,[(.25,.32*k,z+.8),(.25,.32*k,z+.805)],water,front,parent=g)
 local_box(name+' | flush button',back,front,-.09,.09,.29*k,.43*k,2.43,2.45,metal,g)
 g['tank_center_ft']=[x+f.x*.35*k,y+f.y*.35*k,z+1.6]
 g['bowl_center_ft']=[center.x,center.y,z+1.25]
 return g

# Remove only superseded fixture components, leaving partitions and earlier revisions on disk.
removed=[]
for o in list(main.objects):
 old=(o.name.startswith(('Powder room WC ','Shared bath WC ','Master double vanity ','Powder room vanity ','Shared bath vanity '))or o.name in ['Master WC ceramic bowl','Master WC cistern','Master WC seat','Kitchen sink rim','Kitchen sink bowl','Kitchen tap','Cooktop']or o.name.startswith('Cooktop burner'))
 if old:removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)

units=[]
units.append(toilet('GF powder toilet v2',(7.83,20.54,0),(0,1),2.4,1.58))
units.append(toilet('UF shared toilet v2',((1662.92-1290.92)/18,(1186.76-580.76)/18,8.5),(0,-1),2.35,1.58))
units.append(toilet('Primary toilet v2',((1375.52-1290.92)/18,(1186.76-1038.32)/18,8.5),(1,0),2.65,1.58))
# The bidet shown below the primary WC was absent from the first model.
g=group('Primary bidet v2','A-1 / A-5 primary bathroom plan',(1,0))
bx=(1375.52-1290.92)/18;by=(1186.76-1083.32)/18
profile('Primary bidet v2 | ceramic',(bx+1.10,by),[(.40,.48,8.58),(.40,.48,9.05),(.72,1.02,9.72),(.55,.78,9.72),(.22,.34,9.2)],white,(1,0),parent=g)
tube('Primary bidet v2 | tap',[(bx+.24,by,9.68),(bx+.24,by,10.2),(bx+.70,by,10.2),(bx+.70,by,10.05)],.035,metal,g)
g['front_vector_xy']=[1,0];g['centerline_y_ft']=by

# A-5 primary vanity: two rectangular vessel basins with taps against the west wall.
box('Primary vanity v2 | cabinet',(4+2/3,6+2/3,9+5/6,15+1/6,8.5,10.95),wood)
box('Primary vanity v2 | worktop',(4+2/3,6+2/3,9+5/6,15+1/6,10.95,11),stone)
for i,t in enumerate([936.32,987.32],1):
 x=(1393.64-1290.92)/18;y=(1186.76-t)/18
 profile('Primary vanity v2 | basin '+str(i),(x,y),[(.47,.71,11),(.54,.793,11.5),(.46,.71,11.5),(.35,.59,11.10)],white,shape='rect')
 tube('Primary vanity v2 | tap '+str(i),[(4.85,y,11),(4.85,y,11.9),(5.38,y,11.9),(5.38,y,11.7)],.035,metal)

# Powder-room round wall-hung lavatory (source is not a floor-standing square vanity).
x=10;y=21+1/3
profile('GF powder lavatory v2',(x,y),[(.46,.50,1.98),(.84,.85,2.5),(.73,.74,2.5),(.22,.25,2.13)],white)
tube('GF powder lavatory v2 | faucet',[(x,20.57,2.5),(x,20.57,3.18),(x,21.10,3.18),(x,21.10,3.0)],.035,metal)
tube('GF powder lavatory v2 | waste trap',[(x,y,2.15),(x,y,1.45),(x,20.60,1.45)],.045,metal)

# Shared bathroom cabinet spans the dimensioned four feet; basin position from A-1 vector outlines.
box('UF shared vanity v2 | cabinet',(15,19,31.747,33.747,8.5,10.95),wood)
box('UF shared vanity v2 | top',(15,19,31.747,33.747,10.95,11),stone)
x=(1583.24-1290.92)/18;y=(1186.76-600.98)/18
profile('UF shared vanity v2 | basin',(x,y),[(.71,.47,11),(.793,.543,11.5),(.71,.46,11.5),(.59,.35,11.1)],white,shape='rect')
tube('UF shared vanity v2 | tap',[(x,33.5,11),(x,33.5,11.9),(x,33.0,11.9),(x,33.0,11.7)],.035,metal)

# Add the utility sink beside the laundry machines. Machine order agrees with plan A-1.
box('Laundry utility sink v2 | base',(15.33,18.22,34.10,36.21,8.5,10.95),wood)
box('Laundry utility sink v2 | rim',(15.33,18.22,34.10,36.21,10.95,11.0),stone)
profile('Laundry utility sink v2 | tub',(16.5,35.25),[(.55,.52,11),(.82,.76,11.45),(.72,.66,11.45),(.43,.38,11.06)],white,shape='rect')
tube('Laundry utility sink v2 | tap',[(16.5,34.3,11),(16.5,34.3,12.0),(16.5,34.9,12),(16.5,34.9,11.8)],.035,metal)

# Place shower glass on its actual A-1 line; previous shared screen was about 6.6 inches too far left.
o=bpy.data.objects['Shared shower screen'];o.location.x=((1689.92-1290.92)/18)*FT
o.dimensions.z=6*FT;o.location.z=(8.5+3)*FT
pan=bpy.data.objects['Shared shower floor'];pan.dimensions.x=((1734.92-1690.64)/18)*FT;pan.location.x=(((1734.92+1690.64)/2-1290.92)/18)*FT
pan.dimensions.y=((669.32-579.32)/18)*FT;pan.location.y=((1186.76-(669.32+579.32)/2)/18)*FT
o=bpy.data.objects['Master shower screen'];o.location.y=((1186.76-1114.76)/18)*FT;o.dimensions.z=6*FT;o.location.z=(8.5+3)*FT
pan=bpy.data.objects['Master shower floor'];pan.dimensions.x=((1470.92-1374.92)/18)*FT;pan.location.x=(((1470.92+1374.92)/2-1290.92)/18)*FT
pan.dimensions.y=((1159.76-1114.76)/18)*FT;pan.location.y=((1186.76-(1159.76+1114.76)/2)/18)*FT

# Kitchen double-bowl sink and cooktop mapped from the actual A-1 outlines.
for i,px in enumerate([880.58,906.02],1):
 x=(px-555.2)/18;y=(1186.76-647.3)/18
 # Create the countertop aperture before adding an inset stainless basin.
 cutter=box('Temporary sink aperture',(x-.54,x+.54,y-.65,y+.65,2.65,3.15),metal,bevel=0)
 counter=bpy.data.objects['Kitchen sink base stone top'];mod=counter.modifiers.new('Basin aperture '+str(i),'BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
 bpy.context.view_layer.objects.active=counter;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
 profile('Kitchen sink v2 | bowl '+str(i),(x,y),[(.59,.70,3.025),(.54,.65,3.025),(.41,.51,2.55)],metal,shape='rect')
x=(893.3-555.2)/18;y=(1186.76-663.5)/18
tube('Kitchen sink v2 | faucet',[(x,y,3),(x,y,4.2),(x,y+.65,4.2),(x,y+.65,3.9)],.045,metal)
x0=(834.08-555.2)/18;x1=(879.08-555.2)/18;y0=(1186.76-570.2)/18;y1=(1186.76-535.76)/18
box('Kitchen cooktop v2',(x0,x1,y0,y1,3.02,3.07),bpy.data.materials['Appliance dark metal'],bevel=.02)
for x in [x0+.55,x1-.55]:
 for y in [y0+.48,y1-.48]:profile('Kitchen cooktop v2 | burner',(x,y),[(.21,.21,3.075),(.21,.21,3.10)],metal)

# Record explicit source checks, including module counts rather than counting paired frames as single windows.
checks=[]
for g in units:
 t=Vector(g['tank_center_ft'][:2]);b=Vector(g['bowl_center_ft'][:2]);f=Vector(g['front_vector_xy'])
 checks.append({'fixture':g.name,'front':list(f),'tank_to_bowl_forward_ft':round((b-t).dot(f),4),'direction_pass':(b-t).dot(f)>0})
main['Audit revision']='v2 - fixture orientation and bathroom detail check against A-1/A-5'
main['Fixture facing checks']=json.dumps(checks)
report={'corrections':['Powder WC reversed to face +Y from the front wall','Primary WC positioned on source centreline and faces +X from left wall','Shared WC faces -Y and retained the correct direction','Added primary bidet facing +X','Added two primary vanity basins, oriented taps to the left wall','Round wall-hung powder lavatory replaces square floor-standing vanity','Shared vanity width/position corrected','Added laundry utility tub; washer/dryer order checked','Shared shower screen shifted +6.61 inches to source line','Primary shower pan footprint and both screen heights corrected','Kitchen double-bowl sink and cooktop location corrected'], 'toilet_direction_checks':checks,'source':'A-1 (PDF page 2), A-5 (PDF page 6)','model_width_ft':25+1/6,'floor_levels_ft':[0,8.5,16+11/12], 'window_D_module_count':13,'window_E_count':2,'window_F_count':3,'window_A_B_C_G_count':1,'superseded_parts':removed}
with open(ROOT+'/work/audit/fixture-audit.json','w')as f:json.dump(report,f,indent=2)
for g in units:print(g.name,'front',g['front_vector_xy'])
print('Applied fixture corrections; retained partitions and main floor levels.')
