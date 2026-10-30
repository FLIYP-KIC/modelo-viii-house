import bpy, math, json, os
from mathutils import Vector
FT=.3048
OUT='/Users/foleyfamily/Documents/Codex/2026-10-28/k/outputs'
SRC='/Users/foleyfamily/Documents/Resources/Modelo VIII PDF - Santa Isabel.pdf'
SCENE_NAME='Modelo VIII - Architectural Model'
Z2=8.5; ZR=16+11/12

def mat(name,color,rough=.6,metal=0,glass=False):
 m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
 m.use_nodes=True
 n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 n.inputs['Base Color'].default_value=(*color,1)
 n.inputs['Roughness'].default_value=rough
 n.inputs['Metallic'].default_value=metal
 if glass:
  n.inputs['Transmission Weight'].default_value=.82
  n.inputs['IOR'].default_value=1.45
 m.diffuse_color=(*color,1)
 return m

def coll(name):
 global COL
 c=bpy.data.collections.get(name)
 if not c:
  c=bpy.data.collections.new(name);scene.collection.children.link(c)
 COL=c
 return c

def move(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 COL.objects.link(o)
 return o

def box(name,x0,x1,y0,y1,z0,z1,m,bev=0):
 if min(x1-x0,y1-y0,z1-z0)<.0001:return None
 bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)*FT/2,(y0+y1)*FT/2,(z0+z1)*FT/2))
 o=move(bpy.context.object);o.name=name
 o.dimensions=((x1-x0)*FT,(y1-y0)*FT,(z1-z0)*FT)
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if m:o.data.materials.append(m)
 if bev:
  q=o.modifiers.new('Soft construction edges','BEVEL');q.width=bev*FT;q.segments=2
 return o

def cylinder(name,x,y,z,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r*FT,depth=depth*FT,location=(x*FT,y*FT,z*FT))
 o=move(bpy.context.object);o.name=name;o.data.materials.append(m);return o

def prism(name,points,z0,z1,m):
 
 if sum(points[i][0]*points[(i+1)%len(points)][1]-points[(i+1)%len(points)][0]*points[i][1] for i in range(len(points)))<0:points=list(reversed(points))
 n=len(points);vs=[(x*FT,y*FT,z*FT)for z in [z0,z1]for x,y in points]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 o=bpy.data.objects.new(name,me);COL.objects.link(o);o.data.materials.append(m)
 return o

def cut(o,name,rect,z0,z1):
 c=box(name,*rect,z0,z1,None)
 mod=o.modifiers.new(name,'BOOLEAN');mod.operation='DIFFERENCE';mod.object=c
 bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(c,do_unlink=True)

# All plan points use original vector PDF coordinates; 18 points = 1 foot.
def pt(f,x,t):return ((x-(555.2 if f==0 else 1290.92))/18,(1186.76-t)/18)
def pbox(f,name,x0,x1,t0,t1,z0,z1,m,bev=0):
 a=pt(f,x0,t1);b=pt(f,x1,t0);return box(name,a[0],b[0],a[1],b[1],z0,z1,m,bev)

def wall(f,name,x0,x1,t0,t1,openings=(),material=None,zbase=None,ztop=None):
 z=0 if f==0 else Z2
 if zbase is not None:z=zbase
 top=(8 if f==0 else 16.5)if ztop is None else ztop
 # opening=(start,end,sill,height) along PDF major axis
 horizontal=x1-x0>t1-t0
 start,end=(x0,x1)if horizontal else(t0,t1)
 cursor=start
 for a,b,sill,h in sorted(openings):
  if a>cursor:
   coords=(cursor,a,t0,t1)if horizontal else(x0,x1,cursor,a)
   pbox(f,name+' | wall',*coords,z,top,material or WHITE)
  coords=(a,b,t0,t1)if horizontal else(x0,x1,a,b)
  if sill>0:pbox(f,name+' | sill wall',*coords,z,min(z+sill,top),material or WHITE)
  if z+sill+h<top:pbox(f,name+' | lintel',*coords,z+sill+h,top,material or WHITE)
  cursor=max(cursor,b)
 if cursor<end:
  coords=(cursor,end,t0,t1)if horizontal else(x0,x1,cursor,end)
  pbox(f,name+' | wall',*coords,z,top,material or WHITE)

