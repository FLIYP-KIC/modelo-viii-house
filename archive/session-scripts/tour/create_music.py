import numpy as np,wave
from pathlib import Path
sr=48000;duration=60;audio=np.zeros((sr*duration,2),dtype=np.float64)
beat=60/72;bar=4*beat
chords=[(50,[0,4,7]),(45,[0,4,7]),(47,[0,3,7]),(43,[0,4,7]),(52,[0,3,7]),(45,[0,4,7]),(50,[0,4,7]),(43,[0,4,7]),(47,[0,3,7]),(45,[0,4,7]),(43,[0,4,7]),(50,[0,4,7]),(52,[0,3,7]),(45,[0,4,7]),(50,[0,4,7]),(43,[0,4,7]),(45,[0,4,7]),(50,[0,4,7])]
def freq(midi):return 440*2**((midi-69)/12)
def add(note,start,length,amp,kind='pad',pan=0):
 i=round(start*sr);n=min(round(length*sr),len(audio)-i)
 if n<=0:return
 t=np.arange(n)/sr;f=freq(note)
 if kind=='pad':
  env=np.minimum(t/.65,1)*np.minimum((length-t)/.9,1)
  sig=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*(f+.13)*t)+.15*np.sin(2*np.pi*2*f*t))*env
 else:
  env=(1-np.exp(-t*180))*np.exp(-t/1.05)
  sig=(np.sin(2*np.pi*f*t)+.22*np.sin(2*np.pi*2*f*t)+.07*np.sin(2*np.pi*3*f*t))*env
 audio[i:i+n,0]+=sig*amp*np.sqrt((1-pan)/2)
 audio[i:i+n,1]+=sig*amp*np.sqrt((1+pan)/2)
for b,(root,intervals)in enumerate(chords):
 start=b*bar
 for j,k in enumerate(intervals):add(root+k,start,bar+.65,.015,'pad',(j-1)*.35)
 add(root-12,start,bar,.014,'pad',0)
 pattern=[0,1,2,1,0,2,1,2]
 for j,index in enumerate(pattern):add(root+intervals[index]+12,start+j*beat/2,1.6,.035,'piano',(-.25 if j%2 else .25))
# Gentle room-like echoes, no external music or recordings.
for delay,gain in [(.17,.1),(.31,.075),(.49,.05)]:
 n=int(delay*sr);audio[n:]+=audio[:-n].copy()*gain
fade=np.minimum(np.arange(len(audio))/sr/2.3,1)*np.minimum((len(audio)-np.arange(len(audio)))/sr/3,1)
audio*=fade[:,None]
audio*=.22/max(abs(audio).max(),1e-9)
p=Path('work/tour/original-ambient-score.wav')
with wave.open(str(p),'wb')as w:
 w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((audio*32767).astype('<i2').tobytes())
print('Original score:',duration,'seconds; peak',round(float(abs(audio).max()),3),'RMS',round(float(np.sqrt(np.mean(audio**2))),4))
