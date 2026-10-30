import bpy,ast,json
from mathutils import Vector
ROOT='/Users/foleyfamily/Documents/Codex/2026-10-28/k';FT=.3048
s=bpy.data.scenes['Marketing Walkthrough'];bpy.context.window.scene=s
asttree=ast.parse(open(ROOT+'/work/tour/prepare_tour.py').read())
shots=next(ast.literal_eval(n.value)for n in asttree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='shots'for t in n.targets))
shots[5]=('Staircase',4,[(13.3,23.4,13.8),(13.4,24.6,13.8)],[(21.5,24.8,5.7),(21,26,5.5)],22)
shots[6]=('Upstairs laundry',3,[(15.4,37.5,13.6),(16.2,37.5,13.6)],[(21,35.1,10.8),(22,35.3,10.8)],20)
shots[12:13]=[
 ('Primary bathroom vanity',2,[(9.2,13.7,13.7),(9.1,11.4,13.7)],[(5.7,12.8,11.5),(5.7,11.8,11.5)],18),
 ('Primary bathroom shower',2,[(9.3,8.1,13.7),(9.3,7.2,13.7)],[(6.7,3,10.7),(6.5,2.5,10.8)],18)]
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();s.timeline_markers.clear()
start=1;fps=12;manifest=[]
for title,seconds,points,targets,lens in shots:
 frames=round(seconds*fps);end=start+frames-1
 manifest.append({'title':title,'start_frame':start,'end_frame':end,'duration':seconds,'start_seconds':(start-1)/fps})
 m=s.timeline_markers.new(title,frame=start);m.camera=cam
 for j in range(frames):
  t=j/(frames-1);u=t*(len(points)-1);i=min(len(points)-2,int(u));v=u-i;v=v*v*(3-2*v)
  p=Vector(points[i]).lerp(Vector(points[i+1]),v);target=Vector(targets[i]).lerp(Vector(targets[i+1]),v)
  cam.location=p*FT;cam.rotation_euler=(target-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
  f=start+j;cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);cam.data.keyframe_insert(data_path='lens',frame=f)
 start=end+1
s.frame_end=start-1;s['Tour duration seconds']=s.frame_end/fps;s.frame_set(1)
with open(ROOT+'/work/tour/shots.json','w')as f:json.dump({'fps':fps,'frames':s.frame_end,'shots':manifest},f,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/outputs/Modelo-VIII-marketing-tour.blend')
for n in [5,6,12,13]:
 shot=manifest[n];s.frame_set((shot['start_frame']+shot['end_frame'])//2)
 s.render.filepath=ROOT+'/work/tour/previews/final-%02d.png'%n
 bpy.ops.render.render(write_still=True)
s.frame_set(1)
print('Refined',len(shots),'shots',s.frame_end,'frames',s.frame_end/fps,'seconds')