def opening(f,name,x0,x1,t0,t1,sill,height,panes=1,door=False,wood=False,transom=None):
 z=(0 if f==0 else Z2)+sill
 h=x1-x0>=t1-t0
 a,b=pt(f,x0,t1),pt(f,x1,t0)
 u0,u1=(a[0],b[0])if h else(a[1],b[1]);v=(a[1]+b[1])/2 if h else(a[0]+b[0])/2
 def ob(label,uA,uB,zA,zB,material,th=.14):
  return box(name+' | '+label,uA,uB,v-th/2,v+th/2,zA,zB,material,.012)if h else box(name+' | '+label,v-th/2,v+th/2,uA,uB,zA,zB,material,.012)
 frame=.09
 for u in [u0,u1-frame]:ob('jamb',u,u+frame,z,z+height,BRONZE if not wood else WOOD)
 for zz in [z,z+height-frame]:ob('rail',u0,u1,zz,zz+frame,BRONZE if not wood else WOOD)
 for i in range(panes):
  l=u0+(u1-u0)*i/panes;r=u0+(u1-u0)*(i+1)/panes
  if i:ob('mullion',l-frame/2,l+frame/2,z,z+height,BRONZE)
  ob('door leaf'if wood else'glass',l+frame,r-frame,z+frame,z+height-frame,WOOD if wood else GLASS,.10 if wood else .035)
  if door:
   ob('handle',r-.28,r-.22,z+3,z+3.7,BRONZE,.25)
 if transom is not None:ob('fixed-light divider',u0,u1,z+transom,z+transom+.08,BRONZE)
 # Records plan references on all constructed openings.
 scene['opening_count']=scene.get('opening_count',0)+1

scene=bpy.data.scenes.get(SCENE_NAME)
if STAGE=='shell':
 if scene:raise RuntimeError('House scene already exists; inspect before rebuilding.')
 original=bpy.context.scene
 original.name='Original scene - preserved'
 scene=bpy.data.scenes.new(SCENE_NAME);bpy.context.window.scene=scene
 scene.unit_settings.system='IMPERIAL';scene.unit_settings.scale_length=1
 scene['Source PDF']=SRC;scene['Model status']='First architectural model; see model-notes.md'
 scene['Plan scale']='18 PDF points / foot, verified against A-1 width 25 ft 2 in'
 scene['First floor elevation ft']=0;scene['Second floor elevation ft']=Z2;scene['Roof elevation ft']=ZR
else:
 if not scene:raise RuntimeError('Build shell first')
 bpy.context.window.scene=scene
WHITE=mat('Warm white plaster',(.78,.77,.72),.78)
CONCRETE=mat('Concrete',(.43,.44,.42),.85)
TILE=mat('Light limestone floor',(.64,.61,.53),.5)
BRONZE=mat('Dark bronze aluminum',(.075,.066,.05),.3,.65)
GLASS=mat('Clear blue-green architectural glass',(.53,.73,.75),.1,glass=True)
WOOD=mat('Interior pale oak',(.42,.29,.16),.55)
STONE=mat('Facade tile - provisional finish',(.43,.45,.43),.86)
ROOF=mat('Roof waterproofing',(.57,.59,.57),.85)
PORCELAIN=mat('White porcelain',(.88,.88,.84),.24)
COUNTER=mat('Pale stone worktop',(.79,.77,.69),.28)
SOIL=mat('Neutral display ground',(.31,.34,.29),.95)
BLACK=mat('Appliance dark metal',(.04,.045,.05),.3,.5)

