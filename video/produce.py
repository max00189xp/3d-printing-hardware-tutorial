"""Run from video/ after narrate.ps1. Use --preview to proof the artwork."""
from scenes import scene,compose
from track import timeline,mix,FPS,SR,BASE,stamp
from art import Image,ease,Path,W,H,px
import time,sys
from encoder import Encoder

def previews(rows):
    for page,ids in enumerate([[1,4,8,14,19,25,30,34,45],[46,49,51,53,55,57,61,65,67]]):
        sheet=Image.new('RGB',(1500,846))
        for j,i in enumerate(ids):
            r=rows[i]
            n=int(r.start+(r.last-r.start)*.74)
            im=compose(scene(r,n),r,n,rows[-1].end)
            im.save(f'work/frame{i}.png')
            sheet.paste(im.resize((500,281),Image.Resampling.LANCZOS),(j%3*500,j//3*282))
        sheet.save(f'work/proof{page}.jpg',quality=92)
def produce(rows,srt):
    start=time.time()
    sound=mix(rows)
    total=rows[-1].end
    enc=Encoder('work/render_hd.mp4',px(W),px(H),FPS,SR,2800000)
    prev=None
    for r in rows:
        if not r.j:print(r.tag,stamp(r.start),round(time.time()-start,1),flush=True)
        for n in range(r.start,r.end):
            if r.tag.startswith('quiz') and n>r.start+1 and (r.j or r.end-n>3*FPS):
                im=still.copy()
            else:
                im=scene(r,n)
                if r.tag.startswith('quiz'):still=im.copy()
            if n==r.end-1:tail=im.copy()
            if prev is not None and n-r.start<7 and not r.j:
                im=Image.blend(prev,im,ease((n-r.start+1)/8))
            compose(im,r,n,total)
            enc.frame(n,im,sound)
        prev=tail
    enc.finish()
    Path('字幕').mkdir(exist_ok=True)
    (Path('字幕')/(BASE+'.srt')).write_text(srt,encoding='utf-8-sig')
    print('Done',stamp(total),round(time.time()-start,1))
if __name__=='__main__':
    rows,srt=timeline()
    if '--preview' in sys.argv:previews(rows)
    else:produce(rows,srt)
