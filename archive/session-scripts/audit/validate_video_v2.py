from pathlib import Path
import json,subprocess,time,re,shutil
from PIL import Image,ImageDraw
ROOT=Path('/Users/foleyfamily/Documents/Codex/2026-10-28/k')
FF='/Users/foleyfamily/.cache/uv/archive-v0/89VSXvWbHQZGaL8a376jX/lib/python3.11/site-packages/imageio_ffmpeg/binaries/ffmpeg-macos-aarch64-v7.1'
progress=ROOT/'work/audit/encode-progress-v2.txt'
for i in range(180):
 if progress.exists()and 'progress=end'in progress.read_text()[-500:]:break
 time.sleep(2)
else:raise RuntimeError('Export did not finish')
video=ROOT/'outputs/Modelo-VIII-walkthrough-v2.mp4'
r=subprocess.run([FF,'-hide_banner','-xerror','-i',str(video),'-af','volumedetect','-progress','pipe:1','-nostats','-f','null','-'],capture_output=True,text=True)
(ROOT/'work/audit/validation-decode-v2.log').write_text(r.stderr+'\n'+r.stdout)
if r.returncode:raise RuntimeError('Full video decode failed')
shots=json.loads((ROOT/'work/tour/shots.json').read_text())['shots']
nums=[round((x['start_seconds']+x['duration']/2)*24)for x in shots]
select='+'.join('eq(n,%d)'%n for n in nums)
r2=subprocess.run([FF,'-hide_banner','-loglevel','error','-y','-i',str(video),'-vf',"select='"+select+"'",'-fps_mode','vfr',str(ROOT/'work/audit/video-previews/video-%02d.png')],capture_output=True,text=True)
if r2.returncode:raise RuntimeError(r2.stderr)
contact=Image.new('RGB',(1280,4*205),(22,25,27));draw=ImageDraw.Draw(contact)
for i,shot in enumerate(shots):
 p=ROOT/('work/audit/video-previews/video-%02d.png'%(i+1));im=Image.open(p).convert('RGB');im.thumbnail((320,180))
 x=(i%4)*320;y=(i//4)*205;contact.paste(im,(x,y));draw.text((x+5,y+184),shot['title'],fill='white')
contact.save(ROOT/'work/audit/video-previews/video-contact-sheet.jpg')
report={'file':video.name,'bytes':video.stat().st_size,'decoded_successfully':True,'duration':re.search(r'Duration: ([\d:.]+)',r.stderr).group(1),'video_stream':next((l.strip()for l in r.stderr.splitlines()if 'Video: h264'in l),None),'audio_stream':next((l.strip()for l in r.stderr.splitlines()if 'Audio: aac'in l),None),'audio_levels':[l.strip()for l in r.stderr.splitlines()if any(x in l for x in ['mean_volume:','max_volume:'])],'reviewed_shots':len(shots)}
(ROOT/'work/audit/video-validation-v2.json').write_text(json.dumps(report,indent=2))
# A useful poster for native players and sharing.
shutil.copy2(ROOT/'work/audit/video-previews/video-01.png',ROOT/'outputs/house-tour-poster-v2.png')
for p in (ROOT/'outputs').glob('Modelo-VIII-marketing-tour.blend[0-9]*'):
 shutil.move(str(p),str(ROOT/'work/tour'/p.name))
print(json.dumps(report,indent=2))
