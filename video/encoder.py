"""Windows Media Foundation MP4 writer for RGB frames and mono PCM."""
import ctypes as c
import uuid, os
import cv2
import numpy as np
from functools import lru_cache

ptr=c.c_void_p
u32=c.c_uint32
i64=c.c_longlong
mf=c.windll.mfplat
@lru_cache(None)
def guid(x):
    if len(x)==8: x+='-0000-0010-8000-00AA00389B71'
    return c.create_string_buffer(uuid.UUID(x).bytes_le)
def check(hr):
    if hr<0: raise OSError(f'Media Foundation {hr & 0xffffffff:08X}')
def call(i,n,*args):
    addr=c.cast(i,c.POINTER(c.POINTER(ptr)))[0][n]
    return c.WINFUNCTYPE(c.c_long,ptr,*(type(x) for x in args))(addr)(i,*args)
def do(*a):check(call(*a))
def release(i):call(i,2)
def ref(i):return c.cast(c.byref(i),ptr)
def G(s):return c.cast(guid(s),ptr)
def media(major,sub,attrs):
    t=ptr()
    check(mf.MFCreateMediaType(c.byref(t)))
    do(t,24,G('48eba18e-f8c9-4687-bf11-0a74c9f96a8f'),G(major))
    do(t,24,G('f7e34c9a-42e8-4714-b74b-cb29d72c35e5'),G(sub))
    for k,v in attrs.items():
        if isinstance(v,tuple):do(t,22,G(k),i64((v[0]<<32)+v[1]))
        else:do(t,21,G(k),u32(v))
    return t

class Encoder:
    def __init__(self,path,w,h,fps,rate,bitrate=3500000):
        check(c.windll.ole32.CoInitializeEx(None,0))
        check(mf.MFStartup(0x20070,0))
        self.fps,self.rate=fps,rate
        self.writer=ptr()
        check(c.windll.mfreadwrite.MFCreateSinkWriterFromURL(os.path.abspath(path),None,None,c.byref(self.writer)))
        video='73646976'
        audio='73647561'
        common={'e2724bb8-e676-4806-b4b2-a8d6efb44ccd':2,
                '1652c33d-d6b2-4012-b834-72030849a37d':(w,h),
                'c459a2e8-3d2c-4e44-b132-fee5156c7bb0':(fps,1),
                'c6376a1e-8d0a-4027-be45-6d9a0ad39bb6':(1,1)}
        sound={'37e48bf5-645e-4c5b-89de-ada9e29b696a':1,
               '5faeeae7-0290-4c31-9e8a-c534f68d9dba':rate,
               'f2deb57f-40fa-4764-aa33-ed4f2d1ff669':16}
        avg='1aab75c8-cfef-451c-ab95-ac034b8e1731'
        self.vid,self.aud=u32(),u32()
        vo=media(video,'34363248',{**common,'20332624-fb0d-4d9e-bd0d-cbf6786c102e':bitrate})
        ao=media(audio,'00001610',{**sound,avg:16000})
        do(self.writer,3,vo,ref(self.vid))
        do(self.writer,3,ao,ref(self.aud))
        vi=media(video,'30323449',common)
        ai=media(audio,'00000001',{**sound,avg:rate*2,'322de230-9eeb-43bd-ab7a-ff412251541d':2})
        do(self.writer,4,self.vid,vi,ptr())
        do(self.writer,4,self.aud,ai,ptr())
        for t in [vo,ao,vi,ai]:release(t)
        do(self.writer,5)
    def push(self,idx,data,start,end):
        b,s,p=ptr(),ptr(),ptr()
        check(mf.MFCreateMemoryBuffer(data.nbytes,c.byref(b)))
        do(b,3,ref(p),ptr(),ptr())
        c.memmove(p,data.ctypes.data,data.nbytes)
        do(b,4)
        do(b,6,u32(data.nbytes))
        check(mf.MFCreateSample(c.byref(s)))
        do(s,42,b)
        do(s,36,i64(start))
        do(s,38,i64(end-start))
        do(self.writer,6,idx,s)
        release(s)
        release(b)
    def frame(self,n,rgb,pcm):
        a,b=n*self.rate//self.fps,(n+1)*self.rate//self.fps
        yuv=cv2.cvtColor(np.asarray(rgb),cv2.COLOR_RGB2YUV_I420)
        self.push(self.vid,yuv,n*10000000//self.fps,(n+1)*10000000//self.fps)
        self.push(self.aud,pcm[a:b],a*10000000//self.rate,b*10000000//self.rate)
    def finish(self):
        do(self.writer,11)
        release(self.writer)
        mf.MFShutdown()
        c.windll.ole32.CoUninitialize()
if __name__=='__main__':
    enc=Encoder('work/test.mp4',1280,720,24,48000)
    sound=(np.sin(np.arange(48000*2)*np.pi/60)*5000).astype('<i2')
    for n in range(48):
        frame=np.full((720,1280,3),[20,30,50],np.uint8)
        frame[120:400,10*n:10*n+400]=[255,165,20]
        enc.frame(n,frame,sound)
    enc.finish()
    cap=cv2.VideoCapture('work/test.mp4')
    print(cap.get(7),cap.read()[1][150,100])
