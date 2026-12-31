"""마법숲 원화(독자 디자인). 나무는 128x128, 작은 식물은 64x64, 물체는 칸x64 좌표로 그린다.
바닐라처럼 합친 모양의 바깥에만 같은 계열의 어두운 윤곽선을 두르고, 안쪽은 선 없이 색 얼룩으로 채운다."""
import math, random
def P(d,f='none',s=None,w=1.6,o=1): return f'<path d="{d}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if s else '')+(f' opacity="{o}"' if o!=1 else '')+'/>'
def E(x,y,a,b,f,s=None,w=1.4,o=1,rot=0): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="{f}"'+(f' stroke="{s}" stroke-width="{w}"' if s else '')+(f' opacity="{o}"' if o!=1 else '')+(f' transform="rotate({rot:.0f} {x:.1f} {y:.1f})"' if rot else '')+'/>'
def blob(R,cx,cy,rx,ry,n=11,bump=1.22):
    pts=[(cx+rx*math.cos(a)*R.uniform(.93,1.06),cy+ry*math.sin(a)*R.uniform(.93,1.06),a) for a in (2*math.pi*i/n for i in range(n))]
    d=f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for i in range(n):
        x,y,a=pts[(i+1)%n]; m=2*math.pi*(i+.5)/n; b=bump*R.uniform(.96,1.06)
        d+=f'Q{cx+rx*b*math.cos(m):.1f} {cy+ry*b*math.sin(m):.1f} {x:.1f} {y:.1f}'
    return d+'Z'
_id=[0]
def uid(): _id[0]+=1; return f'u{_id[0]}'
def limb(pts,w0,w1):
    """점들을 잇는 굽은 가지. 시작 굵기 w0에서 끝 굵기 w1로 가늘어진다."""
    n=14; q=[]
    for k in range(n+1):
        t=k/n*(len(pts)-1); i=min(int(t),len(pts)-2); u=t-i; p0=pts[max(i-1,0)]; p1=pts[i]; p2=pts[i+1]; p3=pts[min(i+2,len(pts)-1)]
        q.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    L=[];Rr=[]
    for k,(x,y) in enumerate(q):
        a=q[max(k-1,0)]; b=q[min(k+1,n)]; dx,dy=b[0]-a[0],b[1]-a[1]; m=math.hypot(dx,dy) or 1; w=(w0+(w1-w0)*k/n)/2
        L.append((x-dy/m*w,y+dx/m*w)); Rr.append((x+dy/m*w,y-dx/m*w))
    return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in L+Rr[::-1])+'Z'
def mass(ds,fill,line,w=1.5,inner=''):
    """여러 도형을 합쳐 바깥 윤곽선 하나만 남긴다. inner는 합친 모양 안에만 그린다."""
    i=uid(); return ''.join(P(d,line,line,w*2) for d in ds)+''.join(P(d,fill) for d in ds)+(f'<clipPath id="{i}">{"".join(P(d,"#000") for d in ds)}</clipPath><g clip-path="url(#{i})">{inner}</g>' if inner else '')
def soft(s,b=.4): i=uid(); return f'<filter id="{i}" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="{b}"/></filter><g filter="url(#{i})">{s}</g>'
def grad(a,b,horiz=False): i=uid(); return f'<linearGradient id="{i}" x1="0" y1="0" x2="{int(horiz)}" y2="{int(not horiz)}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>',f'url(#{i})'
def tone(R,pal,y,top,bot):
    """위쪽은 밝고 아래쪽은 어두운 색을 고른다."""
    t=1-(y-top)/(bot-top)+R.uniform(-.32,.32); return pal[max(0,min(len(pal)-1,int(t*len(pal))))]
def spot(R,ell):
    x,y,a,b=R.choice(ell); t,d=R.uniform(0,6.28),math.sqrt(R.random()); return x+a*d*math.cos(t),y+b*d*math.sin(t)
