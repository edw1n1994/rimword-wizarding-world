"""녹턴 앨리 확인용 그림. python3 tools/knockturn_scene.py <바닐라 PNG가 있는 dec 폴더>. 바닐라 몸과 머리는 확인용으로만 읽는다."""
import sys
from concurrent.futures import ThreadPoolExecutor
import build_knockturn as M, ww_sheets as SH, knockturn_art as K, creature_art as C, build_forest as F, build_wizard as BW, ww_art as W
from ww_sheets import our,pawn,T,img,TEX,SKIN,save,OUT
U=64; N=M.N
LABEL={'독약상':(-3.3,0),'보긴 앤 버크':(-5,-1),'화이트 와이번':(3.6,0),'쪼그라든 머리 가게':(-5.6,0),'장물 창고':(-4.6,0),'마법 생물 거래상':(2.2,0),'경매장':(3,0)}   # 문과 노점을 가리지 않게 이름표를 옆으로 민다
FLT={'Castle':(.42,.43,.45),'Dungeon':(.42,.43,.45)}; FT={'WornFlag':'#969288'}
def fog(seen=()):
    """게임의 안개 규칙: 포트키에서 문을 지나지 않고 닿는 칸과 그 둘레의 벽만 보인다. seen은 정착민이 문을 열고 들어간 가게."""
    _,fl,wall,door=M.check(); q=[M.PCELL]; op=set(q)
    for k in seen: c=M.OWNER[k]; q.append(c); op.add(c)
    while q:
        x,y=q.pop()
        for c in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if c in fl and c not in door and c not in op: op.add(c); q.append(c)
    vis={(x+i,y+j) for x,y in op for i in (-1,0,1) for j in (-1,0,1)}
    d=''.join(f'M{x*U} {y*U}h{U+.5}v{U+.5}h-{U+.5}z' for x in range(-1,N+1) for y in range(-1,N+1) if (x,y) not in vis)
    return f'<filter id="fb" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="9"/></filter><path d="{d}" fill="#121316" filter="url(#fb)"/>'
