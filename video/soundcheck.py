"""Compare the actual AAC decode to the original per-sentence WAV files.

Compute expected PCM from the source WAV with integer sample positions.
Avoid a second resampling pass, which can attenuate high-frequency speech.
"""
import wave
import numpy as np
from track import SR,FPS,mix
from types import SimpleNamespace

def compare(rows,decoded,verbose=False):
    cues=mix([SimpleNamespace(**{**vars(r),'pcm':np.empty(0,dtype='f')}) for r in rows])
    clean=decoded[:len(cues)].astype(float)-cues
    failed=[]
    checked=0
    min_corr=1
    min_ratio=1
    max_ratio=1
    for r in rows:
        with wave.open(f'work/line{r.id:02}.wav') as w:
            rate=w.getframerate()
            src=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)
        voice=np.flatnonzero(abs(src)>110)
        start=max(0,int(voice[0])-1100)
        last=min(len(src),int(voice[-1])+2000)
        ref=src[start:last]
        ref*=min(27000/max(abs(ref)),3500/np.sqrt(np.mean(ref*ref)))
        offset=round((r.start+r.lead)*SR/FPS)
        count=(len(ref)*SR+rate//2)//rate
        a,w=np.divmod(np.arange(count,dtype=np.int64)*rate,SR)
        ref=(ref[a]*(SR-w)+ref[np.minimum(a+1,len(ref)-1)]*w)/SR
        play=clean[offset:offset+count]
        assert offset+count <= r.last*SR//FPS
        # Overlap the windows to include words that cross a block boundary.
        span=SR//10
        scores=[]
        for k in range(0,len(ref),span//2):
            x=ref[k:k+span]
            y=play[k:k+span]
            power=np.linalg.norm(x)
            volume=np.linalg.norm(y)
            if max(power,volume)<90*np.sqrt(len(x)):continue
            score=float(x@y/max(.001,power*volume))
            gain=volume/max(.001,power)
            scores.append(score)
            min_corr=min(min_corr,score)
            min_ratio=min(min_ratio,gain)
            max_ratio=max(max_ratio,gain)
            checked+=1
            if score<.92 or not .78<gain<1.20:
                failed.append((r.id+1,round(k/SR,3),round(score,4),round(gain,3)))
        if verbose:print(r.id+1,len(scores),round(min(scores),4),r.cap)
        assert len(scores)>10
    print('Audio windows:',checked,'issues:',len(failed),'lines affected:',len({issue[0] for issue in failed}))
    print('Lowest similarity %.5f, amplitude ratio %.4f to %.4f'%(min_corr,min_ratio,max_ratio))
    if failed:print('Issues (line, sec, similarity, gain)',failed[:10])
    return failed
if __name__=='__main__':
    from track import timeline,BASE
    from check import decode_audio
    rows,_=timeline()
    assert not compare(rows,decode_audio(BASE+'.mp4'),verbose=True)