if STAGE=='shell':
 coll('01 Ground floor - slab and exterior walls')
 outline=[(0,52.42),(25+1/6,52.42),(25+1/6,0),(4+1/6,0),(4+1/6,19.5),(0,19.5)]
 prism('Ground slab | footprint A-1',outline,-.5,0,CONCRETE)
 prism('Ground floor finish',outline,0,.025,TILE)
 wall(0,'GF left exterior',555.2,564.2,243.2,835.76,[(364.76,454.76,3.5,4.5),(637.76,727.76,3.5,4.5)])
 wall(0,'GF right exterior',999.2,1008.2,243.2,1186.76)
 wall(0,'Rear wall',564.2,999.2,292.76,301.76,[(564.2,756.2,0,8),(765.2,810.08,3.5,4.5),(954.2,999.2,3.5,4.5)])
 wall(0,'Entrance door wall',555.2,639.08,826.76,835.76,[(564.2,630.08,0,8)])
 wall(0,'Carport back wall',639.08,999.2,817.76,826.76,[(765.2,822.2,0,8),(828.08,882.08,0,8),(702.08,738.08,6,2)])
 wall(0,'Porch return',630.08,639.08,826.76,934.76)
 wall(0,'Carport left front pier',630.08,639.08,1096.76,1186.76)
 pbox(0,'Carport left front column',630.08,648.08,1168.76,1186.76,0,8.5,WHITE)
 pbox(0,'Carport right front column',990.08,1008.2,1168.76,1186.76,0,8.5,WHITE)
 pbox(0,'Front carport beam',630.08,1008.2,1180.76,1195.76,8,8.5,WHITE)
 pbox(0,'Rear left nib',756.2,765.2,292.76,360.76,0,8,WHITE)
 pbox(0,'Living room nib',756.2,765.2,622.76,676.76,0,8,WHITE)
 coll('02 Upper floor - slab and exterior walls')
 upper=[(0,52.42),(25+1/6,52.42),(25+1/6,-.5),(4+1/6,-.5),(4+1/6,19.5),(0,19.5)]
 slab=prism('Upper floor slab | 6 in',upper,8,8.5,CONCRETE)
 # Stair opening matches stair enclosure on A-1, shared coordinate system.
 a=pt(1,1554.92,801.32);b=pt(1,1734.92,678.32)
 stairrect=(a[0],b[0],a[1],b[1]);cut(slab,'Stairwell void',stairrect,7.9,8.6)
 floor=prism('Upper floor finish',upper,8.5,8.525,TILE);cut(floor,'Stairwell finish void',stairrect,8.4,8.7)
 wall(1,'UF rear wall',1290.92,1743.92,252.2,261.2,[(1350.92,1440.92,3.5,4.5),(1572.92,1662.92,3.5,4.5)])
 wall(1,'UF left rear side',1290.92,1299.92,243.2,835.76,[(432.2,477.2,3.5,4.5),(781.76,826.76,3.5,4.5)])
 wall(1,'UF right side',1734.92,1743.92,243.2,1186.76,[(396.2,441.2,3.5,4.5),(483.2,519.2,6,2),(606.2,642.2,6,2),(718.76,754.76,3,5),(909.32,954.32,3,5)])
 wall(1,'UF porch bay front',1290.92,1374.92,826.76,835.76,[(1299.92,1358.42,1+1/12,7+1/12)])
 wall(1,'UF bathroom left return',1365.92,1374.92,835.76,1168.76,[(924.32,996.32,6,2),(1018.76,1090.76,6,2)])
 wall(1,'UF bathroom front',1365.92,1476.92,1159.76,1168.76)
 wall(1,'UF bedroom front',1476.92,1743.92,1141.76,1150.76,[(1476.92,1584.92,1+1/12,7)])
 coll('03 Roof - slab parapets and facade')
 roof=prism('Roof slab | 5 in nominal',upper,16.5,ZR,CONCRETE)
 prism('Roof finish | drainage falls simplified',upper,ZR,ZR+.03,ROOF)
 # Low roof parapets follow footprint, tall facade volumes from elevation A-3.
 for i in range(len(upper)):
  (x0,y0),(x1,y1)=upper[i],upper[(i+1)%len(upper)]
  if abs(x0-x1)<.01:box('Roof parapet',x0-.17,x0+.17,min(y0,y1),max(y0,y1),ZR,17+7/12,WHITE)
  else:box('Roof parapet',min(x0,x1),max(x0,x1),y0-.17,y0+.17,ZR,17+7/12,WHITE)
 # Front upper volume and cantilevered framing.
 box('Tall front facade | top 19 ft 6 in',16+1/3,25+1/6,1.95,2.5,10,19.5,STONE)
 box('Facade return right',24+2/3,25+1/6,2.5,7.5,ZR,19.5,STONE)
 box('White frame upper fascia',4+1/6,16+1/3,1.65,2.5,16.5,18,WHITE)
 box('White frame lower fascia',4+1/6,25+1/6,1.65,2.5,8.5,9.6,WHITE)
 box('White frame left return',4+1/6,5.0,1.65,2.5,9.6,16.5,WHITE)
 # Small entry bay cap and carport fascia.
 box('Entry bay roof cap',-.15,4.5,19.25,20.5,17+7/12,18,WHITE)
 # Coping band at front of carport
 box('Carport white fascia',4+1/6,25+1/6,-.5,0,8,9,WHITE)
 scene['opening_count']=0
 print('Shell complete. Plan-derived width:',(25+1/6)*FT,'m. Levels:',Z2*FT,ZR*FT)

