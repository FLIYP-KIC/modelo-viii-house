import bpy,os,json,time
from pathlib import Path
ROOT=Path('/Users/foleyfamily/Documents/Codex/2026-10-28/k')
s=bpy.data.scenes['Marketing Walkthrough'];bpy.context.window.scene=s
source=ROOT/'work/tour/frames-final';dest=ROOT/'work/audit/frames-v2';dest.mkdir(exist_ok=True)
for p in source.glob('frame-*.png'):
 q=dest/p.name
 if not q.exists():os.link(p,q)
shots=json.loads((ROOT/'work/tour/shots.json').read_text())['shots']
selected={1,2,3,4,5,6,7,12,13}
frames=[f for f in range(1,s.frame_end+1,2)if any(shots[i]['start_frame']<=f<=shots[i]['end_frame']for i in selected)]
start=time.monotonic()
for j,f in enumerate(frames,1):
 index=(f+1)//2;s.frame_set(f)
 temp=dest/('temp-%04d.png'%index);s.render.filepath=str(temp)
 bpy.ops.render.render(write_still=True)
 os.replace(temp,dest/('frame-%04d.png'%index))
 if j%6==0 or j==1 or j==len(frames):
  (ROOT/'work/audit/video-progress.json').write_text(json.dumps({'completed':j,'total':len(frames),'elapsed_seconds':round(time.monotonic()-start,1)}))
  print('AUDIT_RENDER_PROGRESS',j,len(frames),flush=True)
(ROOT/'work/audit/video-render-complete.json').write_text(json.dumps({'updated_shots':sorted(selected),'updated_frames':len(frames)}))
print('CORRECTED_SHOTS_COMPLETE',flush=True)
