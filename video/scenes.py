from art import *
from track import FPS
from math import atan2,ceil
def cover(im,closing,f,t,i):
    box(im,(68,110,119,118),mint,3)
    txt(im,139,113,'熔融沉積成型   /   FDM' if i>=2 else '圖解機器原理   /   FDM',25,mint)
    if not closing:
        txt(im,62,225,'3D 列印機原理',78,white,'Black')
        txt(im,68,323,'從一捲線材到立體成品',44,orange)
        labels=['送線','加熱','擠出','堆疊']
    else:
        txt(im,63,222,'一圈，再一層',76,white,'Black')
        txt(im,68,318,'出料與移動，組成立體形狀',39,orange)
        labels=['分層','路徑','出料','成形']
    for k,name in enumerate(labels):
        x=114+141*k
        if k:line(im,[(x-118,437),(x-23,437)],'#50848e',3)
        dot(im,x,437,18,mint if t>k*1.42 else '#50848e')
        dot(im,x,437,7,night)
        txt(im,x,497,name,26,white,'Bold','c')
    deck(im,936,511,269)
    p=ease(f/.84)
    vase(im,936,511,.07+.93*p if not closing else .54+.46*p,t,f<.86)
    if f>.86:
        txt(im,937,124,'逐層成形',27,mint,'Bold','c')
def location(im,j,t):
    panel(im,(54,185,592,589))
    image_at(im,322,385,crop(2,(112,56,424,373),386))
    coords=[(164,88,31),(305,66,24),(317,183,40),(256,330,24)]
    x,y,r=coords[j]
    target(im,322+(x-268)*386/312,385+(y-214.5)*386/312,t,r)
    for k,a in enumerate([('機架','固定各個零件'),('料架與線材','支撐料捲、放出線材'),('列印頭','送線、加熱、出料'),('列印床','黏住首層、承托成品')]):
        part(im,622,189+104*k,[3,1,7,11][k],*a,k==j,600)
    if j==1:
        image_at(im,95,239,crop(2,(19,57,97,115),67))
        arrow(im,136,231,335,205,fire)
def power(im,j,t):
    panel(im,(54,185,576,589),True)
    for k,(y,name,detail) in enumerate([(331,'控制主板','讀取指令'),(381,'步進馬達','分步轉動')]):
        x=112+244*k
        box(im,(x-2,226,x+162,367),white,15)
        image_at(im,x+79,296,crop(1,(22,y-22,84,y+22),157))
        txt(im,x+79,413,name,30,white,'Bold','c')
        txt(im,x+79,470,detail,25,mint,'Medium','c')
    arrow(im,289,300,341,300,orange)
    dot(im,288+43*((t*1.25)%1),300,5,white)
    txt(im,315,548,'主板也控制加熱與風扇',23,'#b7d6de','Medium','c')
    panel(im,(605,185,1226,589))
    for k,label in enumerate(['皮帶傳力','導軌引導方向','螺桿轉動']):
        y=259+k*124
        txt(im,641,y,label,27,fire if (k<2 and j==2) or (k==2 and j==3) else ink)
        left,right=878,1150
        f=(1-cos(t*1.6))*.5
        if k==0:
            box(im,(left-29,y-29,right+29,y+29),None,29,ink,6)
            for x in [left,right]:
                dot(im,x,y,24,'#7997a7')
                for l in range(4):
                    a=l*pi/2+f*9.5
                    dot(im,x+15*sin(a),y-15*cos(a),4,ink)
            box(im,(left+258*f-13,y-39,left+258*f+13,y-21),orange,4)
        if k==1:
            for dy in [-15,15]:
                box(im,(left-24,y+dy-5,right+24,y+dy+5),'#91aab9',3)
            x=left+258*f
            box(im,(x-27,y-31,x+27,y+31),ocean,8)
            dot(im,x,y,12,mint)
        if k==2:
            box(im,(left-24,y-12,right+24,y+12),'#668293',6)
            for x in range(left-20,right+5,16):
                x+=int(16*((t*1.4)%1))
                line(im,[(x-6,y+11),(x+4,y-11)],'#b9d1d9',6)
            x=left-6+int(22.4*(t%12))
            box(im,(x-21,y-31,x+21,y+31),fire,6)
            line(im,[(x,y-31),(x,y+31)],orange,7)