if STAGE=='openings':
 coll('04 Ground floor - windows and doors')
 for t0,t1 in [(364.76,454.76),(637.76,727.76)]:opening(0,'GF D paired side window',555.2,564.2,t0,t1,3.5,4.5,panes=2)
 for x0,x1 in [(765.2,810.08),(954.2,999.2)]:opening(0,'GF D rear window',x0,x1,292.76,301.76,3.5,4.5)
 opening(0,'Door 2 | rear four-panel glazing',564.2,756.2,292.76,301.76,0,7+10/12,4,True)
 opening(0,'Door 1 | main entrance',564.2,630.08,826.76,835.76,0,7+10/12,1,True)
 opening(0,'Door 3 | carport entrance',765.2,822.2,817.76,826.76,0,7+10/12,1,True)
 opening(0,'Door 4 | storage sliding',828.08,882.08,817.76,826.76,0,8,1,True,True)
 opening(0,'Window F | powder room',702.08,738.08,817.76,826.76,6,2)
 coll('05 Upper floor - windows and doors')
 for x0,x1 in [(1350.92,1440.92),(1572.92,1662.92)]:opening(1,'UF D paired rear window',x0,x1,252.2,261.2,3.5,4.5,2)
 for t0,t1 in [(432.2,477.2),(781.76,826.76)]:opening(1,'UF D left window',1290.92,1299.92,t0,t1,3.5,4.5)
 opening(1,'UF D right window',1734.92,1743.92,396.2,441.2,3.5,4.5)
 for t0,t1 in [(483.2,519.2),(606.2,642.2)]:opening(1,'UF F service window',1734.92,1743.92,t0,t1,6,2)
 opening(1,'UF G stair fixed light',1734.92,1743.92,718.76,754.76,3,5)
 opening(1,'UF C master side window',1734.92,1743.92,909.32,954.32,3,5)
 for t0,t1 in [(924.32,996.32),(1018.76,1090.76)]:opening(1,'UF E bathroom high window',1365.92,1374.92,t0,t1,6,2)
 opening(1,'UF B entry bay glazing',1299.92,1358.42,826.76,835.76,1+1/12,7+1/12,1,False,False,2+1/12)
 opening(1,'UF A master front glazing',1476.92,1584.92,1141.76,1150.76,1+1/12,7,2,False,False,2)
 print('Exterior openings complete:',scene['opening_count'])

