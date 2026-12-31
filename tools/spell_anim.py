"""주문 애니메이션 예상 영상. 사용: python3 spell_anim.py <dec 폴더> <작업 폴더>. 게임이 할 수 있는 동작(그림 이동, 회전, 확대, 투명도)만 쓴다."""
import math,os,sys
from concurrent.futures import ThreadPoolExecutor
import ww_sheets as S, build_forest as F, build_wizard as BW
WK=os.path.abspath(sys.argv[2]); os.makedirs(WK,exist_ok=True)
FPS,W,H,U,N=30,960,540,80,4; Y=342; CX,TX=236,736; TEX=os.path.abspath(BW.TEX)
u=lambda p:'file://'+p.replace(' ','%20')
CAST={'Wand':(['AurorCoat'],['Robe3','PointedHat'],''),'Stupefy':(['AurorCoat'],['Robe3','PointedHat'],'스투페파이!'),'Crucio':(['SchoolRobe_Slytherin','PointedHat'],['AurorCoat'],'크루시오!')}
def prep():
    J=[]
    for n,(a,b,_) in CAST.items():
        for k,ap in (('c',a),('t',b)): J.append((BW.svg(256,336,S.SKIN+S.pawn(ap,'E'),'0 -44 128 168'),256,336,f'{WK}/{n}_{k}.png'))
    room=S.room(0,0,14,9,'Castle','WornFlag',{'door':'OakIron','rug':[('HouseCarpet','#8a4a42',2,3,10,3)],'at':[('Decor_Armour',2,1.2,'S'),('Decor_Armour',11.6,1.2,'S'),('Shelf_Chained',3.4,1,'S'),('Shelf_Chained',9.2,1,'S'),('Heat_Fireplace',6,1,'S')]},(7,8),tint='#969288',wt='st')
    J.append((BW.svg(1440,810,'<filter id="st"><feColorMatrix values=".60 0 0 0 0 0 .58 0 0 0 0 0 .54 0 0 0 0 0 1 0"/></filter>'+room+'<rect width="2000" height="2000" fill="#c9c4cc" style="mix-blend-mode:multiply"/>','64 24 768 432'),1440,810,f'{WK}/bg.png'))
    with ThreadPoolExecutor(5) as ex: list(ex.map(lambda j:F.shoot(*j),J))
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def ph(t,a,b): return cl((t-a)/(b-a))
def tex(n,x,y,w,h=None,rot=0,o=1,add=True):
    h=h or w; return '' if o<=.01 else f'<image href="{u(TEX+"/WW/"+n+".png")}" x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" opacity="{o:.2f}" transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})" preserveAspectRatio="none" {"style=%smix-blend-mode:plus-lighter%s"%(chr(34),chr(34)) if add else ""}/>'
def pawn(p,x,y,rot=0,flip=False):
    k=120/128; return f'<ellipse cx="{x:.1f}" cy="{y+46-20*min(abs(rot)/84,1):.1f}" rx="{32+12*min(abs(rot)/84,1):.1f}" ry="9" opacity="{.28*(1-abs(rot)/90*.6):.2f}"/><g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({-k if flip else k} {k})"><image href="{u(f"{WK}/{p}.png")}" x="-64" y="-108" width="128" height="168"/></g>'
FIRE={'Wand':(.5,1.9),'Stupefy':(1.3,),'Crucio':(1.3,)}; LEN=dict.fromkeys(CAST,2.8)   # 평타 간격 1.4초는 결투용 지팡이 값
def frame(n,t):
    base=n=='Wand'; fly=.25 if base else .42; s=f'<image href="{u(WK+"/bg.png")}" width="{W}" height="{H}"/>'
    since=[t-f for f in FIRE[n] if t>=f]; dt=since[-1] if since else 9; k=(4 if base else 9)*math.exp(-dt*9)
    wr=(0 if base else -52*(1-ph(t,.25,.6)))-k*1.5; wx,wy=CX+34-k,Y+10; ar=math.radians(wr); tx,ty=wx+32*math.cos(ar),wy+32*math.sin(ar)
    s+=pawn(n+'_c',CX,Y)+pawn(n+'_t',TX,Y,0,True)+tex('Item/Wand_'+('Cursed' if n=='Crucio' else 'Duelling'),wx,wy,U,rot=wr,add=False); f=FIRE[n][0]
    if not base and .6<t<f: q=ph(t,.6,f); s+=tex(f'Mote/{n}_Charge',tx,ty,16+36*q,o=.4+.6*q)
    sx,ex,ey=wx+(58 if base else 84),TX-6,Y-2; hy=wy+(ey-wy)*min(dt/fly,1)
    if dt<fly: q=dt/fly; s+=tex(f'Projectile/{n}',sx+(ex-sx)*q-(20 if base else 44),hy,U*.8,U*(.8 if base else 1.6),rot=90)
    elif dt<fly+.16: q=(dt-fly)/.16; s+=tex(f'Mote/{n}_Impact',ex,ey,(34 if base else 52)*(.8+.4*q),o=1-q*q)
    if not base: q=ph(t,f-.05,f+.08)*(1-ph(t,f+.9,f+1.3)); s+=f'<text x="{CX}" y="{Y-92-14*ph(t,f,f+1.4):.1f}" text-anchor="middle" font-size="25" font-weight="700" fill="#fff" stroke="#1a1714" stroke-width="4" paint-order="stroke" opacity="{q:.2f}" font-family="Apple SD Gothic Neo,sans-serif">{CAST[n][2]}</text>'
    return s
def sheet(j):
    n,k=j; ims=''.join(f'<svg y="{i*H}" width="{W}" height="{H}" viewBox="126 98 720 405" style="isolation:isolate">{frame(n,(k*N+i)/FPS)}</svg>' for i in range(N) if k*N+i<round(LEN[n]*FPS)); F.shoot(BW.svg(W,H*N,ims),W,H*N,f'{WK}/{n}_{k:03d}.png')
if __name__=='__main__':
    prep(); J=[(n,k) for n in CAST for k in range(math.ceil(round(LEN[n]*FPS)/N))]
    with ThreadPoolExecutor(6) as ex: list(ex.map(sheet,J))
    print({n:round(LEN[n]*FPS) for n in CAST})