def feeding(im,j,t):
    panel(im,(54,184,560,591))
    image_at(im,287,386,crop(3,(15,70,187,327),260))
    k=[0,0,1,1,2,3][j]
    y=[287,365,459,540][k]
    x=340
    target(im,x,y,t,[42,40,38,25][k])
    for r in range(4):
        yy=207+((t*62+r*79)%318)
        dot(im,x,yy,5,white)
        dot(im,x,yy,3,fire)
    for a in [-1,1]:
        cx=x+34*a
        for u in range(3):
            theta=-a*t*2.3+u*2*pi/3
            dot(im,cx+17*cos(theta),287+17*sin(theta),3,ink)
    if k==1:
        for yy in [350,371,392]:arrow(im,257,yy,202+5*sin(t*4),yy,blue)
    if k==2:
        for yy in [445,464]:arrow(im,452+6*cos(t*4),yy,393,yy,fire)
    for l,(a,b) in enumerate([('進料齒輪','夾住線材，往下推送'),('散熱區','保持硬度，避免提早軟化'),('加熱塊','加熱線材，讓塑膠能流動'),('噴嘴','經過細孔，擠成細線')]):
        part(im,593,189+l*104,l+1,a,b,l==k,632)
def axis_demo(im,j,t,p):
    panel(im,(54,184,701,589),True)
    dx=125*sin(t*1.42) if j in [2,5,6] else 0
    dy=45*sin(t*1.55) if j in [3,5,6] else 0
    dz=56*sin(t*1.6) if j in [4,5,6] else 0
    for x in [142,590]:
        box(im,(x-12,230,x+12,507),'#608499',4)
        line(im,[(x-6,239),(x-6,502)],'#92afc1',4)
    box(im,(117,224,615,245),'#a2bcc9',5)
    deck(im,374-.78*dy,478+dy,209)
    if j<2:
        for k in range(int((.25+p*.75 if not j else 1)*16)):
            dot(im,372+int(16*sin(k*3)),474-k*3,10,orange)
        line(im,[(374,401),(374,453)],orange,7)
    y=322+dz
    for delta in [0,22]:
        box(im,(127,y+delta,610,y+delta+9),'#a8ccdc',4)
    nozzle(im,374+dx,y+81,.91)
    box(im,(335+dx,y-22,413+dx,y+47),'#29445a',8,'#7c98ac',3)
    dot(im,374+dx,y+12,22,night)
    ring(im,374+dx,y+12,14,mint if j==2 else '#8fabbe')
    if j==2:
        arrow(im,375,277,202,277,orange,6);arrow(im,375,277,548,277,orange,6)
    if j==3:
        arrow(im,474,461,402,545,mint,6);arrow(im,474,461,546,377,mint,6)
    if j==4:
        arrow(im,648,369,648,238,'#76bbff',6);arrow(im,648,369,648,500,'#76bbff',6)
    for k,(ax,d,partname) in enumerate([('X','左右','列印頭'),('Y','前後','列印床'),('Z','上下','橫梁與列印頭')]):
        y=236+107*k
        active=j==k+2 or j>=5
        box(im,(733,y-48,1226,y+45),white,14,edge)
        dot(im,789,y,30,[fire,ocean,blue][k] if active else paper)
        txt(im,789,y-2,ax,32,white if active else muted,'Black','c')
        txt(im,849,y,d,32,ink)
        txt(im,962,y,partname,26,muted,'Medium')
    txt(im,978,555,'各機型的移動分工可能不同',25,ocean,'Bold','c')