def lf(x,y,l,w,rot): return f'M{x-l*math.cos(rot):.1f} {y-l*math.sin(rot):.1f}Q{x-w*math.sin(rot):.1f} {y+w*math.cos(rot):.1f} {x+l*math.cos(rot):.1f} {y+l*math.sin(rot):.1f}Q{x+w*math.sin(rot):.1f} {y-w*math.cos(rot):.1f} {x-l*math.cos(rot):.1f} {y-l*math.sin(rot):.1f}Z'
BL='#2f2a28'
def moonshade(v):   # 달그늘나무: 비대칭 우산 수관, 바깥으로 뻗은 긴 잎, 늘어진 실가지
    R=random.Random(100+v); pal=['#3d4b1f','#495a24','#56682c','#647636','#738444']; ln='#2f3816'
    ell,tr,hang=[([(60,20,20,13),(34,37,25,13),(86,35,23,13),(108,47,14,9),(62,42,30,13)],[(66,124),(60,100),(70,78),(62,44)],[(14,42,22),(27,48,13),(48,52,10),(79,48,12),(99,52,20),(112,52,26)]),
      ([(84,17,19,12),(64,30,26,14),(100,34,20,12),(38,46,23,11),(17,57,12,8),(76,46,24,10)],[(58,124),(66,102),(60,78),(74,44)],[(10,59,20),(21,61,27),(36,54,12),(58,52,9),(90,50,14),(108,42,25)]),
      ([(40,21,20,13),(66,27,22,13),(26,39,19,12),(52,45,26,12),(90,45,24,11),(111,56,11,8)],[(72,124),(64,104),(68,80),(54,44)],[(12,44,28),(24,50,18),(42,55,9),(74,52,11),(96,53,17),(107,60,23),(116,59,14)])][v]
    g,f=grad('#4c3519','#6a4a22',True); c0=(64,58); br=[limb(tr,17,10)]+[limb([(tr[2][0],tr[2][1]),((tr[2][0]+x)/2,(tr[2][1]+y)/2+6),(x,y)],7,3) for x,y,_,_ in (ell[1],ell[-1])]
    br.append(limb([(tr[0][0]-9,125),(tr[0][0]-3,118),(tr[1][0],tr[1][1])],7,9)); br.append(limb([(tr[0][0]+10,125),(tr[0][0]+4,117),(tr[1][0]+1,tr[1][1])],7,9))
    s=g+mass(br,f,BL,1.4,P(limb([(x+4,y) for x,y in tr],3,2),'#7d5a2d',o=.5)+P(limb([(x-5,y) for x,y in tr],4,2),'#3b2912',o=.45))
    ds=[blob(R,*e,13,1.12) for e in ell]
    for x,y,a,b in ell:
        for _ in range(9):
            t=R.uniform(0,6.28); X,Y=x+a*.97*math.cos(t),y+b*.97*math.sin(t); ds.append(lf(X,Y,R.uniform(6,8),5,math.atan2(Y-c0[1],X-c0[0])))
    for x,y,l in hang: ds.append(limb([(x,y-4),(x+R.uniform(-2,2),y+l*.5),(x+R.uniform(-3,3),y+l)],5,1.4)); ds.append(limb([(x+4,y-5),(x+5,y+l*.3),(x+4+R.uniform(-2,2),y+l*.62)],4,1.2))
    t=''
    for _ in range(95):
        x,y=spot(R,ell); a=math.atan2(y-c0[1],x-c0[0])+R.uniform(-.35,.35); t+=P(lf(x,y,R.uniform(6,10),4.6,a),tone(R,pal,y,6,64),o=.75)
    for x,y,l in hang: t+=P(limb([(x+1,y-3),(x+1,y+l*.8)],1.6,.8),pal[3],o=.55)
    return soft(s+mass(ds,pal[1],ln,1.4,t))
