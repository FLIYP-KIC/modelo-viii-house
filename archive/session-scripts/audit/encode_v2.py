import subprocess,json
from pathlib import Path
ROOT=Path('/Users/foleyfamily/Documents/Codex/2026-10-28/k')
FF='/Users/foleyfamily/.cache/uv/archive-v0/89VSXvWbHQZGaL8a376jX/lib/python3.11/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1'
font=Path('/System/Library/Fonts/Helvetica.ttc')
assert font.exists()
shots=json.loads((ROOT/'work/tour/shots.json').read_text())['shots']
frames=ROOT/'work/audit/frames-v2'
import time
for attempt in range(180):
 if (ROOT/'work/audit/video-render-complete.json').exists():break
 time.sleep(2)
else:raise RuntimeError('Corrected frames did not finish')
assert len(list(frames.glob('frame-*.png')))==360,'Rendering is incomplete'
# Interpolate gentle camera movement before adding static text, keeping typography crisp.
filters=['tpad=stop_mode=clone:stop_duration=0.5','minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff:scd_threshold=5']
filters += [
 'drawbox=x=0:y=672:w=iw:h=48:color=0x14252b@0.78:t=fill',
 f"drawtext=fontfile={font}:text='MODELO VIII':x=48:y=688:fontsize=16:fontcolor=white",
 f"drawtext=fontfile={font}:text='CONCEPT VISUALIZATION  /  VIRTUAL STAGING':x=w-tw-48:y=688:fontsize=13:fontcolor=0xd5dad8",
 "drawbox=x=47:y=493:w=4:h=135:color=0xc7aa7a:t=fill:enable='between(t,0,5.8)'",
 "drawbox=x=51:y=493:w=630:h=135:color=0x14252b@0.78:t=fill:enable='between(t,0,5.8)'",
 f"drawtext=fontfile={font}:text='MODELO VIII':x=76:y=510:fontsize=50:fontcolor=white:enable='between(t,0,5.8)'",
 f"drawtext=fontfile={font}:text='4 BEDROOMS   /   2.5 BATHROOMS':x=78:y=579:fontsize=22:fontcolor=0xeee7da:enable='between(t,0,5.8)'",
]
for i,shot in enumerate(shots[1:],1):
 start=shot['start_seconds']+.08;end=start+shot['duration']-.22
 label=shot['title'].upper()
 filters += [f"drawbox=x=47:y=572:w=4:h=65:color=0xc7aa7a:t=fill:enable='between(t,{start:.3f},{end:.3f})'",f"drawbox=x=51:y=572:w=610:h=65:color=0x14252b@0.72:t=fill:enable='between(t,{start:.3f},{end:.3f})'",f"drawtext=fontfile={font}:text='{label}':x=75:y=589:fontsize=30:fontcolor=white:enable='between(t,{start:.3f},{end:.3f})'"]
filters += ['fade=t=in:st=0:d=0.7','fade=t=out:st=58.8:d=1.2','format=yuv420p']
cmd=[FF,'-hide_banner','-y','-framerate','6','-start_number','1','-i',str(frames/'frame-%04d.png'),'-i',str(ROOT/'work/tour/original-ambient-score.wav'),'-vf',','.join(filters),'-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','160k','-t','60','-movflags','+faststart','-metadata','title=Modelo VIII | Architectural Walkthrough','-metadata','comment=First architectural model. Virtual furniture and provisional finishes. Original synthesized ambient soundtrack.','-progress',str(ROOT/'work/audit/encode-progress-v2.txt'),str(ROOT/'outputs/Modelo-VIII-walkthrough-v2.mp4')]
(ROOT/'work/audit/encode-arguments-v2.json').write_text(json.dumps(cmd,indent=2))
with (ROOT/'work/audit/encode-v2.log').open('w')as log:
 result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
if result.returncode:raise RuntimeError('Video encoding failed; see encode.log')
print('MP4 export complete')