if STAGE=='interior':
 coll('06 Ground floor - interior partitions')
 wall(0,'Powder room left',666.08,675.08,730.76,826.76)
 wall(0,'Powder room rear',675.08,765.2,730.76,736.76,[(724.7,765.2,0,8)])
 wall(0,'Powder room right',756.2,765.2,777.26,826.76)
 wall(0,'Kitchen sink low return',819.08,828.08,630.32,676.76)
 wall(0,'Kitchen stair wall',819.08,999.2,667.76,676.76)
 wall(0,'Under-stair closet rear',828.08,961.64,735.2,741.2,ztop=3.6)
 wall(0,'Under-stair closet side',961.64,967.64,741.2,799.76,ztop=5)
 wall(0,'Under-stair closet left',822.08,828.08,741.2,826.76,ztop=6.8)
 opening(0,'Door 7 | powder room',724.7,765.2,730.76,736.76,0,7+10/12,door=True,wood=True)
 coll('07 Upper floor - interior partitions')
 wall(1,'Bedroom central partition',1491.92,1500.92,261.2,483.2,[(435.2,483.2,0,8)])
 # Bedroom 1 / wardrobe / laundry stack
 wall(1,'Bedroom 1 closet back',1554.92,1734.92,441.2,447.2,[(1554.92,1734.92,0,8)])
 wall(1,'Bedroom 1 closet left',1548.92,1554.92,441.2,477.2)
 wall(1,'Laundry rear',1548.92,1734.92,477.2,483.2)
 wall(1,'Bedroom 2 closet back',1299.92,1443.92,477.2,483.2,[(1353.92,1401.92,0,8)])
 wall(1,'Bedroom 2 closet right',1401.92,1407.92,483.2,586.76)
 wall(1,'Linen cabinet right',1437.92,1443.92,483.2,586.76,[(483.2,586.76,0,8)])
 wall(1,'Bedroom 3 rear wall',1299.92,1443.92,586.76,592.76)
 wall(1,'Bedroom 3 hall wall',1491.92,1500.92,586.76,904.76,[(586.76,634.76,0,8),(856.76,904.76,0,8)])
 wall(1,'Bedroom 3 wardrobe back',1365.92,1455.92,799.76,805.76)
 wall(1,'Bedroom 3 wardrobe left',1365.92,1374.92,799.76,913.76)
 wall(1,'Master bedroom north partition',1374.92,1734.92,904.76,913.76,[(1500.92,1548.92,0,8),(1560.92,1608.92,0,8)])
 wall(1,'Master closet left partition',1554.92,1560.92,810.32,913.76)
 wall(1,'Master closet rear partition',1554.92,1734.92,801.32,810.32,[(1560.92,1617.92,0,8)])
 wall(1,'Laundry and bath corridor wall',1554.92,1560.92,483.2,669.32,[(483.2,531.2,0,8),(621.32,669.32,0,8)])
 wall(1,'Laundry bathroom partition',1560.92,1734.92,573.32,579.32)
 wall(1,'Bathroom stair wall',1554.92,1734.92,669.32,678.32)
 wall(1,'Bathroom toilet partition',1632.92,1638.92,579.32,621.32)
 wall(1,'Master bathroom partition',1470.92,1476.92,913.76,1168.76,[(913.76,961.76,0,8)])
 wall(1,'Master WC privacy wall',1464.92,1470.92,961.76,1114.76,[(1009.76,1050.26,0,8)])
 wall(1,'Master bathroom WC wall',1374.92,1470.92,1009.76,1015.76)
 wall(1,'Master shower glass base',1374.92,1470.92,1114.76,1117.76,ztop=8.65,zbase=8.5)
 for name,x0,x1,t0,t1 in [('Bedroom 1',1491.92,1500.92,435.2,483.2),('Bedroom 2 closet',1353.92,1401.92,477.2,483.2),('Bedroom 3',1491.92,1500.92,586.76,634.76),('Bedroom 3 wardrobe',1491.92,1500.92,856.76,904.76),('Master bedroom',1500.92,1548.92,904.76,913.76),('Master wardrobe',1560.92,1608.92,904.76,913.76),('Laundry',1554.92,1560.92,483.2,531.2),('Shared bath',1554.92,1560.92,621.32,669.32),('Master bath',1470.92,1476.92,913.76,961.76)]:
  opening(1,'Interior door | '+name,x0,x1,t0,t1,0,7+10/12,door=True,wood=True)
 opening(1,'Closet 8 | bedroom 1',1554.92,1734.92,441.2,447.2,0,7+10/12,4,True)
 opening(1,'Closet 9 | linen',1437.92,1443.92,483.2,586.76,0,7+10/12,2,True)
 coll('08 Stairs and guardrails')
 # 15 equal risers from A-7; 11 inch treads; turn landing at right wall.
 xL=14+2/3;xLand=21+1/12;xR=24+2/3
 yRear=(1186.76-676.76)/18;yFront=(1186.76-799.76)/18
 rise=8.5/15;tread=11/12;flight=3.25
 for i in range(7):
  x=xL+i*tread
  box('Stair lower flight tread '+str(i+1),x,x+tread,yRear-flight,yRear,0,(i+1)*rise,TILE,.015)
 box('Stair turn landing',xLand,xR,yFront,yRear,0,7*rise,TILE,.015)
 for i in range(8):
  x=xLand-(i+1)*tread
  # upper flight solid sloping approximation under treads; excludes GF cupboard volume
  box('Stair upper flight tread '+str(i+8),x,x+tread,yFront,yFront+flight,max(7*rise,(i+7)*rise-.5),(i+8)*rise,TILE,.012)
 # Side guard along hall on upper level, with opening at stair arrival.
 for i in range(10):
  y=yFront+flight+(yRear-yFront-flight)*i/9
  cylinder('Stair guard baluster',xL-.05,y,10,.025,3,BRONZE)
 box('Stair guard top rail',xL-.10,xL,yFront+flight,yRear,11.45,11.53,BRONZE)
 print('Interior partitions and 15-riser stair complete')

