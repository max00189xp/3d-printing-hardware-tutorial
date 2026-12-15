"""Original diagrams drawn at display scale, with supersampled mechanical details."""
from art import *

steel='#7997a9'
light='#c6dbe5'
shine='#ebf6fb'
gold='#ffb339'
teal='#16b6a7'

def ellipse(im,x,y,a,b,col,stroke=None,width=1):
    ImageDraw.Draw(im).ellipse(bounds((x-a,y-b,x+a,y+b)),fill=col,outline=stroke,width=px(width))

def screw(im,x,y,r):
    dot(im,x,y,r,muted)
    dot(im,x,y,.78*r,light)
    dot(im,x,y,.42*r,ink)
    line(im,[(x-.55*r,y-.55*r),(x+.55*r,y+.55*r)],white,1)

def drawgear(im,x,y,r,a,teeth=18):
    p=[]
    for i in range(teeth):
        for phase,scale in [(-.5,.88),(-.35,1),(.28,1),(.45,.88)]:
            b=(i+phase)*2*pi/teeth+a
            p.append((x+scale*r*cos(b),y+scale*r*sin(b)))
    poly(im,p,'#526e84')
    dot(im,x,y,r*.82,light)
    ring(im,x,y,r*.77,white,2)
    for i in range(6):
        b=i*pi/3+a
        dot(im,x+r*.55*cos(b),y+r*.55*sin(b),r*.105,muted)
    dot(im,x,y,r*.34,ink)
    dot(im,x,y,r*.215,steel)
    line(im,[(x,y),(x+r*.19*cos(a),y+r*.19*sin(a))],white,2)

@lru_cache(12)
def spool(k,width):
    # Cylindrical filament drum, wound line by line between two flanges.
    im=Image.new('RGBA',bounds((420,332)))
    hue=[(12,130,220),(53,161,84),(217,68,30),(246,169,14),(239,115,14)][k]
    x=210
    for y in [258,247]:
        ellipse(im,x,y,193,57,ink if y==258 else muted)
    for y in range(72,249,7):
        ellipse(im,x,y,165,48,tuple(int(z*.60) for z in hue))
    dr=ImageDraw.Draw(im)
    for i in range(-165,166):
        angle=np.arcsin(i/165)
        lightness=.46+.46*cos(angle+.45)+.23*exp(-((angle+.55)/.23)**2)+.30*exp(-((angle-1.05)/.18)**2)
        c=tuple(min(255,int(z*lightness+max(0,lightness-.88)*125)) for z in hue)
        base=48*cos(angle)
        dr.line(bounds((x+i,72+base,x+i,247+base)),c,width=2)
    for j in range(22):
        y=78+j*8
        dr.arc(bounds((45,y-48,375,y+48)),0,180,tuple(int(z*.65) for z in hue),width=2)
    ellipse(im,x,78,193,57,night)
    ellipse(im,x,66,193,57,'#4c647a')
    ellipse(im,x,65,180,49,ink)
    ellipse(im,x,64,162,42,'#354f66')
    for i in range(8):
        a=i*pi/4+.2
        line(im,[(x+64*cos(a),64+16*sin(a)),(x+158*cos(a),64+40*sin(a))],ink,4)
    ellipse(im,x,64,62,19,steel)
    ellipse(im,x,65,53,15,night)
    ellipse(im,x,68,32,7,light)
    return scaled(im,px(width))

@lru_cache(4)
def tiny_vase(w):
    return scaled(vase_image(150).crop(bounds((14,23,338,375))),px(w))