def silverbark(v):  # 은껍질나무: 굵기와 갈림 높이가 다른 흰 줄기, 잘게 뭉친 잎
    R=random.Random(200+v); pal=['#454d1a','#545f1f','#647027','#737f30','#84903d']; ln='#343b14'
    ell,tr=[([(46,22,19,14),(72,18,17,12),(30,42,16,12),(88,38,18,13),(60,40,22,13),(100,54,9,8),(24,56,8,8)],[([(60,125),(58,98),(50,72),(42,44)],9,4),([(57,92),(68,74),(80,42)],5.5,3)]),
      ([(74,16,18,12),(90,33,17,13),(56,30,20,14),(36,48,15,11),(78,48,20,11),(26,60,8,7)],[([(66,125),(68,100),(64,70),(72,36)],10,5),([(66,84),(52,68),(38,50)],5,2.6)]),
      ([(56,15,15,10),(40,30,18,13),(68,32,20,13),(90,48,15,11),(50,48,20,11),(102,62,8,7),(28,46,11,10)],[([(56,125),(58,100),(52,72),(50,40)],7.5,4),([(72,125),(68,104),(74,76),(82,46)],6,3)])][v]
    g,f=grad('#8d8a80','#bdbab0',True); ds=[limb(*t) for t in tr]; m=''
    for pts,w0,_ in tr:
        for _ in range(6 if w0>7 else 3): k=R.uniform(.05,.9)*(len(pts)-1); i=min(int(k),len(pts)-2); u=k-i; x=pts[i][0]+(pts[i+1][0]-pts[i][0])*u; y=pts[i][1]+(pts[i+1][1]-pts[i][1])*u; m+=E(x+R.uniform(-3,3),y,R.uniform(.9,2.4),R.uniform(.5,1.1),'#3b3a2c',o=.8)
    s=g+mass(ds,f,'#33351f',1.2,m+''.join(P(limb([(x-w*.4,y) for x,y in p],w*.25,.6),'#5f5e55',o=.5) for p,w,_ in tr))
    ds=[blob(R,*e,12,1.1) for e in ell]
    for x,y,a,b in ell:
        for _ in range(14): q=R.uniform(0,6.28); ds.append(blob(R,x+a*1.02*math.cos(q),y+b*1.02*math.sin(q),R.uniform(3,4.6),R.uniform(2.8,4.2),6))
    t=''.join(E(x,y,R.uniform(2,3.6),R.uniform(1.7,2.9),tone(R,pal,y,6,66),o=.8) for x,y in (spot(R,[(a,b,c*1.1,d*1.1) for a,b,c,d in ell]) for _ in range(230)))
    return soft(s+mass(ds,pal[1],ln,1.3,t))
def stiltroot(v):   # 뿌리걸음나무: 틈이 있는 뾰족한 잎 층, 불규칙하고 가늘어지는 뿌리
    R=random.Random(300+v); pal=['#30421f','#3a4f2a','#465d35','#526b40','#617a4c']; ln='#24301a'
    lean,tiers,roots=[(0,[(74,38,44),(55,30,33),(36,25,24),(20,16,14)],[(18,120,8),(37,124,6),(52,118,4),(74,123,9),(83,117,4),(112,121,7)]),
      (9,[(76,33,46),(60,41,28),(40,22,31),(21,18,12)],[(26,123,5),(33,117,8),(62,124,6),(90,122,5),(98,118,8),(108,123,4)]),
      (-8,[(72,46,32),(54,25,36),(39,30,19),(22,14,18)],[(14,118,6),(28,124,9),(58,121,5),(66,125,7),(94,124,7)])][v]
    g,f=grad('#4a371f','#6b5031',True); ds=[limb([(64,96),(64+lean*.3,70),(64+lean,18)],12,3)]
    for x,y,w in roots: k=R.uniform(-3,3); ds.append(limb([(64+(x-64)*.05,86+k),(64+(x-64)*(.62 if abs(x-64)>20 else .8),92+k+R.uniform(-3,6)),(x+R.uniform(-2,2),y-9),(x,y)],w+2,w*.42))
    s=g+mass(ds,f,BL,1.3,''.join(P(limb([(64,92),(64+(x-64)*.7,97),(x,y)],1.4,.6),'#80633f',o=.5) for x,y,w in roots)+P(limb([(60,98),(60+lean*.4,50)],4,1),'#38290f',o=.4))
    lo=[];hi=[]
    for i,(y,l,r) in enumerate(tiers):   # 층마다 잎 가지가 따로 있어 사이로 줄기가 보인다
        cx=64+lean*(96-y)/78
        for side,L in ((-1,l),(1,r)):
            m=5 if L>20 else 4
            for j in range(m):
                a=(j/(m-1)-.45)*1.05; ln2=L*(1-.18*abs(j-1.5))*R.uniform(.88,1.08); x1,y1=cx+side*ln2*math.cos(a),y+ln2*math.sin(a)*.5+2
                lo.append(limb([(cx,y-6),(cx+side*ln2*.5,(y-5+y1)/2-2),(x1,y1)],R.uniform(8,10.5),1.2)); hi.append((cx,y-6,x1,y1))
    cx=64+lean; lo+=[limb([(cx,24),(cx+R.uniform(-2,2),6)],9,1),limb([(cx,22),(cx-8,14)],6,1),limb([(cx,22),(cx+8,15)],6,1)]
    t=''
    for x0,y0,x1,y1 in hi:
        for _ in range(4): u=R.uniform(.05,1); x=x0+(x1-x0)*u+R.uniform(-4,4); y=y0+(y1-y0)*u+R.uniform(-4,4); t+=P(lf(x,y,R.uniform(5,8),3.4,math.atan2(y1-y0,x1-x0)+R.uniform(-.4,.4)),tone(R,pal,y-(4 if y<y0+(y1-y0)*u else -8),8,88),o=.8)
    return soft(s+mass(lo,pal[1],ln,1.3,t))