if STAGE=='fixtures':
 coll('09 Kitchen laundry and bathroom fixtures')
 # Kitchen exact L-shaped placement from A-1; cabinet internals schematic.
 for name,x0,x1,t0,t1 in [('Kitchen sink base',825.08,999.2,630.32,667.76),('Kitchen right base',961.64,999.2,511.76,630.32),('Kitchen island',810.08,903.08,511.76,571.76)]:
  pbox(0,name,x0,x1,t0,t1,0,2.85,WOOD,.025)
  pbox(0,name+' stone top',x0-1,x1+1,t0-1,t1+1,2.85,3,COUNTER,.025)
 pbox(0,'Fridge',961.64,997.2,492,531,0,6.5,BLACK,.05)
 pbox(0,'Cooktop',825,878,528,559,3,3.06,BLACK)
 for x in [835,865]:
  for t in [537,552]:
   a=pt(0,x,t);cylinder('Cooktop burner',*a,3.09,.18,.03,BRONZE)
 a=pt(0,897,649);box('Kitchen sink rim',a[0]-1.4,a[0]+1.4,a[1]-.75,a[1]+.75,2.99,3.04,BRONZE,.03)
 box('Kitchen sink bowl',a[0]-1.2,a[0]+1.2,a[1]-.6,a[1]+.6,3.04,3.07,CONCRETE,.06)
 cylinder('Kitchen tap',a[0],a[1]+.65,3.45,.045,.85,BRONZE)
 def toilet(f,x,t,name):
  x,y=pt(f,x,t);z=0 if f==0 else 8.5
  o=box(name+' ceramic bowl',x-.62,x+.62,y-.95,y+.8,z,z+1.25,PORCELAIN,.16)
  box(name+' cistern',x-.67,x+.67,y+.45,y+.85,z+.9,z+2.2,PORCELAIN,.1)
  cylinder(name+' seat',x,y-.13,z+1.32,.53,.09,PORCELAIN)
 def vanity(f,x0,x1,t0,t1,name):
  z=0 if f==0 else 8.5
  pbox(f,name+' cabinet',x0,x1,t0,t1,z,z+2.75,WOOD,.02)
  pbox(f,name+' top',x0,x1,t0,t1,z+2.75,z+2.9,COUNTER,.03)
  x,y=pt(f,(x0+x1)/2,(t0+t1)/2)
  box(name+' basin',x-.55,x+.55,y-.5,y+.5,z+2.9,z+3.03,PORCELAIN,.09)
  cylinder(name+' tap',x,y+.45,z+3.2,.035,.5,BRONZE)
 toilet(0,697,783,'Powder room WC');vanity(0,720,751,785,818,'Powder room vanity')
 toilet(1,1661,609,'Shared bath WC');vanity(1,1566,1618,583,619,'Shared bath vanity')
 toilet(1,1401,1050,'Master WC')
 vanity(1,1380,1410,923,1002,'Master double vanity')
 pbox(1,'Master shower floor',1375,1470,1118,1158,8.53,8.6,TILE)
 pbox(1,'Master shower screen',1377,1470,1115,1116,8.6,15.2,GLASS)
 pbox(1,'Shared shower floor',1681,1733,581,668,8.53,8.6,TILE)
 pbox(1,'Shared shower screen',1680,1681,581,668,8.6,15.2,GLASS)
 for i,(x0,x1)in enumerate([(1637,1681),(1685,1729)]):
  pbox(1,['Washing machine','Dryer'][i],x0,x1,535,573,8.5,11.35,PORCELAIN,.04)
  x,y=pt(1,(x0+x1)/2,574)
  o=cylinder('Laundry circular door',x,y,10,.67,.06,BLACK);o.rotation_euler[0]=math.pi/2
 # Wardrobe shelves: kept schematic and separate from structural walls.
 for f,x0,x1,t0,t1 in [(1,1564,1731,449,459),(1,1302,1399,569,582),(1,1380,1451,807,817),(1,1565,1731,817,827)]:
  for z in [9,14.5,15.5]:pbox(f,'Wardrobe shelf',x0,x1,t0,t1,z,z+.07,WOOD)
 print('Kitchen, laundry, sanitary fixtures and wardrobe shelves complete')