def top_view(im,preview,j,p,t):
    panel(im,(54,184,718,589),True)
    a,b=195,259
    w,h=380,254
    for x in range(106,690,32):line(im,[(x,213),(x,558)],'#21455a',1)
    for y in range(213,562,32):line(im,[(93,y),(680,y)],'#21455a',1)
    outline=[(a,b),(a+w,b),(a+w,b+h),(a,b+h),(a,b)]
    def trace(frac,dy,col):
        f=frac*4
        for k in range(4):
            x,y=outline[k];X,Y=outline[k+1]
            u=clamp(f-k)
            pos=x+(X-x)*u,y+dy+(Y-y)*u
            line(im,[(x,y+dy),pos],col,8)
            if u<1:break
        return pos
    if preview:
        pos=trace(1 if j else clamp(p*1.2),0,orange)
        if j:
            for m in range(2):
                for k in range(14):
                    u=clamp(p*31-14*m-k)
                    z=-h+48*k+30
                    start=max(0,z);end=min(w,z+h)
                    if start>=end or not u:continue
                    P=[(a+v,b+(v-z if m else h-v+z)) for v in [start,start+u*(end-start)]]
                    line(im,P,mint,4)
                    pos=P[-1]
    else:
        if j:
            for k in range(1+int(p*4)):trace(1,24-k*14,'#b77538')
        pos=trace((p*4)%1 if j else clamp(p*1.15),24-int(p*4+1)*14 if j else 24,orange)
    dot(im,*pos,14,white)
    dot(im,*pos,8,fire)
    if preview:
        name,note,detail=[('外殼','沿著模型邊界走','形成外圍的輪廓'),('填充','觀察模型的內部','交錯的線條支撐內部')][j]
    else:
        name,note,detail=[('X ＋ Y','在同一層畫輪廓','左右、前後一起配合'),('Z 軸換層','改變相對高度','繼續畫出下一層')][j]
    txt(im,777,274,name,55,ocean,'Black')
    txt(im,777,370,note,35,ink)
    txt(im,777,433,detail,28,muted,'Medium')
    box(im,(778,510,819,520),fire,4)
    txt(im,838,513,'外殼' if preview else '目前路徑',23,ink)
    if preview:
        box(im,(946,510,987,520),ocean,4)
        txt(im,1005,513,'填充',23,ink)

STEPS=[
('取得 3D 模型','建立模型','也可以使用現成模型檔',(94,91,175,142)),
('設定切片參數','選擇機型與材料','設定層高、填充率、溫度',(356,90,438,142)),
('產生列印路徑','先分層，再規劃路徑','輸出列印指令，例如 G-code',(93,238,171,286)),
('準備平台與預熱','清潔、校正、確認間隙','預熱噴嘴和平台',(355,238,438,288)),
('逐層列印','觀察第一層','線條連續，並且貼住平台',(91,386,186,445)),
('冷卻後取件','停機，等待成品與平台冷卻','取件後再移除支撐、修整邊緣',(355,386,433,440))]
def process(im,k,f,t,j):
    name,line1,line2,rect=STEPS[k]
    panel(im,(54,184,1226,485))
    image_at(im,274,334,crop(5,rect,306))
    line(im,[(496,216),(496,450)],edge,2)
    txt(im,549,249,f'步驟  {k+1:02}   /   06',25,ocean)
    txt(im,547,322,line1,40,ink,'Black',limit=640)
    txt(im,549,403,line2,32,fire if j else muted,limit=626)
    if k==2:
        for l in range(int(16*ease(f*1.7))):
            line(im,[(197,395-l*8),(350,395-l*8)],mint,2)
    if k==4:
        x=134+283*ease(f*1.4)
        line(im,[(134,456),(x,456)],fire,6)
        dot(im,x,456,7,orange)
    for l,s in enumerate(['模型','設定','路徑','預熱','列印','取件']):
        x=56+l*198
        box(im,(x,519,x+178,583),ink if k==l else white,12,edge)
        txt(im,x+88,549,f'{l+1}   {s}',25,mint if k==l else muted,'Bold','c')
        if k==l:box(im,(x+6,580,x+7+164*f,585),orange,0)