def world(label=False):
    bad,fl,wall,door=M.check(); assert not bad,bad
    s=SKIN+''.join(f'<filter id="w{k}"><feColorMatrix values="{a*1.35} 0 0 0 0 0 {b*1.35} 0 0 0 0 0 {c*1.35} 0 0 0 0 0 1 0"/></filter>' for k,(a,b,c) in FLT.items())
    for f in sorted(set(fl.values())):
        s+=f'<pattern id="f{f}" width="1024" height="1024" patternUnits="userSpaceOnUse">{img(f"{TEX}/WW/Terrain/{f}.png",0,0,1024)}</pattern>'
        d=''.join(f'M{x*U} {y*U}h{U+.5}v{U+.5}h-{U+.5}z' for x,y in fl if fl[x,y]==f); s+=f'<path d="{d}" fill="url(#f{f})"/>'+(f'<path d="{d}" fill="{FT[f]}" style="mix-blend-mode:multiply"/>' if f in FT else '')
    sy={}; body={}
    for (x,y),w in wall.items():
        m=sum(k for k,c in ((1,(x,y-1)),(2,(x+1,y)),(4,(x,y+1)),(8,(x-1,y))) if c in wall or not(0<=c[0]<N and 0<=c[1]<N)); i=f's{w}{m}'
        if i not in sy: sy[i]=f'<symbol id="{i}" viewBox="10 10 60 60">{W.wall_cell(w,m)}</symbol>'
        body[w]=body.get(w,'')+f'<use href="#{i}" x="{x*U-.3}" y="{y*U-.3}" width="{U+.6}" height="{U+.6}"/>'
    isw=lambda c:c in wall or not(0<=c[0]<N and 0<=c[1]<N); fill={}
    for x in range(-1,N):   # 게임은 벽 2x2가 모이면 모서리를 윗면 색으로 채운다
        for y in range(-1,N):
            q=((x,y),(x+1,y),(x,y+1),(x+1,y+1))
            if all(map(isw,q)): w=next((wall[c] for c in q if c in wall),'Sooty'); fill[w]=fill.get(w,'')+f'<rect x="{(x+.74)*U}" y="{(y+.57)*U}" width="{.52*U}" height="{.56*U}" fill="{W.WALLS[w][0]}"/>'
    s+=''.join(sy.values())+''.join(f'<g {"filter=%surl(#w%s)%s"%(chr(34),w,chr(34)) if w in FLT else ""}>{b}</g>' for D in (body,fill) for w,b in D.items())
    s+=''.join(our('Door/OakIron_Icon',x*U,y*U,U) if not ((x,y-1) in wall and (x,y+1) in wall) else f'<g transform="rotate(90 {x*U+32} {y*U+32})">'+our('Door/OakIron_Icon',x*U,y*U,U)+'</g>' for x,y in door)
    I=[]
    for n,x,y,v in M.P:
        w,d,_,rot=W.B[n]; a,b=W.dims(v,w,d); q=BW.pad(n); I.append((y*U+b,our(f'Building/{n}'+('_'+W.VIEW[v] if rot else ''),x*U-q,y*U-q,a+2*q,b+2*q)))
    for i,n,ap,x,y,v,_ in M.NPC:
        if isinstance(i,str): z=C.RACES[i][1]*.75; I.append(((y+1)*U-6,f'<g transform="translate({(x+.5)*U-64*z} {(y+1)*U-104*z}) scale({z})">{C.race(i,v)}</g>'))
        else: I.append(((y+1)*U-6,pawn(ap,v,(x+.5)*U-48,(y+.5)*U-56,k=.75)))
    s+=''.join(g for _,g in sorted(I,key=lambda t:t[0]))
    # 어둑한 골목: 전체를 조금 낮추고 등불 주변만 되돌린다
    L=[(x+.5,y+.2,5.5) for n,x,y,v in M.P if n=='KA_StreetLamp']+[(x+W.B[n][0]/2,y+.6,4.6) for n,x,y,v in M.P if n in('Light_FloatingCandle','Light_JarFlame','Heat_Fireplace','KA_ShelfCandles')]+[(M.PCELL[0]+.5,M.PCELL[1]-.4,3.2)]
    s+='<radialGradient id="lg"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#d9c9ae"/><stop offset="1" stop-color="#8b8d9c"/></radialGradient><radialGradient id="lm"><stop offset="0" stop-color="#000"/><stop offset=".45" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
    s+=f'<mask id="dk"><rect width="{N*U}" height="{N*U}" fill="#fff"/>'+''.join(f'<circle cx="{x*U}" cy="{y*U}" r="{r*U}" fill="url(#lm)"/>' for x,y,r in L)+f'</mask><rect width="{N*U}" height="{N*U}" fill="#10121c" opacity=".42" mask="url(#dk)"/>'
    if label:
        s+=f'<rect width="{N*U}" height="{N*U}" fill="#f1ead8" opacity=".12"/>'
        q=lambda x,y,t,z=66,bg='#1c1815':f'<rect x="{x*U-len(t)*z*.47-20}" y="{y*U-z*.85}" width="{len(t)*z*.94+40}" height="{z*1.4}" rx="14" fill="{bg}" opacity=".9"/>'+T(x*U,y*U+z*.16,t,z,1,'middle','#f3ead2')
        for k,(c,*_) in M.ROOMS.items(): X=[x for x,_ in c]; s+=q((min(X)+max(X)+1)/2+LABEL.get(k,(0,0))[0],max(y for _,y in c)+1.55+LABEL.get(k,(0,0))[1],k,44)
        pt={n:(x+W.B[n][0]/2,y) for n,x,y,_ in M.P}; s+=''.join(q(pt[n][0],pt[n][1]+d,t,44,'#2f4a66') for n,d,t in (('KA_Portkey',2.6,'고정 포트키'),('KA_AlleyGate',-.9,'다이애건 앨리 방면'),('KA_QuestBoard',-1.1,'의뢰 게시판')))
        for i,n,ap,x,y,v,k in M.NPC:
            if k: s+=f'<circle cx="{x*U+76}" cy="{y*U-34}" r="36" fill="#b8892f" stroke="#1c1815" stroke-width="7"/>'+T(x*U+76,y*U-17,str(i),46,1,'middle','#1c1815')
    return s