def printer(im,j,t):
    panel(im,(54,185,592,589))
    for x in [151,511]:
        box(im,(x-15,247,x+15,536),ink,4)
        box(im,(x-11,249,x-3,510),steel,3)
        line(im,[(x+7,252),(x+7,525)],muted,4)
    box(im,(131,230,532,255),ink,5)
    box(im,(135,233,525,238),steel,2)
    for x in (151,511):screw(im,x,246,6)
    image_at(im,210,235,spool(4,104))
    path=[(252,238),(278,215),(304,212),(323,218),(334,237),(334,311)]
    line(im,path,fire,7);line(im,path,orange,4)
    for y in [329,354]:
        box(im,(126,y,534,y+9),muted,4)
        line(im,[(133,y+2),(529,y+2)],light,3)
    box(im,(115,522,549,559),ink,7)
    for x in [134,488]:box(im,(x,552,x+39,569),muted,5)
    box(im,(427,533,493,550),ocean,4)
    for i in range(4):line(im,[(435+11*i,542),(441+11*i,542)],mint,4)
    dot(im,522,542,7,orange)
    deck(im,334,496,170)
    image_at(im,334,450,tiny_vase(99))
    nozzle(im,334,401,.85)
    box(im,(290,304,379,375),night,10)
    dot(im,334,340,29,muted)
    ring(im,334,340,30,steel,2)
    for i in range(7):
        a=t*3+i*pi*2/7
        line(im,[(334+8*cos(a),340+8*sin(a)),(334+22*cos(a+.43),340+22*sin(a+.43))],light,6)
    dot(im,334,340,9,night)
    for n,(x,y,X,Y) in enumerate([(536,273,512,273),(96,236,168,236),(441,307,381,325),(99,495,168,495)]):
        c=fire if j==n else ocean
        line(im,[(x,y),(X,Y)],c,3)
        dot(im,x,y,18,c)
        txt(im,x,y-1,n+1,20,white,'Black','c')
    x,y,r=[(512,272,28),(210,235,53),(334,340,55),(209,494,35)][j]
    target(im,x,y,t,r)

@lru_cache(2)
def electronics(k):
    im=Image.new('RGBA',bounds((320,252)))
    if not k:
        box(im,(12,16,307,235),'#045953',18)
        box(im,(12,9,307,225),'#11857a',18)
        for y in range(57,200,21):
            line(im,[(42,y),(78,y),(105,y-16),(246,y-16)],'#65c7a7',3)
            dot(im,62,y,4,gold)
        for x in range(84,247,24):
            for y in [35,184]:
                box(im,(x,y,x+12,y+23),night,2)
                box(im,(x,y,x+12,y+5),light,1)
        for x in [37,281]:
            for y in [29,206]:screw(im,x,y,11)
        for y in [55,106,157]:
            box(im,(15,y,48,y+33),light,4)
            box(im,(10,y+5,28,y+28),muted,2)
        for i in range(10):
            for z in (97,202):
                box(im,(z,71+10*i,z+22,75+10*i),light,1)
                box(im,(113+10*i,z-44,117+10*i,z-22),light,1)
        box(im,(109,62,214,167),night,9)
        dot(im,124,76,5,white)
        for j in range(5):
            for i in range(2):dot(im,256+i*17,74+j*21,6,gold)
        for x in range(132,200,11):line(im,[(x,117),(x,144)],muted,5)
    else:
        poly(im,[(81,42),(161,10),(298,50),(218,88)],steel)
        poly(im,[(218,88),(298,50),(298,186),(218,228)],night)
        for i in range(9):
            line(im,[(224,96+i*14),(292,65+i*14)],muted,4)
        poly(im,[(81,42),(218,88),(218,228),(81,187)],light)
        for x,y in [(98,67),(201,100),(98,175),(201,206)]:screw(im,x,y,8)
        ellipse(im,149,135,49,56,muted)
        ellipse(im,143,138,43,49,steel)
        ellipse(im,139,140,26,32,ink)
        poly(im,[(139,126),(139,154),(51,188),(51,160)],muted)
        line(im,[(52,165),(140,132)],light,7)
        ellipse(im,51,174,12,14,steel,ink,2)
    return scaled(im,px(157))

def cross_section(im,k,t):
    x=305
    panel(im,(54,184,560,591))
    box(im,(194,225,416,335),ink,16)
    box(im,(205,236,405,325),light,14)
    for y in [246,314]:
        for u in [215,395]:screw(im,u,y,7)
    for u in [-1,1]:drawgear(im,x+u*46,280,43,u*-t*1.3)
    for y in range(337,435,16):
        box(im,(232,y,378,y+12),'#779aad',3)
        box(im,(232,y,378,y+5),'#c0e7f5',2)
    box(im,(280,324,330,457),muted,4)
    box(im,(290,324,320,457),'#75c7ef',2)
    box(im,(223,442,387,501),'#a74617',9)
    box(im,(229,446,382,493),'#e86625',6)
    box(im,(279,442,331,494),'#ff9326',2)
    screw(im,246,469,9);screw(im,366,469,9)
    box(im,(271,501,339,519),'#c88413',4)
    poly(im,[(269,517),(341,517),(311,557),(299,557)],gold)
    poly(im,[(276,519),(290,519),(303,555),(299,555)],'#fff59e')
    box(im,(296,197,314,458),orange,3)
    box(im,(299,197,303,458),'#ffca6d',2)
    poly(im,[(296,442),(314,442),(314,484),(308,526),(308,556),(302,556),(302,526),(296,484)],'#fff09a')
    for m in range(5):
        y=201+(t*78+m*71)%355
        dot(im,x,y,3 if y>492 else 4,fire)
    for u in [-1,1]:
        for y in [358,383,408]:
            arrow(im,x+u*79,y,x+u*(117+6*sin(t*4)),y,blue,3)
    for z in range(3):
        line(im,[(228,579-6*z),(372-22*z,579-6*z)],orange,5)
    line(im,[(305,555),(305,566)],gold,5)
    for n,(y,xx) in enumerate([(280,199),(385,191),(467,223),(535,282)]):
        c=fire if k==n else ocean
        line(im,[(126,y),(xx,y)],c,2)
        dot(im,125,y,17,c);txt(im,125,y,n+1,20,white,'Bold','c')
    target(im,x,[280,383,471,536][k],t,[58,43,35,25][k])