def hollow(v):      # 속빈 고목: 변형마다 부러진 방향과 구멍이 다르다
    R=random.Random(400+v)
    body,limbs,hole,sh,ms=[
      ('M36 124Q42 100 38 76Q36 58 42 46L80 44Q84 62 80 82Q80 106 92 124Q64 128 36 124Z',[([(48,56),(36,38),(30,12)],13,5),([(73,56),(84,36),(104,22)],12,4),([(60,52),(62,34),(56,20)],12,6),([(42,112),(30,120),(20,125)],10,3),([(84,112),(98,121),(110,124)],10,3)],(60,90,11,19),[(39,70,9),(38,84,11),(83,78,9)],[(30,121,12),(94,121,12),(60,44,9)]),
      ('M34 124Q46 98 48 74Q50 60 58 48L90 54Q86 74 80 90Q80 108 90 124Q60 129 34 124Z',[([(76,62),(80,40),(72,22),(76,6)],17,7),([(80,42),(96,32),(112,36)],8,2.5),([(56,70),(38,58),(18,62)],9,3),([(44,112),(28,118),(12,124)],11,3),([(80,114),(92,122),(104,124)],9,3)],(66,96,9,15),[(82,72,9),(84,84,8)],[(26,121,10),(88,122,11),(40,60,8)]),
      ('M26 124Q36 104 32 84Q30 68 36 58L46 64L54 50L64 60L76 46L84 62L94 56Q96 76 92 92Q92 110 104 124Q64 129 26 124Z',[([(42,74),(26,56),(10,52),(4,42)],12,3),([(84,70),(94,48),(90,34)],10,4),([(34,114),(20,122),(10,125)],10,3),([(94,114),(108,120),(120,125)],11,3)],(62,92,15,20),[(33,80,10),(94,82,10),(95,94,8)],[(32,122,13),(100,122,12),(76,122,9)])][v]
    g,f=grad('#4b3e2e','#6b5a43',True); ds=[body]+[limb(*l) for l in limbs]; t=''
    for _ in range(7): x=R.uniform(30,96); y=R.uniform(48,112); t+=P(limb([(x,y),(x+R.uniform(-3,3),y+9),(x+R.uniform(-4,4),y+20)],R.uniform(2,3.4),.6),R.choice(('#3c3023','#7f6c50','#55462f')),o=.5)
    x,y,a,b=hole; s=g+mass(ds,f,BL,1.6,t+E(x,y+3,a+4,b+3,'#3f3324',o=.8)+P(blob(R,x,y,a,b,9,1.12),'#1f1b17'))
    for x,y,a in sh[:1]: s+=mass([f'M{x-a} {y}Q{x-a*.7:.1f} {y-7} {x} {y-7}Q{x+a*.7:.1f} {y-7} {x+a} {y}Q{x} {y+3} {x-a} {y}Z'],'#83603f','#3f2d1b',1,E(x-1,y-5,a*.6,2,'#a5845a',o=.8))
    for x,y,a in ms[:1]: s+=moss(R,x,y,a,4.4)
    return soft(s,.35)