if STAGE=='presentation':
 coll('10 Presentation - ground and cameras')
 box('Neutral ground | not surveyed terrain',-15,40,-20,65,-.86,-.73,SOIL,.1)
 box('Driveway | indicative extension',4.17,25.17,-18,0,-.72,-.60,CONCRETE,.04)
 box('Entrance walkway | indicative extension',.3,3.8,-18,19.5,-.70,-.57,TILE,.04)
 # Low ground apron and two entry steps from nominal grade -8 inches.
 box('Porch lower step',-.1,4.15,16.8,18,-.66,-.33,TILE,.02)
 box('Porch upper step',-.1,4.15,18,19.5,-.33,0,TILE,.02)
 def camera(name,pos,target,lens=45,ortho=None):
  data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);COL.objects.link(o)
  o.location=Vector(pos)*FT;o.rotation_euler=(Vector(target)*FT-o.location).to_track_quat('-Z','Y').to_euler();data.lens=lens
  if ortho:data.type='ORTHO';data.ortho_scale=ortho*FT
  return o
 scene.camera=camera('Camera - Front perspective',(65,-66,35),(12.6,23,8),48)
 camera('Camera - Rear perspective',(-36,101,35),(12.6,28,8),48)
 camera('Camera - Ground floor plan',(12.6,26,100),(12.6,26,0),ortho=64)
 camera('Camera - Upper floor plan',(12.6,26,100),(12.6,26,8.5),ortho=64)
 world=bpy.data.worlds.new('Soft daylight');scene.world=world;world.use_nodes=True
 next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Color'].default_value=(.67,.76,.9,1)
 next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs['Strength'].default_value=.6
 light=bpy.data.lights.new('Sun','SUN');light.energy=3;light.angle=.14
 o=bpy.data.objects.new('Sun',light);COL.objects.link(o);o.rotation_euler=(.5,-.5,-.4)
 light=bpy.data.lights.new('Large soft fill','AREA');light.energy=1300;light.shape='DISK';light.size=10
 o=bpy.data.objects.new('Large soft fill',light);COL.objects.link(o);o.location=(0,-6,10);o.rotation_euler=(.4,0,-.2)
 try:scene.render.engine='CYCLES'
 except TypeError:pass
 if hasattr(scene,'cycles'):scene.cycles.samples=32;scene.cycles.use_denoising=True
 scene.render.resolution_x=1500;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG'
 scene.view_settings.view_transform='AgX'
 scene.render.film_transparent=False
 # Save project notes inside Blender for the next editing session.
 txt=bpy.data.texts.get('MODEL NOTES - READ ME')or bpy.data.texts.new('MODEL NOTES - READ ME')
 txt.clear();txt.write(open(OUT+'/model-notes.md').read())
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    area.spaces.active.clip_end=1000
    area.spaces.active.region_3d.view_distance=28
    area.spaces.active.region_3d.view_location=(3.8,7,2.5)
    area.spaces.active.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
    area.spaces.active.shading.type='MATERIAL'
 scene['Model status']='First architectural model complete; assumptions in MODEL NOTES - READ ME'
 bpy.ops.wm.save_as_mainfile(filepath=OUT+'/Modelo-VIII-first-house.blend')
 print('Saved',bpy.data.filepath,'objects',len(scene.objects))
