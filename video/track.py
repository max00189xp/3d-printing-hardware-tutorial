"""Create the spoken timeline, timed classroom pauses and subtitle cues."""
from pathlib import Path
import wave, math
import numpy as np
from types import SimpleNamespace

FPS=24
SR=48000
BASE='3D列印機原理_從一捲線材到立體成品_修正版1080p'
def stamp(n):
    ms=round(1000*n/FPS)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def timeline():
    rows=[]
    start=0
    subtitle=[]
    groups={}
    for line in Path('lesson.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('@'):
            tag=line[1:]
            groups[tag]=[]
            continue
        if not line:continue
        cap=line.split('|')[0]
        i=len(rows)
        with wave.open(f'work/line{i:02}.wav') as w:
            rate=w.getframerate()
            a=np.frombuffer(w.readframes(w.getnframes()),'<i2')
        indices=np.flatnonzero(np.abs(a)>110)
        a=a[max(0,indices[0]-1100):indices[-1]+2000].astype(float)
        # Equalize sentence levels without changing pitch or timing.
        a*=min(27000/max(abs(a)),3500/np.sqrt(np.mean(a*a)))
        # Multiply only after converting to float. On Windows, int32 wraps
        # after 97392 output samples at 22050 -> 48000 Hz.
        times=np.arange(round(len(a)*SR/rate),dtype=np.float64)*(rate/SR)
        assert abs(times[-1]-(len(a)-1))<1 and times[0]==0
        pcm=np.interp(times,np.arange(len(a)),a).astype('f')
        j=len(groups[tag])
        lead=4 if j else 8
        if i==0:lead=16
        pause=6
        if i in [60,62,64]:pause=78
        if i in [13,17,44]:pause=32
        if i==67:pause=49
        last=start+lead+math.ceil(len(pcm)*FPS/SR)
        end=last+pause
        r=SimpleNamespace(id=i,tag=tag,j=j,start=start,end=end,last=last,lead=lead,cap=cap,pcm=pcm)
        rows.append(r)
        groups[tag].append(r)
        subtitle.append(f'{i+1}\n{stamp(start+lead-3)} --> {stamp(min(end,last+5))}\n{cap}\n')
        start=end
    for group in groups.values():
        for r in group:r.first=group[0].start;r.stop=group[-1].end
    return rows,'\n'.join(subtitle)

def mix(rows):
    soundtrack=np.zeros(rows[-1].end*SR//FPS,dtype='f')
    def bell(when,notes,amp):
        for k,freq in enumerate(notes):
            p=int((when+.135*k)*SR)
            t=np.arange(min(int(1.6*SR),len(soundtrack)-p))/SR
            phase=2*math.pi*t*freq
            s=np.sin(phase)+.24*np.sin(phase*2.01)+.06*np.sin(phase*3.01)
            soundtrack[p:p+len(t)]+=amp*s*np.minimum(1,t*90)*np.exp(-3.4*t)
    for r in rows:
        p=(r.start+r.lead)*SR//FPS
        soundtrack[p:p+len(r.pcm)]+=r.pcm
        if r.id in [0,66]:bell(r.start/FPS,[329.63,493.88,659.25,830.61],2200)
        if r.id in [3,11,26,41,46,60]:bell(r.start/FPS,[493.88,659.25],1400)
        if r.id in [61,63,65]:bell(r.start/FPS,[554.37,830.61],1100)
    bell(rows[-1].last/FPS+.05,[659.25,493.88,329.63],1900)
    return np.clip(soundtrack,-32000,32000).astype('<i2')
