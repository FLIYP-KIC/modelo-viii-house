import bpy
from mathutils import Vector,Matrix
scene=bpy.data.scenes['Modelo VIII - Architectural Model'];bpy.context.window.scene=scene
# Remove overlapping portions of axis-aligned plaster components while preserving their union.
# Coplanar duplicate surfaces can otherwise show dark seams in ray-traced views.
accepted=[];changed=0

def subtract(a,b):
 inter=[max(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),min(a[3],b[3]),max(a[4],b[4]),min(a[5],b[5])]
 if min(inter[1]-inter[0],inter[3]-inter[2],inter[5]-inter[4])<1e-7:return [a]
 x0,x1,y0,y1,z0,z1=a;u0,u1,v0,v1,w0,w1=inter
 parts=[(x0,u0,y0,y1,z0,z1),(u1,x1,y0,y1,z0,z1),(u0,u1,y0,v0,z0,z1),(u0,u1,v1,y1,z0,z1),(u0,u1,v0,v1,z0,w0),(u0,u1,v0,v1,w1,z1)]
 return [p for p in parts if min(p[1]-p[0],p[3]-p[2],p[5]-p[4])>1e-7]

for o in list(scene.objects):
 if o.type!='MESH' or o.hide_render or len(o.data.vertices)!=8:continue
 if not o.data.materials or o.data.materials[0].name!='Warm white plaster':continue
 if not any(c.name.startswith(('01 ','02 ','03 ','06 ','07 '))for c in o.users_collection):continue
 points=[o.matrix_world@v.co for v in o.data.vertices]
 a=(min(p.x for p in points),max(p.x for p in points),min(p.y for p in points),max(p.y for p in points),min(p.z for p in points),max(p.z for p in points))
 # Each corner must lie on the axis-aligned box; no rotated or shaped objects.
 if any(any(min(abs(p[i]-a[i*2]),abs(p[i]-a[i*2+1]))>1e-6 for i in range(3))for p in points):continue
 parts=[a]
 for previous in accepted:
  parts=[part for p in parts for part in subtract(p,previous)]
  if not parts:break
 if parts!=[a]:
  changed+=1
  verts=[];faces=[]
  for x0,x1,y0,y1,z0,z1 in parts:
   n=len(verts);verts.extend([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
   faces.extend([tuple(n+i for i in f)for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]])
  material=o.data.materials[0]
  mesh=bpy.data.meshes.new(o.name+' | clean junction mesh');mesh.from_pydata(verts,[],faces);mesh.materials.append(material);mesh.update()
  o.data=mesh;o.matrix_world=Matrix.Identity(4)
  if not parts:o.hide_render=True;o.hide_set(True)
 accepted.extend(parts)
# Separate the thin front fascia finish from the coincident slab face by a nominal finish depth.
o=bpy.data.objects['Carport white fascia']
o.location.y-=.025*.3048
print('Cleaned plaster junctions on',changed,'components')