def moss(R,x,y,a,b): return mass([blob(R,x,y,a,b,9),blob(R,x+a*.4,y+1.5,a*.55,b*.8,7)],'#4b582a','#2f3819',1.1,''.join(E(x+R.uniform(-a,a),y+R.uniform(-b,b),2.6,1.5,R.choice(('#5f6d38','#3f4b23','#6b7a42')),o=.75) for _ in range(int(a*.5))))
# ---- 작은 식물 64x64
def glowcap(v):     # 푸른갓버섯: 변형마다 갓 수, 기울기, 광택이 다르다
    R=random.Random(500+v); s=''; g,f=grad('#8f8d89','#bdbbb7',True); s=g
    for x,y,h,a,rot in [[(46,58,18,10,14),(26,60,36,15,-3)],[(43,58,18,9,18),(27,60,40,15,-8)],[(30,58,27,16,6)]][v]:
        t=mass([f'M{x-3.6} {y}Q{x-1.8} {y-h/2} {x-2.6} {y-h}h5.4Q{x+2} {y-h/2} {x+4} {y}Q{x} {y+2} {x-3.6} {y}Z'],f,'#55544f',1.1)
        cap=f'M{x-a} {y-h+2}Q{x-a} {y-h-a*.95:.1f} {x} {y-h-a}Q{x+a} {y-h-a*.95:.1f} {x+a} {y-h+2}Q{x+a*.6:.1f} {y-h+5} {x} {y-h+5}Q{x-a*.6:.1f} {y-h+5} {x-a} {y-h+2}Z'
        t+=mass([cap],'#3d6272','#27434e',1.3,E(x-a*.06,y-h-a*.42,a*.8,a*.42,'#50788a',o=.9)+E(x-a*(.35-.25*v),y-h-a*.62,a*.34,a*.15,'#7597a3',o=.8,rot=-14)); s+=f'<g transform="rotate({rot} {x} {y})">{t}</g>'
    return soft(s,.3)
def silverfern(v):  # 은고사리: 잎이 그림 안쪽 여백에 들어온다
    R=random.Random(600+v); pal=('#434e2a','#505d36','#5e6b43','#6c7950'); ds=[];t=''
    for a in [(-60,-30,0,30,58),(-56,-22,12,44),(-50,-14,22,56)][v]:
        a=math.radians(a+R.uniform(-4,4)); L=R.uniform(25,31)+(6 if abs(a)<.5 else 0); X=lambda u:32+math.sin(a)*L*u+math.copysign(3*u*u,a); Y=lambda u:58-math.cos(a)*L*u+5*u*u*abs(math.sin(a))
        ds.append(limb([(X(0),Y(0)),(X(.5),Y(.5)),(X(1),Y(1))],2.4,.8)); c=pal[R.randint(1,2)]
        for i in range(1,6):
            u=i/5.4; w=(1.12-u)*7.4+2.4
            for sd in (-1,1): r=a-math.pi/2+sd*.95; x,y=X(u)+math.cos(r)*w*.55,Y(u)+math.sin(r)*w*.55; d=lf(x,y,w*.62,3.6,r); ds.append(d); t+=P(d,pal[min(3,1+(i>6)+(sd>0))] if i%2 else c,o=.85)
        t+=P(limb([(X(0),Y(0)),(X(.5),Y(.5)),(X(1),Y(1))],1.1,.5),pal[0],o=.8)
    return soft(mass(ds,pal[1],'#333d1f',.8,t),.3)
def starbell(v):    # 별초롱꽃: 줄기 하나에 꽃 하나
    R=random.Random(700+v); s=''
    for x,h,b in [((18,30,-4),(33,38,4),(48,26,4)),((22,36,-5),(43,29,5)),((15,24,-3),(31,33,-4),(46,38,5))][v]:
        s+=P(limb([(x,60),(x,60-h*.6),(x+b,60-h)],3,1.8),'#48592c')+P(lf(x+(5 if b<0 else -5),50,7,4,.6 if b<0 else 2.5),'#536632'); fx,fy=x+b,58-h
        s+=mass([f'M{fx-6} {fy+11}Q{fx-6} {fy} {fx} {fy-1}Q{fx+6} {fy} {fx+6} {fy+11}Q{fx} {fy+14} {fx-6} {fy+11}Z'],'#7d7698','#45415a',1.1,E(fx-2,fy+5,2,4,'#9a93b0',o=.7))
    return soft(s,.35)
