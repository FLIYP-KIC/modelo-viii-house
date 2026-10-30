import bpy,os,json,time,traceback
ROOT='/Users/foleyfamily/Documents/Codex/2026-10-28/k'
s=bpy.data.scenes['Marketing Walkthrough']
bpy.context.window.scene=s
frames_dir=ROOT+'/work/tour/frames-final'
os.makedirs(frames_dir,exist_ok=True)
s.render.resolution_percentage=100
s.render.image_settings.compression=10
progress=ROOT+'/work/tour/progress.json'
start=time.monotonic();done=0
for index,frame in enumerate(range(s.frame_start,s.frame_end+1,2),1):
 path=frames_dir+'/frame-%04d.png'%index
 if os.path.exists(path)and os.path.getsize(path)>10000:
  done+=1;continue
 s.frame_set(frame);s.render.filepath=path
 bpy.ops.render.render(write_still=True)
 done+=1
 elapsed=time.monotonic()-start
 if index%6==0 or index==1 or frame>=s.frame_end-1:
  with open(progress,'w')as f:json.dump({'completed':done,'total':(s.frame_end+1)//2,'elapsed_seconds':round(elapsed,1),'last_frame':frame},f)
  print('TOUR_PROGRESS',frame,s.frame_end,round(elapsed,1),flush=True)
print('TOUR_RENDER_COMPLETE',flush=True)
