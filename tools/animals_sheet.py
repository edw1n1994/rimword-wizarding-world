"""사용 생물 크기 비교 시트. 1칸 = 44px, 게임의 drawSize 그대로."""
import os,sys; sys.dont_write_bytecode=True  # 인자: 바닐라 PNG 폴더(dec)
import build_animals as A, build_wizard as W, build_forest as F, ww_sheets as SH
U=44; WD=1500; g=[]; x=20; y=70; row=0
T=lambda x,y,t,s=15,b=0,a='start':f'<text x="{x}" y="{y}" font-family="Apple SD Gothic Neo" font-size="{s}" font-weight="{700 if b else 400}" fill="#22251f" text-anchor="{a}">{t}</text>'
for ti,q in (('XX',lambda s:s['g']=='XX'),('XXX',lambda s:s['g']=='XXX'),('XXXX',lambda s:s['g']=='XXXX'),('희귀 방문 이벤트',lambda s:s['rare'])):
    g.append(T(20,y,ti,20,1)); y+=14; x=20; row=0
    for s in [None]+[s for s in A.L if q(s)]:
        d=1.5 if s is None else s['draw']; w=max(d*U,96)+10; h=d*U
        if x+w>WD-10: x=20; y+=row+44; row=0
        p=None if s is None else os.path.join(W.TEX,(s.get('tex') or f"WW/Animal/{s['n']}/{s['n']}")+'_east.png')
        g.append(('H',x,y,w,h) if s is None else ('I',p,x+(w-h)/2,y,h,s)); row=max(row,h); g[-1]=g[-1]+((x,w),); x+=w
    # 줄 바닥 맞춤은 하지 않고 위 맞춤
    y+=row+70
o=[]
for e in g:
    if isinstance(e,str): o.append(e)
    elif e[0]=='H': _,x,yy,w,h,_=e; o.append(f'<g transform="translate({x+(w-h)/2} {yy}) scale({h/128})">'+SH.pawn(('SchoolUniform','SchoolRobe_Gryffindor') if False else (),'E')+'</g>'+T(x+w/2,yy+h+16,'사람',13,0,'middle'))
    else: _,p,x,yy,h,s,(cx,cw)=e; o.append(SH.img(p,x,yy,h)+T(cx+cw/2,yy+h+16,s['ko'],13,0,'middle')+T(cx+cw/2,yy+h+31,f"전투력 {s['cp']}",11,0,'middle'))
svg=W.svg(WD,int(y),f'<rect width="100%" height="100%" fill="#a5a382"/>'+T(20,34,'사용 생물 크기 비교 (게임 안의 비율 그대로)',22,1)+SH.SKIN+''.join(o))
F.shoot(svg,WD,int(y),os.path.join(W.ROOT,'시안/위저딩월드_사용_생물.png')); print(WD,int(y))