def thornbush(v):   # 엉킴가시: 낮게 얽힌 줄기와 납작한 잎 몇 장
    C=[[(6,52,26,42,44,56),(14,59,28,44,24,30),(56,54,40,44,38,28),(40,59,44,48,54,40)],[(8,57,22,46,18,34),(58,52,36,42,14,58),(30,59,36,46,34,28),(48,58,46,46,52,36)],[(6,54,24,46,50,58),(20,59,18,46,26,34),(54,57,38,46,42,30),(34,59,42,50,56,44)]][v]; s=''
    for x0,y0,x1,y1,x2,y2 in C: s+=mass([limb([(x0,y0),(x1,y1),(x2,y2)],5,3)],'#513e20','#33270f',1)
    for x0,y0,x1,y1,x2,y2 in C:
        if y2<50: s+=mass([lf(x2,y2,8.5,7,(-.25 if x2<32 else .25))],'#516331','#33401b',1.1,P(lf(x2-1,y2-1.5,6,3,0),'#5f7139',o=.8))
    s+=mass([lf(32,46,7.5,6,.2)],'#4a5b2c','#33401b',1.1)
    return soft(s,.4)
def mosshump(v):    # 이끼더미: 하나의 부드러운 덩어리
    R=random.Random(900+v); pal=['#3d4639','#4a5444','#586250','#677159','#768064']; ell=[[(32,46,23,11),(26,40,14,9)],[(30,48,20,9),(40,44,15,10),(20,49,11,7)],[(35,47,21,10),(42,41,12,9),(22,50,13,7)]][v]
    t=''.join(E(x,y,R.uniform(2.4,4.2),R.uniform(1.8,3),tone(R,pal,y,31,60),o=.7) for x,y in (spot(R,ell) for _ in range(70)))
    return soft(mass([blob(R,*e,13,1.08) for e in ell],pal[1],'#313a2e',1.2,t),.55)
def mistgrass(v):   # 안개풀: 폭이 다르고 끝이 뾰족한 잎
    R=random.Random(1000+v); g,f=grad('#61774a','#475933'); g2,f2=grad('#566b42','#3f502d'); s=g+g2
    for i in range((9,8,10)[v]): x=R.uniform(12,52); h=R.uniform(20,46) if i%3 else R.uniform(36,54); b=(x-32)*R.uniform(.05,.3)+R.uniform(-3,3); s+=P(limb([(x,60-R.uniform(0,5)),(x+b*.35,60-h*.55),(x+b,60-h)],R.uniform(4,6),.4),R.choice((f,f2)))
    return soft(s,.35)
# ---- 지형 오브젝트
def log(v):         # 3x1 쓰러진 이끼통나무
    R=random.Random(1100+v); g,f=grad('#7a6040','#46341f')
    top,bot,cut,stubs,ms=[(20,55,'L176 24L182 32L174 38L180 48L172 54',[([(122,26),(130,12),(138,5)],9,5)],[(54,21,19),(66,20,26),(150,23,16)]),
      (25,57,'L150 28L166 31L152 38L160 45L146 55',[([(70,28),(62,14),(50,9)],9,4),([(112,52),(126,60),(140,60)],8,3)],[(38,25,13),(98,26,24)]),
      (17,52,'Q186 20 188 36Q186 50 176 53',[([(88,22),(94,9),(90,3)],8,4),([(142,22),(156,10),(170,8)],9,3)],[(70,18,15),(118,20,17),(164,21,11)])][v]
    end=[176,150,178][v]; body=f'M16 {top+2}Q{end*.5:.0f} {top-4+v*2} {end} {top+3}{cut}Q{end*.5:.0f} {bot+3} 16 {bot}Z'; t=''
    for _ in range(9): x=R.uniform(22,end-14); y=R.uniform(top,bot); l=R.uniform(10,34); t+=P(limb([(x,y),(x+l/2,y+R.uniform(-1.5,1.5)),(x+l,y)],R.uniform(2,3.4),.6),'#8c7150' if y<(top+bot)/2-3 and R.random()<.6 else '#3c2c1a',o=.5)
    cy=(top+bot)/2+1; s=g+E(end/2+6,bot+1,end/2,6,'#000',o=.2)+mass([body]+[limb(*x) for x in stubs],f,BL,1.8,t)+mass([blob(R,17,cy,10,(bot-top)/2-1,10,1.06)],'#9c8159',BL,1.6,E(17,cy,6.5,10.5,'none','#74593a',1.5,.8)+E(17.5,cy,3,5,'#7d6343',o=.8))
    for x,y,a in ms[1:2]: s+=moss(R,x,y+2,a,4.6)
    return soft(s,.3)
