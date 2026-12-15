"""Move the index before media data for progressive playback, then verify."""
from encoder import *
from track import timeline,BASE,FPS,SR
from soundcheck import compare
from pathlib import Path
import struct,re,sys
def faststart(raw):
    p=raw.index(b'mdat')-4
    m=p+int.from_bytes(raw[p:p+4],'big')
    assert raw[m+4:m+8]==b'moov'
    meta=bytearray(raw[m:])
    assert meta.count(b'stco')==2 and b'co64' not in meta
    for obj in re.finditer(b'stco',meta):
        st=obj.start()+8
        count=struct.unpack_from('>I',meta,st)[0]
        for i in range(count):
            off=st+4+4*i
            val=struct.unpack_from('>I',meta,off)[0]
            assert p<val<m
            struct.pack_into('>I',meta,off,val+len(meta))
    return raw[:p]+meta+raw[p:m]
def decode_audio(path):
    check(c.windll.ole32.CoInitializeEx(None,0))
    check(mf.MFStartup(0x20070,0))
    src=ptr()
    check(c.windll.mfreadwrite.MFCreateSourceReaderFromURL(os.path.abspath(path),None,c.byref(src)))
    audio=u32(0xfffffffd)
    do(src,4,u32(0xfffffffe),u32(0))
    do(src,4,audio,u32(1))
    typ=media('73647561','00000001',{})
    do(src,7,audio,ptr(),typ)
    current=ptr()
    do(src,6,audio,ref(current))
    fmt=[]
    for k in ['5faeeae7-0290-4c31-9e8a-c534f68d9dba','37e48bf5-645e-4c5b-89de-ada9e29b696a','f2deb57f-40fa-4764-aa33-ed4f2d1ff669']:
        v=u32()
        do(current,7,G(k),ref(v))
        fmt.append(v.value)
    print("PCM",fmt)
    assert fmt==[48000,1,16]
    pcm=[]
    while True:
        flags=u32()
        sample=ptr()
        timestamp=i64()
        do(src,9,audio,u32(0),ptr(),ref(flags),ref(timestamp),ref(sample))
        if flags.value & 2:break
        if not sample:continue
        buf=ptr()
        do(sample,41,ref(buf))
        data=ptr();length=u32()
        do(buf,3,ref(data),ptr(),ref(length))
        pcm.append(c.string_at(data,length.value))
        do(buf,4)
        release(buf);release(sample)
    for x in [current,typ,src]:release(x)
    mf.MFShutdown()
    c.windll.ole32.CoUninitialize()
    return np.frombuffer(b''.join(pcm),'<i2')
def verify():
    rows,srt=timeline()
    raw=faststart(Path('work/render_hd.mp4').read_bytes())
    assert b'avc1' in raw and b'mp4a' in raw
    path=Path(BASE+'.mp4')
    path.write_bytes(raw)
    print(path,len(raw))
    assert (Path('字幕')/(BASE+'.srt')).read_text(encoding='utf-8-sig')==srt
    sample=decode_audio(path)
    sample.tofile('work/decoded_hd.pcm')
    print('audio duration',len(sample)/SR,'video duration',rows[-1].end/FPS)
    assert abs(len(sample)/SR-rows[-1].end/FPS)<.15
    issues=compare(rows,sample)
    assert not issues, 'Decoded soundtrack differs from the source WAVs'
    rms=[]
    for r in rows:
        d=sample[(r.start+r.lead)*SR//FPS:r.last*SR//FPS]
        rms.append(np.sqrt(np.mean(d.astype(float)**2)))
    print('RMS range',min(rms),max(rms))
    assert min(rms)>450
    cap=cv2.VideoCapture(str(path))
    assert cap.isOpened() and abs(cap.get(5)-FPS)<.01
    n=0
    targets={(r.start+r.last)//2:r for r in rows}
    while True:
        ok,frame=cap.read()
        if not ok:break
        assert frame.shape==(1080,1920,3)
        if n in targets:
            r=targets[n]
            assert np.count_nonzero(frame[938:1046,:,1]>200)>3000
            if r.id in [2,4,11,19,27,42,53,65,67]:cv2.imwrite(f'work/hd{r.id}.png',frame)
        n+=1
    cap.release()
    assert n==rows[-1].end
    print('Verified frames',n,'captions',len(targets))
if __name__=='__main__':
    if '--test' in sys.argv:
        print(len(decode_audio('work/test.mp4')))
    else:verify()