@lru_cache(12)
def step_icon(k,w):
    im=Image.new('RGBA',bounds((450,312)))
    x=225
    if k<=2:
        box(im,(176,233,274,292),steel,6)
        box(im,(112,279,338,296),muted,7)
        box(im,(23,9,427,251),night,20)
        box(im,(35,21,415,219),'#183d56',10)
        dot(im,x,235,6,mint)
        if k==1:
            for j in range(3):
                y=63+j*55
                dot(im,85,y,15,mint)
                line(im,[(78,y),(84,y+6),(95,y-7)],ink,4)
                box(im,(126,y-5,365,y+5),steel,3)
                xx=[292,192,253][j]
                box(im,(126,y-5,xx,y+5),mint,3)
                dot(im,xx,y,14,white)
        else:
            for i in range(3):
                a=65+i*22
                line(im,[(a,199),(a,49)],muted,1)
                line(im,[(450-a,199),(450-a,49)],muted,1)
            image_at(im,x,117,tiny_vase(159))
            if k==2:
                for y in range(53,192,14):
                    line(im,[(115,y),(336,y)],mint,2)
            else:
                for u,v,d,e in [(59,44,1,1),(391,44,-1,1),(59,193,1,-1),(391,193,-1,-1)]:
                    line(im,[(u+27*d,v),(u,v),(u,v+24*e)],light,3)
    else:
        deck(im,x,229,197)
        if k==3:
            for j in range(3):
                a=x-74+j*74
                line(im,[(a+12*sin(.065*d),176-d) for d in range(125)],'#e56e29',10)
                arrow(im,a+12*sin(.065*124),55,a+20,25,fire,5)
            ellipse(im,x,225,83,20,None,orange,5)
        if k==4:
            for z in range(14):
                ellipse(im,225,232-z*6,75-z,15,orange,fire,2)
            ellipse(im,x,154,55,12,fire,gold,4)
            nozzle(im,281,154,1.28)
        if k==5:
            image_at(im,219,133,tiny_vase(196))
            for u in [-1,1]:
                for j in range(3):
                    a=u*(138+20*j)+225
                    line(im,[(a,163),(a,109),(a+u*12,97)],ocean,6)
    return scaled(im,px(w))

@lru_cache(3)
def part_icon(n):
    im=Image.new('RGBA',bounds((310,244)))
    if n==0:
        box(im,(16,40,294,208),night,21)
        box(im,(25,49,285,199),light,16)
        for i in [-1,1]:drawgear(im,155+i*63,124,58,0 if i==1 else pi/18)
        box(im,(149,8,161,235),orange,4)
    elif n==1:
        nozzle(im,155,232,2.05)
        for y in [40,60,80]:
            box(im,(84,y,226,y+13),steel,4)
            box(im,(84,y,226,y+4),light,2)
    else:
        for y in range(22,100,13):
            box(im,(110,y,200,y+12),'#b97414',3)
            line(im,[(107,y+6),(203,y)],gold,6)
        box(im,(73,98,237,150),'#df8620',5)
        box(im,(113,98,191,150),'#ffd459',2)
        poly(im,[(86,150),(224,150),(168,218),(142,218)],'#f2a62f')
        poly(im,[(113,150),(152,150),(151,218),(142,218)],'#ffe388')
        line(im,[(155,218),(155,237)],fire,6)
    return scaled(im,px(170))