def boulder(v):     # 2x2 이끼바위: 선이 아니라 면의 밝기로 각을 낸다
    R=random.Random(1200+v); o,ms=[([(10,100),(16,64),(40,34),(74,22),(104,46),(120,92),(100,112),(44,116)],[(46,37,20,6),(24,106,15,6)]),
      ([(18,108),(8,76),(26,50),(58,46),(72,18),(98,24),(114,62),(110,104),(66,116)],[(86,25,15,5),(100,103,17,6),(38,50,13,5)]),
      ([(6,94),(22,54),(60,40),(92,48),(122,78),(118,106),(74,114),(30,112)],[(68,45,22,6),(20,103,12,6)])][v]
    cx=sum(x for x,_ in o)/len(o); cy=sum(y for _,y in o)/len(o); inn=[(cx+(x-cx)*R.uniform(.5,.66),cy-5+(y-cy)*R.uniform(.44,.6)) for x,y in o]; t=''; n=len(o); pg=lambda q:'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in q)+'Z'
    for i in range(n):
        a,b=o[i],o[(i+1)%n]; mx,my=(a[0]+b[0])/2-cx,(a[1]+b[1])/2-cy; m=math.hypot(mx,my); k=(-my*.85-mx*.35)/m; c=int(104+34*k+R.uniform(-5,5)); t+=P(pg([a,b,inn[(i+1)%n],inn[i]]),f'rgb({c+1},{c},{c-5})',f'rgb({c+1},{c},{c-5})',.6)
    t=soft(t+P(pg(inn),'#75746f'),1.3)
    return soft(E(64,111,56,10,'#000',o=.22)+mass([pg(o)],'#6d6c67',BL,2,t)+''.join(moss(R,*q) for q in ms[:1]),.3)
def root(v):        # 2x1 뒤틀린 뿌리: 끝으로 갈수록 가늘어진다
    R=random.Random(1300+v); s=E(64,55,54,6,'#000',o=.2)
    L,ms=[([([(8,52),(30,22),(62,30),(92,50),(118,54)],15,3),([(30,57),(52,34),(84,16),(108,20)],11,2.5),([(66,54),(82,40),(100,38),(120,28)],7,2)],[(28,31,9),(88,22,8)]),
      ([([(120,54),(98,24),(62,18),(34,34),(10,54)],14,3),([(94,56),(72,40),(46,46),(22,30),(8,28)],10,2),([(60,22),(50,10),(38,6)],7,2)],[(94,24,10),(50,44,7)]),
      ([([(6,40),(28,50),(54,40),(80,48),(108,56)],12,3),([(112,30),(88,34),(66,14),(44,20),(34,56)],14,4),([(78,24),(96,12),(118,14)],8,2)],[(64,19,9),(24,47,8)])][v]
    for pts,a,b in L:
        g,f=grad('#74583a','#4a371f'); s+=g+mass([limb(pts,a,b)],f,BL,1.5,P(limb([(x,y-a*.2) for x,y in pts],a*.2,.5),'#8d7049',o=.65)+P(limb([(x,y+a*.28) for x,y in pts],a*.22,.5),'#38290f',o=.45))
    for x,y,a in ms[:1]: s+=moss(R,x,y,a,3.6)
    return soft(s,.3)
# ---- 지형 512x512, 네 변이 이어진다
def tile(R,n,fn,S=512):
    s=''
    for _ in range(n):
        x,y=R.uniform(0,S),R.uniform(0,S); g=fn(R)
        for dx in ((0,S) if x<70 else (0,-S) if x>S-70 else (0,)):
            for dy in ((0,S) if y<70 else (0,-S) if y>S-70 else (0,)): s+=f'<g transform="translate({x+dx:.1f} {y+dy:.1f})">{g}</g>'
    return s