def view(name,x,y,w,h,px,label=False,over=''): W_,H_=int(w*px),int(h*px); F.shoot(BW.svg(W_,H_,world(label)+over,f'{x*U} {y*U} {w*U} {h*U}'),W_,H_,f'{OUT}/{name}.png'); return name
def sheet():
    s=T(20,34,'녹턴 앨리 전용 에셋',22,1); x,y,row=20,60,0
    for n,t in K.T_.items():
        w,d,f,rot=W.B[n]; q=BW.pad(n); k=.9; vs='SE' if rot else 'S'; A=[W.dims(v,w,d) for v in vs]; ww=max(sum(a+2*q for a,_ in A)*k,120); hh=max(b+2*q for _,b in A)*k
        if x+ww>1580: x=20; y+=row+26; row=0
        ox=x
        for v,(a,b) in zip(vs,A): s+=our(f'Building/{n}'+('_'+W.VIEW[v] if rot else ''),ox,y+(0 if n not in() else 0),(a+2*q)*k,(b+2*q)*k); ox+=(a+2*q)*k
        s+=T(x+8,y+hh+6,t[0],13); x+=ww+8; row=max(row,hh)
    y+=row+40; s+=T(20,y,'벽과 바닥',15,1)+f'<svg x="20" y="{y+10}" width="320" height="128" viewBox="0 0 320 128">'+''.join(f'<svg x="{i*64}" y="{j*64}" width="64.4" height="64.4" viewBox="10 10 60 60">{W.wall_cell("Sooty",(8 if i else 0)|(2 if i<4 else 0)|(1 if j else 0)|(4 if j<1 else 0))}</svg>' for i in range(5) for j in range(2))+'</svg>'+T(20,y+158,'그을린 벽돌벽',13)
    for i,(k,l) in enumerate((('Cobble','젖은 자갈길'),('Grime','때 묻은 마루'),('Mud','진흙 뒷길'))): s+=f'<svg x="{380+i*280}" y="{y+10}" width="256" height="128" viewBox="0 0 256 128">{our("Terrain/"+k,0,0,1024)}</svg>'+T(380+i*280,y+158,l,13)
    return save('녹턴앨리_에셋',1600,int(y+180),s)
if __name__=='__main__':
    def fogs():
        k=.5; a=N*U; F.shoot(BW.svg(2440,1260,f'<rect width="2440" height="1260" fill="#8f8a72"/>'+''.join(T(20+i*1220,38,t,28,1)+f'<svg x="{20+i*1220}" y="54" width="1190" height="1190" viewBox="0 0 {a} {a}">{w}{fog(q)}</svg>' for w in [world()] for i,(t,q) in enumerate((('도착 직후: 골목만 보임',()),('보긴 앤 버크와 화이트 와이번에 들어간 뒤',('보긴 앤 버크','화이트 와이번')))))),2440,1260,f'{OUT}/녹턴앨리_시야.png'); return '녹턴앨리_시야'
    J=[fogs,lambda:view('녹턴앨리_예상화면',0,0,60,60,40),lambda:view('녹턴앨리_배치도',0,0,60,60,32,True),lambda:view('녹턴앨리_보긴앤버크',*[max(0,a-b) for a,b in zip(M.PLAN['보긴 앤 버크'][0],(6,3))],27,20,60),sheet]
    with ThreadPoolExecutor(3) as ex:
        for f in [ex.submit(j) for j in J]: print(f.result())