def materials(im,j,t):
    for k,(name,attr,example,coord,col) in enumerate([
        ('PLA','容易列印','初次練習、外觀模型',(155,63,241,111),'#0860a4'),
        ('PETG','韌性較佳','耐用的硬質零件',(416,63,502,111),'#226644'),
        ('ABS','較耐熱','冷卻收縮時容易翹曲',(155,197,241,245),'#a23919'),
        ('TPU','柔軟有彈性','保護墊，通常慢速列印',(416,197,502,245),'#90600a')]):
        x=54+598*(k%2);y=185+210*(k//2)
        on=(j==k and j<3) or (j==4 and k==3)
        box(im,(x,y,x+573,y+191),white,18,col if on else edge,5 if on else 1)
        txt(im,x+34,y+51,name,39,col,'Black')
        txt(im,x+34,y+105,attr,30,ink)
        txt(im,x+34,y+151,example,24,muted,'Medium')
        image_at(im,x+451,y+80-(4*sin(t*3) if on else 0),crop(6,coord,183))
        if on:
            line(im,[(x+383,y+145),(x+512,y+145)],col,4)
            dot(im,x+383+129*((t*.48)%1),y+145,7,col)

FAULTS=[
('拉絲','零件之間出現細絲','材料建議溫度、回抽設定'),
('翹曲','底部邊角往上捲','首層黏附、平台溫度'),
('堵頭','已送線，卻幾乎沒出料','材料設定、噴嘴溫度'),
('層移','從某層開始整段錯開','停機後查皮帶、螺絲及移動路徑'),
('附著不良','首層散開或被拖動','平台清潔、首層間隙'),
('擠出不足','線條變細、斷續、有缺口','放線是否順暢、齒輪是否打滑')]
def defect(im,k,t,j,p):
    name,symptom,fix=FAULTS[k]
    panel(im,(54,184,594,589),True)
    x,y=324,409
    line(im,[(110,501),(538,501)],'#87aaba',7)
    if k==0:
        for dx in [-137,137]:
            for q in range(18):
                w=45-q*.65
                box(im,(x+dx-w,487-q*12,x+dx+w,498-q*12),orange,5)
        for q in range(8):
            v=clamp((t-2)*1.35-q)
            if v:line(im,[(x-124,312+21*q),(x-124+v*258,317+14*q+q%3*9)],'#ffd18e',2)
    if k==1:
        for l in range(6):
            line(im,[(x+d,493-l*12-96*ease(t/3)*(d/183)**4) for d in range(-183,184,3)],orange,10)
        arrow(im,487,301,487,354+14*sin(t*4),mint,5)
    if k==2:
        nozzle(im,x,423,1.73)
        for l in range(3):dot(im,x,231+(t*43+27*l)%78,4,white)
        target(im,x,424,t,23)
        dot(im,x,447+sin(t*3)*3,4,orange)
    if k==3:
        for q in range(18):
            dx=78*ease(t/2) if q>8 else 0
            box(im,(x-162+dx,487-q*13,x+83+dx,498-q*13),orange,4)
        arrow(im,x+101,382,x+170,382,mint,5)
    if k==4:
        for q in range(6):
            line(im,[(128+d+20*sin(2*t+q),487-11*q-24*sin(.023*d+q+2*t)-q*max(0,d-131)/8) for d in range(0,330,3)],orange,6)
        arrow(im,195,316,195,403+6*sin(4*t),mint,5)
    if k==5:
        for q in range(6):
            for a,b in [(0,85+q*14),(127+q*14,320)]:
                line(im,[(164+a,286+35*q),(164+b,286+35*q)],orange,5+q%3*3)
        target(im,297,356,t,23)
    txt(im,x,547,'外觀示意',22,'#b6d7e1','Medium','c')
    txt(im,645,226,'看見什麼',24,ocean)
    txt(im,642,289,symptom,37,ink,'Black',limit=568)
    line(im,[(645,353),(1215,353)],edge,3)
    txt(im,645,405,'優先檢查',24,fire)
    if j==0 or (k==0 and j==1):
        txt(im,643,468,'先觀察問題出現在哪一層',30,muted,'Medium')
    else:
        txt(im,643,468,fix,32,ink,'Bold',limit=565)
    txt(im,646,554,'每次只調整一項' if k not in (2,3) else '機構與噴嘴由老師檢查',23,muted,'Medium')
def quiz(im,k,j,t,remaining):
    questions=['線材經過這三個零件，會發生什麼事？','切片軟體如何把模型變成列印指令？','花瓶上半部突然往右錯開，怎麼了？']
    panel(im,(54,185,1226,586))
    if k<2:
        a=[('擠出機','推送線材'),('熱端','加熱軟化'),('噴嘴','擠出細線')] if k==0 else [('立體模型','分成許多層'),('切片預覽','規劃各層路徑'),('列印檔','記錄移動與出料')]
        for n,(name,ans) in enumerate(a):
            x=250+n*390
            if k==0:
                y=[180,229,280][n]
                image_at(im,x,301,crop(1,(28,y-22,80,y+22),155))
            else:image_at(im,x,301,crop(5,STEPS[n][3],200))
            if n<2:arrow(im,x+138,324,x+244,324,fire,5)
            txt(im,x,425,name,31,ink,'Bold','c')
            if j:txt(im,x,514,ans,32,ocean,'Black','c')
    else:
        box(im,(96,205,558,566),ink,18)
        vase(im,306,531,.94,0,False,True)
        arrow(im,445,378,533,378,mint,5)
        txt(im,625,279,'從某一層開始，整段偏移',34,ink)
        if j:
            txt(im,621,380,'層移',54,fire,'Black')
            txt(im,624,481,'停機後，請老師檢查皮帶、',29,ink)
            txt(im,624,529,'固定螺絲和移動路徑。',29,ink)
    if not j:
        x=640 if k<2 else 887
        box(im,(x-162,480,x+162,555),ink,14)
        txt(im,x,515,'先想一想' if remaining>3 else f'答案揭曉   {max(1,ceil(remaining))}',26,mint,'Bold','c')
    return questions[k]


def scene(r,n):
    t=(n-r.first)/FPS
    f=(n-r.first)/(r.stop-r.first)
    p=(n-r.start)/(r.end-r.start)
    i,j,s=r.id,r.j,r.tag
    if s in ('intro','end'):
        im=background(True).copy()
        cover(im,s=='end',f,t,i)
    elif s=='machine':
        im=header(1,'認識機器構造','沿著橘色線材，找到列印頭')
        location(im,j,t)
    elif s=='control':
        im=header(1,'認識機器構造','列印指令如何變成動作？')
        power(im,j,t)
    elif s=='feed':
        im=header(2,'擠出與移動','上方散熱，下方加熱' if j>=2 else '線材如何穿過列印頭？')
        feeding(im,j,t)
    elif s=='axes':
        im=header(2,'擠出與移動','只出料、不移動，會怎麼樣？' if j<2 else '找出噴嘴與列印床的相對移動')
        axis_demo(im,j,t,p)
    elif s in ['path','preview']:
        preview=s=='preview'
        im=header(3,'從模型到成品','切片預覽：外殼和填充在哪裡？') if preview else header(2,'擠出與移動','先畫輪廓，再換層堆疊')
        top_view(im,preview,j,p,t)
    elif s.startswith('step'):
        k=int(s[-1])-1
        im=header(3,'從模型到成品',STEPS[k][0])
        process(im,k,f,t,j)
    elif s=='material':
        im=header(4,'常見線材怎麼選','哪種線材適合做能彎曲的保護墊？' if j>=3 else '依照成品的用途選線材')
        materials(im,j,t)
    elif s.startswith('fault'):
        k=int(s[-1])-1
        im=header(5,'從外觀看列印問題',f'{k+1:02}   {FAULTS[k][0]}')
        defect(im,k,t,j,p)
    else:
        k=int(s[-1])-1
        im=header(6,f'下課前快速複習    {k+1} / 3','')
        question=quiz(im,k,j,t,(r.end-n)/FPS)
        txt(im,54,134,question,43,ink,'Black')
    return im
def compose(im,r,n,total):
    box(im,(0,615,W,720),'#06192c',0)
    if n>=r.start+r.lead-3 and n<r.last+5:
        txt(im,640,662,r.cap,36,white,'Bold','c',1176)
    line(im,[(0,717),(1280,717)],'#214258',6)
    line(im,[(0,717),(1280*(n+1)/total,717)],mint,6)
    return im