def patches(cols,a,o): return lambda R:P(blob(R,0,0,R.uniform(a*.5,a),R.uniform(a*.35,a*.7),9),R.choice(cols),o=o)
def twig(R): return f'<g transform="rotate({R.randint(0,359)})">'+P('M-7 0q6 -3 13 0m-5 -1l3 -4',s=R.choice(('#4a3c2f','#6b5842')),w=1.4,o=.7)+'</g>'
def leaf(cols): return lambda R:f'<g transform="rotate({R.randint(0,359)}) scale({R.uniform(.7,1.2):.2f})">'+P('M-5 0Q0 -4.5 6 0Q0 4.5 -5 0Z',R.choice(cols),o=.85)+P('M-4 0h9',s='#3a3028',w=.7,o=.5)+'</g>'
def tuft(cols): return lambda R:P('M0 0l-2.5 -6M1.5 0l0 -7M3 0l3 -5',s=R.choice(cols),w=1.3,o=.75)
def dot(cols,a=2): return lambda R:E(0,0,R.uniform(.7,a),R.uniform(.6,a*.8),R.choice(cols),o=.7)
def ground(k):
    R=random.Random(k); bg=lambda c:f'<rect width="512" height="512" fill="{c}"/>'
    if k=='mould': return bg('#493b30')+tile(R,40,patches(('#45372d','#4d3f33'),60,.5))+tile(R,16,leaf(('#57462f','#50452f')))
    if k=='moss': return bg('#50443a')+tile(R,34,patches(('#4a4934','#4b4a33'),62,.6))
    if k=='litter': return bg('#5a4a3b')+tile(R,40,patches(('#554537','#5f4e3e'),60,.5))+tile(R,60,leaf(('#66523a','#6a563a','#694f39')))
    if k=='mire': return bg('#41382e')+tile(R,40,patches(('#3a332a','#483d31','#3a3b2f'),56,.55))+tile(R,9,lambda R:E(0,0,R.uniform(14,26),R.uniform(6,10),'#3b4238',o=.5))
    if k=='world': return bg('#48512c')+tile(R,130,patches(('#404926','#505932','#55512f'),30,.7))+tile(R,520,lambda R:P(blob(R,0,0,5,4,7),R.choice(('#38421f','#59653a','#5c5a34')),'#2b3318',.8,.85))
def fit(g,cx,cy,k): return lambda v:f'<g transform="translate({cx*(1-k):.2f} {cy*(1-k):.2f}) scale({k})">{g(v)}</g>'   # 경계에서 잘리지 않게 여백을 둔다
GRAIN={'mould':(.44,.17),'moss':(.46,.18),'litter':(.5,.19),'mire':(.26,.08)}   # 거친 곳, 매끈한 곳의 알갱이 대비
def terrain(k):
    """바탕 위에 고운 흙 알갱이를 더한다. 큰 노이즈로 거친 곳과 매끈한 곳을 나눈다."""
    if k not in GRAIN: return ground(k)
    a,b=GRAIN[k]; sd=len(k)*7+ord(k[0]); nz=lambda fr,o,sd,r:f'<feTurbulence type="fractalNoise" baseFrequency="{fr}" numOctaves="{o}" seed="{sd}" stitchTiles="stitch" result="{r}"/>'
    add=lambda k3,r:f'<feComposite in="SourceGraphic" in2="g" operator="arithmetic" k2="1" k3="{k3}" k4="{-k3/2}" result="{r}"/>'
    return f'<filter id="gr" filterUnits="userSpaceOnUse" x="0" y="0" width="512" height="512" color-interpolation-filters="sRGB">'+nz('.68 .8',2,sd,'n')+'<feColorMatrix in="n" values="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 0 0 0 0 1" result="g"/>'+nz('.014 .018',4,sd+5,'w')+'<feColorMatrix in="w" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3 0 0 0 -1.05" result="m"/>'+add(a,'rough')+add(b,'smooth')+f'<feComposite in="rough" in2="m" operator="in" result="p"/><feMerge><feMergeNode in="smooth"/><feMergeNode in="p"/></feMerge></filter><g filter="url(#gr)">{ground(k)}</g>'
TREES={'Moonshade':fit(moonshade,64,125,.92),'Silverbark':fit(silverbark,60,125,.93),'Stiltroot':stiltroot,'HollowElder':hollow}
SMALL={'Glowcap':glowcap,'SilverFern':fit(silverfern,32,60,.92),'Starbell':fit(starbell,36,60,.93),'Thornbush':fit(thornbush,32,60,.86),'MossHump':mosshump,'MistGrass':mistgrass}
OBJ={'MossyLog':(fit(log,96,50,.96),3,1),'MossyBoulder':(boulder,2,2),'TwistedRoot':(fit(root,64,55,.94),2,1)}
TERR={'ForestMould':'mould','DeepMoss':'moss','LeafLitter':'litter','BlackMire':'mire'}
