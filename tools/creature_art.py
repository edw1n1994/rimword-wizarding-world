"""생물 그림(독자 디자인). 바닐라 동물 규격: 128px, 남/동/북, 다리는 생략하고 몸 전체를 윤곽선 하나로 묶는다."""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from forest_art import P,E,mass,uid
K='#14110f'; LW=3.0; BONE='#d3c9ae'; HORN='#b9a982'
def mul(c,k): return '#'+''.join(f'{max(0,min(255,int(int(c[i:i+2],16)*k))):02x}' for i in (1,3,5))
def limb(pts,w0,w1):
    """매끈하게 휘고 양 끝이 둥근 가지."""
    n=12*(len(pts)-1); q=[]; L=[]; Rr=[]
    for k in range(n+1):
        t=k/12; i=min(int(t),len(pts)-2); u=t-i; p0=pts[max(i-1,0)]; p1=pts[i]; p2=pts[i+1]; p3=pts[min(i+2,len(pts)-1)]
        q.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3) for a,b,c,d in zip(p0,p1,p2,p3)))
    for k,(x,y) in enumerate(q):
        a=q[max(k-1,0)]; b=q[min(k+1,n)]; dx,dy=b[0]-a[0],b[1]-a[1]; m=math.hypot(dx,dy) or 1; w=(w0+(w1-w0)*k/n)/2
        L.append((x-dy/m*w,y+dx/m*w)); Rr.append((x+dy/m*w,y-dx/m*w))
    f=lambda ps:'L'.join(f'{x:.1f} {y:.1f}' for x,y in ps)
    return f'M{f(L)}A{w1/2:.1f} {w1/2:.1f} 0 0 0 {f(Rr[::-1])}A{w0/2:.1f} {w0/2:.1f} 0 0 0 {L[0][0]:.1f} {L[0][1]:.1f}Z'
def el(x,y,a,b,r=0):
    c,s=math.cos(math.radians(r)),math.sin(math.radians(r)); q=lambda u,v:f'{x+u*c-v*s:.1f} {y+u*s+v*c:.1f}'
    return f'M{q(-a,0)}A{a:.1f} {b:.1f} {r} 1 1 {q(a,0)}A{a:.1f} {b:.1f} {r} 1 1 {q(-a,0)}Z'
def poly(*p): return 'M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in p)+'Z'
def M(ds,c,inner='',w=LW,sh=True):
    """몸 덩어리 하나. 아래쪽 어두운 면은 그라데이션 하나로만 준다."""
    if isinstance(ds,str): ds=[ds]
    i=uid(); return (f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="50" x2="0" y2="104"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{mul(c,.72)}"/></linearGradient>'+mass(ds,f'url(#{i})',K,w,inner)) if sh else mass(ds,c,K,w,inner)
def flip(s,x=64): return f'<g transform="translate({2*x} 0) scale(-1 1)">{s}</g>'
def both(s): return s+flip(s)
def rot(s,a,x,y): return f'<g transform="rotate({a} {x} {y})">{s}</g>'
def eye(x,y,r=1.9,c='#111'): return E(x,y,r,r*1.15,c)
def eyes(x,y,d,r=1.9,c='#111'): return eye(x-d,y,r,c)+eye(x+d,y,r,c)
def line(d,c=K,w=1.8,o=1): return P(d,'none',c,w,o)
# ------------------------------------------------------------- 날개, 뿔, 귀, 꼬리
def wing_e(kind,c,x,y,k=1):
    if kind=='feather': d=f'M{x+8*k} {y+4}Q{x+6*k} {y-26*k} {x-22*k} {y-42*k}Q{x-25*k} {y-32*k} {x-31*k} {y-30*k}Q{x-30*k} {y-22*k} {x-35*k} {y-18*k}Q{x-30*k} {y-10*k} {x-32*k} {y-5*k}Q{x-18*k} {y+8*k} {x+8*k} {y+4}Z'
    else: d=f'M{x+7*k} {y+3}L{x-6*k} {y-36*k}L{x-36*k} {y-28*k}Q{x-27*k} {y-22*k} {x-30*k} {y-11*k}Q{x-20*k} {y-14*k} {x-18*k} {y-1}Q{x-8*k} {y-6*k} {x+7*k} {y+3}Z'
    s=M(d,c,sh=False)
    return s+(line(f'M{x+2*k} {y-2}L{x-6*k} {y-34*k}M{x+2*k} {y-2}L{x-29*k} {y-12*k}',mul(c,.6),1.6) if kind=='bat' else line(f'M{x-27*k} {y-19*k}L{x-6*k} {y-10*k}',mul(c,.7),1.8))
def wing_s(kind,c,x,y,k=1):   # 오른쪽 날개. both()로 뒤집어 쓴다
    if kind=='feather': d=f'M{x} {y}Q{x+12*k} {y-26*k} {x+44*k} {y-24*k}Q{x+41*k} {y-15*k} {x+43*k} {y-9*k}Q{x+36*k} {y-5*k} {x+35*k} {y+2*k}Q{x+27*k} {y+3*k} {x+24*k} {y+11*k}Q{x+10*k} {y+16*k} {x} {y+12*k}Z'
    else: d=f'M{x} {y}L{x+16*k} {y-27*k}L{x+46*k} {y-15*k}Q{x+36*k} {y-10*k} {x+37*k} {y+3*k}Q{x+27*k} {y-3*k} {x+22*k} {y+9*k}Q{x+13*k} {y+2*k} {x} {y+12*k}Z'
    return M(d,c,sh=False)+(line(f'M{x+2} {y+3}L{x+16*k} {y-25*k}M{x+2} {y+3}L{x+36*k} {y+1*k}',mul(c,.6),1.6) if kind=='bat' else '')
def horns(k,v,x,y,r,c=HORN):
    if not k: return ''
    q=lambda d:M(d,c,w=2,sh=False)
    if v=='E':
        return {'one':q(poly((x-1,y-r+1),(x+15,y-r-23),(x+6,y-r+3))),'nose':q(poly((x+r+1,y-3),(x+r+19,y-25),(x+r+11,y+1))),'bull':q(limb([(x-1,y-r+3),(x+8,y-r-6),(x+18,y-r-10)],6,1.5)),'back':q(limb([(x-2,y-r+3),(x-10,y-r-9),(x-22,y-r-12)],6,1.5)),'antler':q(limb([(x-2,y-r+3),(x-4,y-r-12),(x+3,y-r-24)],4,2))+q(limb([(x-3,y-r-9),(x+8,y-r-15)],3.4,1.5)),'long':q(limb([(x+2,y-r+3),(x+14,y-r-10),(x+30,y-r-10)],6,1.5)),'small':q(poly((x-5,y-r+2),(x-6,y-r-8),(x+1,y-r+1)))}[k]
    R={'one':poly((x-3.5,y-r+3),(x,y-r-21),(x+3.5,y-r+3)),'nose':poly((x-4,y+r*.5),(x,y-r-8),(x+4,y+r*.5)),'bull':limb([(x+r*.5,y-r+4),(x+r+8,y-r),(x+r+12,y-r-12)],6,1.5),'back':limb([(x+r*.4,y-r+4),(x+r*.8,y-r-8),(x+r+9,y-r-12)],6,1.5),'antler':limb([(x+4,y-r+3),(x+11,y-r-10),(x+10,y-r-23)],4,2),'long':limb([(x+r*.5,y-r+4),(x+r+5,y-r-9),(x+r+4,y-r-23)],6,1.5),'small':poly((x+2,y-r+2),(x+7,y-r-8),(x+8,y-r+3))}[k]
    return q(R) if k in('one','nose') else q(R)+flip(q(R),x)
def ears(k,v,x,y,r):
    if not k: return []
    if v=='E': return {'cat':[poly((x-8,y-r*.55),(x-6,y-r-8),(x+2,y-r+1))],'long':[limb([(x-4,y-r+3),(x-9,y-r-9),(x-14,y-r-20)],8,4)],'round':[el(x-5,y-r+1,5.5,5.5)],'horse':[poly((x-6,y-r+3),(x-5,y-r-9),(x+2,y-r+1))],'droop':[el(x-6,y+1,5,10,12)],'bat':[poly((x-9,y),(x-16,y-r-9),(x+1,y-r+2))],'elf':[poly((x-3,y-3),(x-24,y-10),(x-5,y+6))]}[k]
    a={'cat':poly((x+2,y-r+1),(x+r*.75,y-r-8),(x+r-.5,y-r*.3)),'long':limb([(x+4,y-r+3),(x+8,y-r-9),(x+11,y-r-19)],8,4),'round':el(x+r*.8,y-r*.7,5.5,5.5),'horse':poly((x+2,y-r+2),(x+6,y-r-9),(x+9,y-r+4)),'droop':el(x+r,y+2,4.5,10,-10),'bat':poly((x+3,y-r+2),(x+r+9,y-r-10),(x+r,y+2)),'elf':poly((x+r-3,y-5),(x+r+17,y-10),(x+r-2,y+6))}[k]
    b={'cat':poly((x-2,y-r+1),(x-r*.75,y-r-8),(x-r+.5,y-r*.3)),'long':limb([(x-4,y-r+3),(x-8,y-r-9),(x-11,y-r-19)],8,4),'round':el(x-r*.8,y-r*.7,5.5,5.5),'horse':poly((x-2,y-r+2),(x-6,y-r-9),(x-9,y-r+4)),'droop':el(x-r,y+2,4.5,10,10),'bat':poly((x-3,y-r+2),(x-r-9,y-r-10),(x-r,y+2)),'elf':poly((x-r+3,y-5),(x-r-17,y-10),(x-r+2,y+6))}[k]
    return [a,b]
def tails(k,v,x,y,c,c2):
    """동쪽은 왼쪽으로, 남쪽은 위로, 북쪽은 아래로 뻗는다."""
    if not k: return ''
    t=lambda d,q=c:M(d,q,sh=False); u=-1 if v=='S' else 1
    if v=='E':
        L={'thin':lambda:t(limb([(x+4,y),(x-10,y-2),(x-19,y-14)],5,2.5)),'tuft':lambda:t(limb([(x+4,y),(x-10,y+1),(x-17,y-14)],5,3))+t(el(x-18,y-18,5,7,-15),c2),'horse':lambda:t(limb([(x+6,y-6),(x-8,y-2),(x-10,y+25)],9,4),c2),'bush':lambda:t(limb([(x+6,y),(x-10,y-4),(x-24,y+3)],10,3) if c2==c else el(x-9,y-4,16,7.5,18),c2),'fork':lambda:t(limb([(x+6,y),(x-9,y-3),(x-16,y-15)],5,3),c2)+t(limb([(x+6,y+1),(x-11,y+1),(x-22,y-7)],5,3),c2),'spike':lambda:t(limb([(x+10,y),(x-10,y+6),(x-23,y-7)],13,3))+t(poly((x-20,y-3),(x-31,y-15),(x-17,y-15)),c2),'sting':lambda:t(limb([(x+6,y),(x-15,y-8),(x-8,y-36),(x+8,y-36)],10,6))+t(poly((x+5,y-41),(x+19,y-32),(x+5,y-31)),c2),'stub':lambda:t(el(x-1,y-5,5,5),c2),'thick':lambda:t(limb([(x+12,y),(x-10,y+6),(x-28,y+8)],17,2)),'snake':lambda:t(limb([(x+5,y),(x-12,y-2),(x-8,y-22),(x-18,y-27)],6,5),c2),'fish':lambda:t([limb([(x+8,y),(x-12,y+5),(x-21,y-7)],16,6),poly((x-17,y-3),(x-35,y-10),(x-20,y-25))],c2)}
    else:
        L={'thin':lambda:t(limb([(x,y),(x+4,y+u*11),(x+1,y+u*21)],5,2.5)),'tuft':lambda:t(limb([(x,y),(x+3,y+u*13)],5,3))+t(el(x+3,y+u*18,5,7),c2),'horse':lambda:t(limb([(x,y-u*4),(x,y+u*10),(x+3,y+u*20)],9,5),c2),'bush':lambda:t(el(x,y+u*11,6.5,13),c2),'fork':lambda:t(limb([(x,y),(x-3,y+u*8),(x-9,y+u*18)],5,3),c2)+t(limb([(x,y),(x+3,y+u*8),(x+9,y+u*18)],5,3),c2),'spike':lambda:t(limb([(x,y-u*4),(x,y+u*19)],11,3))+t(poly((x-6,y+u*17),(x,y+u*30),(x+6,y+u*17)),c2),'sting':lambda:t(limb([(x,y),(x+4,y+u*15),(x,y+u*24)],10,6))+t(poly((x-5,y+u*22),(x,y+u*34),(x+5,y+u*22)),c2),'stub':lambda:t(el(x,y+u*2,5,5),c2),'thick':lambda:t(limb([(x,y-u*6),(x,y+u*12),(x,y+u*28)],15,2)),'snake':lambda:t(limb([(x,y),(x+7,y+u*9),(x-1,y+u*20)],6,5),c2),'fish':lambda:t([limb([(x,y-u*5),(x,y+u*18)],14,6),poly((x-13,y+u*25),(x,y+u*13),(x+13,y+u*25))],c2)}
    return L[k]()
# ------------------------------------------------------------- 네발짐승
def quad(v,c,l=30,h=16,nk=(12,-16),hr=10,sn=7,ear=None,horn=None,tail=None,c2=None,wing=None,wc=None,head=None,mane=None,mark=None,ec='#111',hc=HORN,face=None,fat=1.0,y=76,pre=None,post=None,snc=None,six=False):
    c2=c2 or mul(c,.6); hd=head or c; wc=wc or mul(c,.8)
    if v=='E':
        bx=57; hx,hy=bx+l*.8+nk[0],y+nk[1]; body=[el(bx,y,l,h),el(bx-l*.6,y+h*.72,l*.27,h*.55),el(bx+l*.6,y+h*.72,l*.25,h*.55)]+([el(bx,y+h*.72,l*.2,h*.55)] if six else [])
        neck=limb([(bx+l*.55,y-h*.05),(bx+l*.8+nk[0]*.35,y+nk[1]*.45),(hx-hr*.15,hy+hr*.15)],h*1.55,hr*1.35)
        hd_=[el(hx,hy,hr,hr*.88),el(hx+hr*.75,hy+hr*.28,sn,hr*.58)]+ears(ear,v,hx,hy,hr)
        A=dict(v=v,hx=hx,hy=hy,hr=hr,bx=bx,by=y,l=l,h=h)
        s=(pre(A) if pre else '')+tails(tail,v,bx-l*.92,y-h*.25,c,c2)
        if head: s+=M(body+[neck],c,mark(A) if mark else '')+(M(el(hx-hr*.5,hy+2,hr*1.25,hr*1.45),mane,sh=False) if mane else '')+M(hd_,head)
        else: s+=(M(limb([(bx+l*.35,y-h*.75),(bx+l*.6+nk[0]*.2,y+nk[1]*.75),(hx-hr*.5,hy-hr*.55)],9,8),mane,sh=False) if mane else '')+M(body+[neck]+hd_,c,mark(A) if mark else '')
        s+=(E(hx+hr*.95,hy+hr*.35,sn*.55,hr*.35,snc) if snc else '')+eye(hx+hr*.3,hy-hr*.12,hr*.17+.4,ec)+horns(horn,v,hx,hy,hr,hc)+(wing_e(wing,wc,bx+l*.25,y-h*.5) if wing else '')
        return s+(face(A) if face else '')+(post(A) if post else '')
    w=h*1.02*fat; H=l*.72+6; A=dict(v=v,bx=64,by=y-2,l=w,h=H,hr=hr)
    body=[el(64,y-2,w,H),el(64-w*.5,y-2+H*.72,w*.42,H*.34),el(64+w*.5,y-2+H*.72,w*.42,H*.34)]
    hy=(y-H*.15+min(8,-nk[1]*.0)) if v=='S' else y-H-hr*.35+max(nk[1],-20)*.35; hx=64; A.update(hx=hx,hy=hy)
    wg=both(wing_s(wing,wc,64+w*.45,y-H*.45)) if wing else ''
    if v=='S':
        hd_=[el(hx,hy,hr,hr*.95),el(hx,hy+hr*.75,hr*.62,sn*.85)]+ears(ear,v,hx,hy,hr)
        s=(pre(A) if pre else '')+tails(tail,v,64,y-2-H*.9,c,c2)+wg+M(body,c,mark(A) if mark else '')+(M(el(hx,hy+2,hr*1.55,hr*1.6),mane,sh=False) if mane else '')+M(hd_,hd,w=2.3)+(E(hx,hy+hr*.95,hr*.4,sn*.42,snc) if snc else E(hx,hy+hr*.75+sn*.5,2.4,1.5,'#1c1815'))+eyes(hx,hy-hr*.05,hr*.45,hr*.16+.4,ec)
        return s+horns(horn,v,hx,hy,hr,hc)+(face(A) if face else '')+(post(A) if post else '')
    hd_=[el(hx,hy,hr,hr*.95)]+ears(ear,v,hx,hy,hr); nq=limb([(64,y-H*.5),(64,hy)],w*1.3,hr*1.4)
    s=(pre(A) if pre else '')+horns(horn,v,hx,hy,hr,hc)
    s+=(M(hd_,hd)+(M(el(hx,hy+3,hr*1.4,hr*1.5),mane,sh=False) if mane else '')+M(body,c,mark(A) if mark else '')) if head else M(body+[nq]+hd_,c,(mark(A) if mark else ''))+(M(limb([(64,hy-2),(64,y-H*.25)],6,5),mane,w=1.8,sh=False) if mane else '')
    return s+wg+tails(tail,v,64,y-2+H*.55,c,c2)+(post(A) if post else '')
# ------------------------------------------------------------- 새
def bird(v,c,r=20,belly=None,beak=HORN,tail=16,tc=None,crest=None,wc=None,spread=False,long=0,bk=9,hr=None,y=74,ec='#111',post=None):
    tc=tc or mul(c,.75); wc=wc or mul(c,.82); hr=hr or r*.52; s=''
    if v=='E':
        hx,hy=62+r*.85,y-r*.95-long*.6; body=[el(60,y,r*1.15,r*.85,-14),limb([(60+r*.5,y-r*.2),(hx-1,hy)],r*1.1,hr*1.5),el(hx,hy,hr,hr*.95)]
        s+=M(limb([(60-r*.6,y),(60-r-tail*.5,y+2),(60-r-tail,y+tail*.35)],r*.6,r*.42),tc,sh=False)+(crest_e(crest,hx,hy,hr) if crest else '')+M(poly((hx+hr*.6,hy-3),(hx+hr+bk,hy+2),(hx+hr*.6,hy+5)),beak,w=2,sh=False)
        s+=M(body,c,E(62+r*.55,y+r*.45,r*.8,r*.7,belly) if belly else '')+eye(hx+hr*.25,hy-1,hr*.17+.5,ec)
        s+=wing_e('feather',wc,58,y-r*.2,r/24) if spread else M(f'M{60+r*.35} {y-r*.35}Q{60-r*.3} {y-r*.7} {60-r*1.2} {y+r*.25}Q{60-r*.1} {y+r*.75} {60+r*.35} {y-r*.35}Z',wc,w=2,sh=False)
    else:
        hy=y-r*1.02-long*.5; body=[el(64,y,r*.95,r*1.05),limb([(64,y-r*.4),(64,hy)],r*1.1,hr*1.5),el(64,hy,hr,hr)]; wg=both(wing_s('feather',wc,64+r*.5,y-r*.35,r/24)) if spread else both(M(el(64+r*.86,y+r*.05,r*.34,r*.85,-8),wc,w=2.2,sh=False)); tl=M(limb([(64,y),(64,y+(r+tail)*(1 if v=='N' else -1))],r*.7,r*.55),tc,sh=False)
        if v=='S': s+=(tl if tail>18 else '')+(crest_s(crest,64,hy,hr) if crest else '')+wg+M(body,c,E(64,y+r*.35,r*.6,r*.75,belly) if belly else '')+M(poly((64-hr*.4,hy+1),(64+hr*.4,hy+1),(64,hy+3+bk*.7)),beak,w=1.8,sh=False)+eyes(64,hy-1.5,hr*.5,hr*.17+.5,ec)
        else: s+=(crest_s(crest,64,hy,hr) if crest else '')+wg+M(body,c)+tl
    return s+(post(v,64 if v!='E' else 62+r*.85,hy,hr) if post else '')
def crest_e(c,x,y,r): return M(limb([(x-1,y-r+3),(x-7,y-r-8),(x-17,y-r-9)],6,2),c,w=2,sh=False)
def crest_s(c,x,y,r): return both(M(limb([(x+1,y-r+3),(x+6,y-r-7),(x+11,y-r-10)],5,2),c,w=2,sh=False))
# ------------------------------------------------------------- 뱀
def snake(v,c,w=12,hr=8,belly=None,heads=1,horn=None,ec='#111',mark=None,wing=None,legs=None,crest=None,hc=HORN,tc=None,frill=None):
    if v=='E': pts=[(12,92),(30,100),(52,90),(74,99),(86,86),(82,66),(84,46)]; hx,hy=90,40
    elif v=='S': pts=[(70,18),(52,28),(62,42),(78,54),(56,68),(62,86)]; hx,hy=64,92
    else: pts=[(58,112),(78,100),(66,86),(50,72),(74,56),(64,36)]; hx,hy=64,30
    s=(both(wing_s(wing,mul(c,.7),66,62,.95)) if wing and v!='E' else '')
    s+=M(limb(pts,w*.35,w),tc or c,mark(v) if mark else '')
    H=[0] if heads==1 else [-13,0,13]; q=''
    for i,o in enumerate(H):
        x,y=(hx-o*.7 if v=='E' else hx+o),(hy+abs(o)*.3+(o*.75 if v=='E' else 0))
        if heads>1: q+=M(limb([pts[-2] if v!='E' else (82,72),(x-(4 if v=='E' else 0),y)],w*.8,w*.7),c)
        if frill: q+=M(el(x-4 if v=='E' else x,y,hr*1.5,hr*1.6),frill,sh=False)
        q+=horns(horn,v,x,y,hr,hc)+M([el(x,y,hr,hr*.82 if v=='E' else hr*1.12),el(x+hr*.7,y+1.5,hr*.7,hr*.5)] if v=='E' else [el(x,y,hr,hr*1.12)],c)
        if crest: q+=M(limb([(x-2,y-hr+2),(x-3 if v=='E' else x,y-hr-10)],5,2),crest,w=2,sh=False)
        if v=='E': q+=eye(x+hr*.35,y-1.5,1.9,ec)
        if v=='S': q+=eyes(x,y+hr*.2,hr*.5,1.9,ec)
    return s+q+(wing_e(wing,mul(c,.7),78,78,.95) if wing and v=='E' else '')
# ------------------------------------------------------------- 두 발로 서는 것
def man(v,c,cloth=None,w=17,h=25,hr=14,ear=None,horn=None,hair=None,beard=None,hat=None,arm=0,ec='#111',nose=0,wing=None,wc='#a9b7b3',tail=None,c2=None,er=2,y=78,snout=0,post=None,pre=None,belly=None,feet=True,wk='feather'):
    b=cloth or c; hy=y-h-hr*.45; W=w*(.86 if v=='E' else 1); fx=3 if v=='E' else 0; A=dict(v=v,x=64+fx,hy=hy,hr=hr,y=y,w=W,h=h)
    s=(pre(A) if pre else '')+(tails(tail,v,64-(W*.7 if v=='E' else 0),y+h*(.5 if v!='S' else -.6),c,c2 or c) if tail and v!='N' else '')
    if wing: s+=both(wing_s(wk,wc,64+W*.3,y-h*.55,.8)) if v=='S' else ''
    ar=[]
    if arm: ar=[limb([(64+W*.65,y-h*.45),(64+W+5,y+arm*.35),(64+W+1,y+arm)],8.5,7.5)]; ar=ar+([limb([(64-W*.65,y-h*.45),(64-W-5,y+arm*.35),(64-W-1,y+arm)],8.5,7.5)] if v!='E' else [])
    body=[f'M{64-W*.62:.1f} {y-h:.1f}Q{64-W*1.12:.1f} {y-h*.5:.1f} {64-W:.1f} {y+h*.35:.1f}Q{64-W*.8:.1f} {y+h:.1f} {64-W*.15:.1f} {y+h*.92:.1f}H{64+W*.15:.1f}Q{64+W*.8:.1f} {y+h:.1f} {64+W:.1f} {y+h*.35:.1f}Q{64+W*1.12:.1f} {y-h*.5:.1f} {64+W*.62:.1f} {y-h:.1f}Z']
    if ar and v!='E': s+=M(ar,c)
    s+=M(body,b,E(64+fx,y+h*.2,W*.62,h*.6,belly) if belly and v!='N' else '')
    if ar and v=='E': s+=M([limb([(64,y-h*.4),(70,y+arm*.3),(72,y+arm)],8.5,7.5)],c)
    x=64+fx; hd=[el(x,hy,hr,hr*.98)]+ears(ear,v,x,hy,hr)
    if nose and v=='E': hd.append(poly((x+hr*.6,hy-3),(x+hr+nose,hy+4),(x+hr*.6,hy+6)))
    if snout and v=='E': hd.append(el(x+hr*.8,hy+hr*.3,snout,hr*.45))
    s+=horns(horn,v,x,hy,hr)+M(hd,c)
    if hair: s+=M((f'M{x-hr-1} {hy+3}Q{x-hr-2} {hy-hr-3} {x} {hy-hr-2}Q{x+hr+2} {hy-hr-3} {x+hr+1} {hy+3}Q{x+hr*.5} {hy-hr*.4} {x} {hy-hr*.5}Q{x-hr*.5} {hy-hr*.4} {x-hr-1} {hy+3}Z' if v=='S' else el(x,hy-1,hr+1,hr) if v=='N' else f'M{x+hr*.7} {hy-hr*.6}Q{x} {hy-hr*1.4} {x-hr} {hy-hr*.5}Q{x-hr-4} {hy+hr*.6} {x-hr*.6} {hy+hr}Q{x-hr*.4} {hy} {x+hr*.7} {hy-hr*.6}Z'),hair,w=2.2,sh=False)
    if v=='S':
        if snout: s+=M(el(x,hy+hr*.5,snout*.75,snout*.6),c,w=1.6)+E(x,hy+hr*.35,2.4,1.6,'#1c1815')
        s+=eyes(x,hy-1 if snout else hy+1,hr*.42,er,ec)+(E(x,hy+4+nose*.35,2.6,2+nose*.25,mul(c,.72)) if nose else '')
    if v=='E': s+=eye(x+hr*.45,hy-1,er,ec)
    if beard and v!='N': s+=M(f'M{x-hr*(.75 if v=="S" else -.1)} {hy+hr*.3}Q{x+(0 if v=="S" else hr*.6)} {hy+hr*.8} {x+hr*.85} {hy+hr*.3}L{x+(0 if v=="S" else hr*.6)} {hy+hr*2}Z',beard,w=2,sh=False)
    if hat: s+=M([f'M{x-hr-2} {hy-hr*.35}Q{x-hr*.4} {hy-hr*1.5} {x+(-8 if v=="E" else 5)} {hy-hr*2.1}Q{x+hr*.7} {hy-hr*1.2} {x+hr+2} {hy-hr*.35}Q{x} {hy-hr*.75} {x-hr-2} {hy-hr*.35}Z'],hat,sh=False)
    if wing and v!='S': s+=both(wing_s(wk,wc,64+W*.1,y-h*.55,.8)) if v=='N' else wing_e(wk,wc,62,y-h*.3,.75)
    if tail and v=='N': s+=tails(tail,v,64,y+h*.5,c,c2 or c)
    return s+(post(A) if post else '')
# ------------------------------------------------------------- 물고기, 벌레
def fish(v,c,l=28,h=14,fin=None,belly=None,ec='#111',post=None,tail=1):
    fin=fin or mul(c,.7)
    if v=='E': s=M([poly((64-l*.7,72),(64-l-14*tail,72-13*tail),(64-l-9*tail,72),(64-l-14*tail,72+13*tail)),poly((52,72-h+3),(60,72-h-11),(74,72-h+3))],fin,sh=False)+M(el(64,72,l,h),c,E(66,72+h*.75,l,h*.6,belly) if belly else '')+eye(64+l*.62,69,2.2,ec)
    else:
        u=1 if v=='S' else -1; s=M(poly((64,72-u*l*.7),(64-9*tail,72-u*(l+13*tail)),(64,72-u*(l+8*tail)),(64+9*tail,72-u*(l+13*tail))),fin,sh=False)+both(M(poly((64+h*.6,70),(64+h+11,72-u*9),(64+h*.6,72+u*9)),fin,sh=False))+M(el(64,72,h*.85,l),c)+(eyes(64,72+l*.6,h*.55,2.2,ec) if v=='S' else '')
    return s+(post(v) if post else '')
def bug(v,c,l=16,h=10,wc='#b9c4c0',wings=1,legs=3,lc=None,sting=None,head=None,hr=7,ec='#111',leglen=13,stripe=None,wr=(16,7)):
    lc=lc or mul(c,.7); hc=head or c; st=lambda f:f if stripe else ''
    if v=='E':
        s=''.join(M(limb([(58+i*9,76),(55+i*11,84),(53+i*12,76+leglen)],4,2.5),lc,w=1.8,sh=False) for i in range(legs)); s+=(M(poly((64-l+2,70),(64-l-14,78),(64-l+2,79)),sting,w=2,sh=False) if sting else '')
        s+=M(el(62,74,l,h),c,''.join(E(62-l*.5+i*l*.5,74,2.4,h,stripe) for i in range(3)) if stripe else '')+M(el(64+l+hr*.3,72,hr,hr),hc)+eye(66+l+hr*.4,71,2.2,ec)
        return s+(M(el(54,74-h-wr[1]*.8,wr[0],wr[1],22),wc,w=2.2,sh=False)+(M(el(66,72-h-wr[1]*.9,wr[0]*.8,wr[1]*.8,-35),wc,w=2.2,sh=False) if wings>1 else '') if wings else '')
    u=1 if v=='S' else -1; s=''.join(both(M(limb([(64+h*.6,72+(i-1)*8),(64+h+7,70+(i-1)*10),(64+h+leglen*.8,78+(i-1)*13)],4,2.5),lc,w=1.8,sh=False)) for i in range(legs)); s+=(M(poly((60,74-u*l),(64,74-u*(l+15)),(68,74-u*l)),sting,w=2,sh=False) if sting else '')
    b=M(el(64,74,h,l),c,''.join(E(64,74-l*.5+i*l*.5,h,2.4,stripe) for i in range(3)) if stripe else ''); hd=M(el(64,74+u*(l+hr*.2),hr,hr),hc)+(eyes(64,75+l+hr*.2,hr*.5,2,ec) if v=='S' else ''); wg=both(M(el(64+h+wr[0]*.6,68-u*3,wr[0],wr[1],-24*u),wc,w=2.2,sh=False)+(M(el(64+h+wr[0]*.45,80-u*3,wr[0]*.8,wr[1]*.8,20*u),wc,w=2.2,sh=False) if wings>1 else '')) if wings else ''
    return s+(wg+hd+b if v=='N' else wg+b+hd)
def spider(v,c,r=20,hr=11,legs=4,lc=None,ec='#111',ne=3):
    lc=lc or mul(c,.8); s=''
    for i in range(legs):
        a=-26+i*52/(legs-1)
        s+=M(limb([(64,72),(96,60+a*.65),(112,78+a)],7,3),lc,sh=False)+M(limb([(64,72),(32,60+a*.65),(16,78+a)],7,3),lc,sh=False)
    if v=='E': return s+M(el(54,68,r*1.05,r*.9),c)+M(el(79,75,hr,hr*.92),c)+''.join(eye(82+i*3.4,72+i*1.6,1.7,ec) for i in range(2))
    hd=M(el(64,84 if v=='S' else 50,hr,hr*.9),c)+(''.join(eye(64+(i-(ne-1)/2)*4.6,85+abs(i-(ne-1)/2),1.7,ec) for i in range(ne)) if v=='S' else ''); b=M(el(64,64 if v=='S' else 72,r,r*.95),c)
    return s+(b+hd if v=='S' else hd+b)
# ------------------------------------------------------------- 무늬
def stripes(c,n=4): return lambda A:''.join((E(A['bx']-A['l']*.75+i*A['l']*1.5/(n-1),A['by']-A['h']*.7,2.6,A['h']*.75,c) if A['v']=='E' else E(A['bx'],A['by']-A['h']*.8+i*A['h']*1.5/(n-1),A['l'],2.4,c)) for i in range(n))
def spots(c,r=3.4): return lambda A:''.join(E(A['bx']+x*A['l'],A['by']+z*A['h'],r,r*.85,c) for x,z in ((-.6,-.35),(-.2,.1),(.15,-.5),(.45,.05),(-.5,.45),(.1,.55)))
def under(c): return lambda A:E(A['bx'],A['by']+A['h']*.95,A['l']*.95,A['h']*.62,c) if A['v']=='E' else ''
def spines(c,n=5,k=9):
    def f(A):
        if A['v']=='E': return ''.join(M(poly((A['bx']-A['l']*.8+i*A['l']*1.45/(n-1)-4,A['by']-A['h']*.72),(A['bx']-A['l']*.8+i*A['l']*1.45/(n-1)-3,A['by']-A['h']-k),(A['bx']-A['l']*.8+i*A['l']*1.45/(n-1)+5,A['by']-A['h']*.72)),c,w=1.8,sh=False) for i in range(n))
        return ''
    def g(A): return ''.join(M(poly((60,A['by']-A['h']*.6+i*A['h']*1.2/(n-1)+4),(64,A['by']-A['h']*.6+i*A['h']*1.2/(n-1)-7),(68,A['by']-A['h']*.6+i*A['h']*1.2/(n-1)+4)),c,w=1.6,sh=False) for i in range(n)) if A['v']=='N' else ''
    return f,g
def dragon(v,c,wc=None,horn='back',hc=HORN,sp=None,spk=8,tail='spike',eyec='#d8b04a',l=33,h=17,belly=None,mark=None):
    f,g=spines(sp or mul(c,.55),5,spk); return quad(v,c,l=l,h=h,nk=(14,-27),hr=10,sn=10,horn=horn,hc=hc,tail=tail,c2=sp or mul(c,.55),wing='bat',wc=wc or mul(c,.78),ec=eyec,pre=f,post=g,mark=mark or (under(belly) if belly else None),y=82)
def furry(v,c,x,y,a,b,n=14,k=5):   # 털이 삐죽한 둥근 몸
    pts=[]
    for i in range(n*2): t=math.pi*i/n; q=1 if i%2 else 1+k/max(a,b); pts.append((x+a*q*math.cos(t),y+b*q*math.sin(t)))
    return poly(*pts)
# ------------------------------------------------------------- 개별 그림
def ashwinder(v): return snake(v,'#a7a49c',w=8,hr=6.5,ec='#d9502e')
def bowtruckle(v):
    c='#6f5a3c'; x=64; tw=lambda *p,w=5:limb(list(p),w,2)
    return M([tw((x,100),(x-1,70),(x,42),w=11),tw((x,64),(x+16,54),(x+23,38)),tw((x,64),(x-16,56),(x-22,42)),tw((x,94),(x+9,108)),tw((x,94),(x-9,108)),tw((x,46),(x+7,28)),tw((x,46),(x-6,26)),el(x,48,8,10)],c)+('' if v=='N' else eyes(x+(3 if v=='E' else 0),48,3.2,1.8))+M(el(x+25,35,6,3.6,-40),'#6f8a4c',w=2,sh=False)
def bundimun(v): return M([el(64,84,30,13),el(47,76,12,9),el(78,75,14,10)],'#7c8a4d',E(50,86,5,3,'#5a6637')+E(80,88,6,3,'#5a6637'))+('' if v=='N' else ''.join(eye(x+(5 if v=='E' else 0),y,2) for x,y in ((52,75),(62,81),(75,74),(84,82))))
def centaur(v,c='#7a5236',skin='#c99a74',hair='#3a2b20',vest=None):
    t=lambda x,y,w:f'M{x-w*.75} {y}Q{x-w} {y+14} {x-w*.75} {y+32}H{x+w*.75}Q{x+w} {y+14} {x+w*.75} {y}Z'
    if v=='E': s=quad(v,c,l=30,h=15,nk=(-6,-8),hr=1,sn=1,tail='horse',c2=hair,y=88); s+=M(t(82,44,14),vest or skin)+M(el(83,33,12,12),skin)+M('M92 26Q80 14 70 26Q66 40 74 48Q74 32 92 26Z',hair,w=2.2,sh=False)+eye(88,33)
    else:
        b=[el(64,90,16,23),el(56,108,7,8),el(72,108,7,8)]; tr=M(t(64,42 if v=='S' else 40,16),vest or skin); hd=M(el(64,31,12.5,12.5),skin)
        s=(M(b,c)+tr+hd+M('M51 33Q50 16 64 17Q78 16 77 33Q70 24 64 24Q58 24 51 33Z',hair,w=2.2,sh=False)+eyes(64,32,5)) if v=='S' else tr+hd+M(el(64,30,13,13),hair,sh=False)+M(b,c)+tails('horse','N',64,96,c,hair)
    return s
def chimaera(v): return quad(v,'#b08a52',l=31,h=16,head='#b08a52',mane='#7c4f2c',tail='spike',c2='#5f7a4a',ear='round',horn='back')
def chizpurfle(v): return spider(v,'#8a6f5a',r=15,hr=8,legs=3,ne=2)+(M(poly((86,78),(97,84),(86,83)),BONE,w=1.6,sh=False) if v=='E' else both(M(poly((67,91),(71,101),(73,90)),BONE,w=1.6,sh=False)) if v=='S' else '')
def clabbert(v): return man(v,'#7d9a58',w=12,h=20,hr=14,arm=22,horn='small',er=2.4,ear=None,post=lambda A:'' if A['v']=='N' else M(el(A['x'],A['hy']-9,4,4),'#b8402f',w=1.8,sh=False)+line(f"M{A['x']-6} {A['hy']+7}Q{A['x']} {A['hy']+11} {A['x']+6} {A['hy']+7}"))
def dugbog(v): return quad(v,'#6e5638',l=36,h=10,nk=(7,-2),hr=9,sn=12,tail='thick',y=84,mark=spots('#55422a'))
def erkling(v): return man(v,'#8f9a62',cloth='#6b4a35',w=13,h=20,hr=14,ear='elf',nose=8,hair='#4a3a28')
def fairy(v): return man(v,'#d9b592',cloth='#8f9ab0',w=8,h=17,hr=11,hair='#c4a45a',wing=1,wc='#b9cfc9')
def doxy(v): return man(v,'#2f2a2c',w=11,h=18,hr=12,arm=16,ear='bat',wing=1,wc='#6d7c86',ec='#e0d6b0')
def pixie(v): return man(v,'#4f78a8',w=9,h=17,hr=13,arm=14,ear='bat',ec='#111',er=2.6)
def imp(v): return man(v,'#5a4636',w=12,h=19,hr=13,arm=15,ear='elf',ec='#d8c070')
def firecrab(v):
    gem=lambda *q:''.join(M(el(x,y,5,4),c,w=1.6,sh=False) for x,y,c in q)
    if v=='E': return M(el(91,84,10,8),'#8a7a58')+eye(95,82)+M([el(40,94,8,7),el(74,94,8,7)],'#8a7a58')+M('M28 90Q30 56 58 54Q86 56 88 90Z','#6d5f7a')+gem((46,76,'#4f9a8a'),(60,65,'#b8463a'),(73,78,'#c9a243'))
    b=M('M34 92Q36 52 64 52Q92 52 94 92Q64 100 34 92Z','#6d5f7a')+gem((50,72,'#4f9a8a'),(64,63,'#b8463a'),(78,72,'#c9a243')); h=el(64,88 if v=='S' else 50,10,9)
    return M([el(42,95,8,7),el(86,95,8,7)],'#8a7a58')+(b+M(h,'#8a7a58')+eyes(64,88,4) if v=='S' else M(h,'#8a7a58')+b)
def flobberworm(v): return M(limb([(20,86),(42,80),(64,86),(86,80),(106,86)],20,19),'#8a6b4e',''.join(E(x,83,1.4,14,'#6d533b') for x in range(30,104,12))) if v=='E' else M(limb([(64,32),(60,56),(67,78),(64,102)],20,19),'#8a6b4e',''.join(E(64,y,14,1.4,'#6d533b') for y in range(38,104,12)))
def ghoul(v): return man(v,'#8a9478',w=18,h=26,hr=15,arm=26,nose=4,ec='#d6c27a',post=lambda A:both(M(poly((66,A['hy']+9),(69,A['hy']+15),(72,A['hy']+8)),BONE,w=1.4,sh=False)) if A['v']=='S' else '')
def gnome(v): return man(v,'#9a7c5c',w=12,h=15,hr=18,y=90,nose=5,er=2.2)
def grindylow(v):
    c='#7fa38a'; ten=lambda x0,sp:[limb([(x0+i*sp*.5,74),(x0+i*sp*.9,92),(x0+i*sp*1.2,108)],8,3) for i in (-1.5,-.5,.5,1.5)]
    return M(ten(60 if v=='E' else 64,10)+[el(64,70,12,15)],c)+man(v,c,w=10,h=13,hr=15,y=72,horn='small',arm=14,ec='#2a3a2e',er=2.6)
def hidebehind(v): return man(v,'#4a4d50',w=13,h=32,hr=12,arm=34,ec='#cfd6d2',y=80)
def merpeople(v): return man(v,'#7f9a8a',w=13,h=18,hr=13,arm=14,hair='#3f6150',y=66,pre=lambda A:M([limb([(64,74),(58 if v=='E' else 64,92),(44 if v=='E' else 66,104)],22,9),poly(*(((46,103),(24,96),(34,116)) if v=='E' else ((64,98),(48,116),(80,116))))],'#5f7f86',sh=False))
def horklump(v): return ''.join(M(limb([(64,94),(64+s*18,100),(64+s*30,108)],6,2),'#7c5a58',w=2,sh=False) for s in (-1,1))+M([el(64,86,11,16)],'#c9a7a0')+M('M36 78Q38 48 64 48Q90 48 92 78Q64 88 36 78Z','#c58a88',''.join(line(f'M{x} {y}v-6','#2a2020',2) for x,y in ((48,70),(58,60),(70,62),(80,71),(64,76))))
def kappa(v): return man(v,'#7a9a6c',w=16,h=22,hr=14,arm=18,snout=6,pre=lambda A:M(el(64-(9 if A['v']=='E' else 0),80,15 if A['v']=='E' else 21,22),'#6b5a3a'),post=lambda A:M(el(A['x'],A['hy']-A['hr']+2,9,3.6),'#8fb4b8',w=2,sh=False)+(M(el(64,80,17,20),'#6b5a3a',line('M47 80H81M64 60V100','#4d4029',2)) if A['v']=='N' else ''))
def kelpie(v): return quad(v,'#4f7a6c',l=28,h=15,nk=(12,-26),hr=9,sn=9,ear='horse',mane='#3a5a34',tail='fish',c2='#3a5a34')
def knarl(v): return spiny(v,'#7a6248','#a08a66')
def spiny(v,c,q):
    if v=='E': return M(el(88,84,13,9),c)+eye(93,81)+E(101,85,2.4,2.2,'#1c1815')+M(furry(v,c,58,78,28,18,18,9),q)
    b=M(furry(v,c,64,76,23,22,18,9),q); return b+M([el(64,88,11,11)],c)+eyes(64,86,4.5)+E(64,94,2.4,1.8,'#1c1815') if v=='S' else b
def leprechaun(v): return man(v,'#c9a077',cloth='#4f7a42',w=10,h=17,hr=12,beard='#8a5a34',hat='#3f6638',y=84)
def lethifold(v): return M('M30 100Q22 70 44 44Q64 24 86 42Q108 66 98 100Q88 92 80 102Q70 92 62 103Q52 93 44 103Q38 94 30 100Z','#1f1d22',line('M50 52Q42 74 46 94M78 50Q86 74 82 94','#38343e',2.4),sh=False)
def lobalug(v):
    if v=='E': return M(limb([(30,70),(56,66),(96,72)],16,9),'#a8736a')+M(limb([(92,72),(108,70)],9,6),'#8a5650',sh=False)+M(poly((36,76),(22,96),(52,80)),'#6f8a4c',sh=False)
    u=1 if v=='S' else -1; return M(limb([(64,72-u*28),(64,72+u*26)],17,9),'#a8736a')+M(limb([(64,72+u*24),(64,72+u*36)],9,6),'#8a5650',sh=False)+both(M(poly((70,72-u*20),(88,72-u*32),(72,72-u*8)),'#6f8a4c',sh=False))
def malaclaw(v):
    c='#8c8f86'; claw=lambda x,y,a:rot(M(f'M{x-6} {y+8}Q{x-12} {y-8} {x-3} {y-14}L{x} {y-4}L{x+5} {y-14}Q{x+12} {y-6} {x+5} {y+8}Z',c),a,x,y); d=lambda pts:''.join(E(x,y,3,2.6,'#5f7a4a') for x,y in pts)
    if v=='E': return M([limb([(30,90),(24,82)],12,5)],c)+claw(98,66,60)+claw(94,90,95)+M([el(62,80,27,13),el(36,84,14,10)],c,d(((44,78),(58,73),(70,82),(80,74))))+eye(84,74)
    s=both(claw(92,88 if v=='S' else 46,150 if v=='S' else 25)); return s+M([el(64,68 if v=='S' else 72,15,24),el(64,42 if v=='S' else 98,9,13)],c,d(((58,62),(70,70),(60,82))))+(eyes(64,86,5) if v=='S' else '')
def moke(v): return quad(v,'#7f9a7a',l=26,h=8,nk=(6,-4),hr=8,sn=7,tail='thick',y=84,mark=under('#b9b88c'))
def mooncalf(v): return quad(v,'#b9b4a8',l=20,h=14,nk=(5,-30),hr=14,sn=6,ear='round',ec='#2f4a6a',y=82,fat=1.05,face=lambda A:'' if A['v']=='N' else (E(A['hx']+4,A['hy']-4,5,5.4,'#e8e2cf')+eye(A['hx']+5,A['hy']-4,3.4,'#2f4a6a') if A['v']=='E' else ''.join(E(A['hx']+d,A['hy']-4,5,5.4,'#e8e2cf')+eye(A['hx']+d,A['hy']-4,3.4,'#2f4a6a') for d in(-6,6))))
def murtlap(v): return quad(v,'#8f7f6e',l=24,h=12,nk=(6,-3),hr=9,sn=8,ear='round',tail='thin',y=84,pre=lambda A:'',post=lambda A:''.join(M(limb([(A['bx']-10+i*7,A['by']-9),(A['bx']-13+i*7,A['by']-22)],4,3),'#c47f86',w=1.8,sh=False) for i in range(5)) if A['v']=='E' else ''.join(M(limb([(56+i*4,A['by']-A['h']*(.75 if v=='S' else .1)),(52+i*6,A['by']-A['h']*(.75 if v=='S' else .1)-14)],4,3),'#c47f86',w=1.8,sh=False) for i in range(5)))
def niffler(v): return quad(v,'#2f2c2e',l=23,h=14,nk=(8,2),hr=10,sn=14,ear='round',tail='stub',snc='#b08a78',ec='#e8dcc0',y=82)
def occamy(v): return snake(v,'#4f7f94',w=13,hr=8,wing='feather',crest='#7fa8a0',ec='#111')+(M(poly((96,38),(108,43),(96,46)),HORN,w=1.8,sh=False) if v=='E' else M(poly((60,95),(68,95),(64,106)),HORN,w=1.8,sh=False) if v=='S' else '')
def plimpy(v): return ''.join(M(limb([(64+s*8,84),(64+s*10,98),(64+s*10+(7 if v=='E' else s*4),109)],6,4),'#8f7a4a',w=2,sh=False) for s in(-1,1))+M(el(64,70,20,19),'#a8935c',''.join(E(x,y,3,2.8,'#7a6638') for x,y in ((52,62),(66,56),(58,80),(74,78))))+('' if v=='N' else eyes(66 if v=='S' else 74,68,6,2.3))
def pogrebin(v): return man(v,'#7a7770',w=11,h=13,hr=19,y=92,er=2.2,post=lambda A:line(f"M{A['x']-8} {A['hy']+9}h14",K,2) if A['v']!='N' else '')
def porlock(v): return man(v,'#8a6a44',w=13,h=19,hr=14,y=82,hair='#5f4528',nose=4,arm=14,snout=0)
def puffskein(v): return M(furry(v,0,64,82,25,22,20,3),'#d0ab72')+('' if v=='N' else eyes(66 if v=='S' else 74,78,6,2.2)+M(limb([(66 if v=='S' else 78,86),(72 if v=='S' else 90,95),(80 if v=='S' else 100,97)],4,3),'#c47f86',w=1.6,sh=False))
def quintaped(v): return ''.join(M(limb([(64,78),(64+34*math.cos(a),70+22*math.sin(a)),(64+44*math.cos(a),86+22*math.sin(a))],10,8),'#6b4230') for a in (math.radians(d) for d in(-160,-20,20,90,160)))+M(furry(v,0,64,70,24,18,18,5),'#7d4c36')+('' if v=='N' else eyes(66 if v=='S' else 74,68,7,2.2)+line(f'M{58 if v=="S" else 68} 77h14',K,2.4))
def redcap(v): return man(v,'#a5846a',cloth='#4f463c',w=13,h=18,hr=13,nose=7,beard='#8f8a80',hat='#8f3029',y=84)
def salamander(v): return quad(v,'#d8cdb0',l=25,h=8,nk=(6,-3),hr=8,sn=6,tail='thick',ec='#b8402f',y=84,mark=spots('#c4703a',3))
def seaserpent(v):
    c='#4f6f7c'
    if v=='E': return M('M4 102Q6 74 20 74Q34 74 36 102H28Q27 86 20 86Q13 86 12 102Z',c)+M('M38 102Q42 66 58 66Q74 66 78 102H67Q65 80 58 80Q51 80 49 102Z',c)+M([limb([(92,102),(90,72),(98,46)],20,13),el(103,42,11,9),el(113,45,9,6)],c)+eye(106,40,2,'#e0c96a')+M(poly((90,62),(80,46),(94,46)),'#36505c',sh=False)
    hump=lambda y:M(f'M42 {y}Q44 {y-32} 64 {y-32}Q84 {y-32} 86 {y}H75Q74 {y-19} 64 {y-19}Q54 {y-19} 53 {y}Z',c)
    if v=='S': return hump(48)+M([limb([(64,104),(64,84),(64,64)],25,16),el(64,62,13,15)],c)+eyes(64,62,6,2,'#e0c96a')+E(64,73,3,1.8,'#26363c')
    return M([limb([(64,84),(64,60),(64,42)],22,16),el(64,36,12,13)],c)+hump(106)
def snidget(v): return bird(v,'#d0a83c',r=17,tail=4,bk=14,hr=9,wc='#b98f2c',ec='#b8402f',y=80)
def streeler(v):
    sh=lambda x,y:M(el(x,y,23,21),'#8f5f8a',line(f'M{x+14} {y+4}Q{x+10} {y-14} {x-4} {y-12}Q{x-16} {y-6} {x-8} {y+6}Q{x} {y+12} {x+4} {y}','#5f3d63',3))+''.join(M(poly((x+18*math.cos(a)-3,y+19*math.sin(a)+2),(x+30*math.cos(a),y+29*math.sin(a)),(x+18*math.cos(a)+4,y+19*math.sin(a)+2)),'#c4a45a',w=1.8,sh=False) for a in (-2.4,-1.57,-.75))
    b='#7ea35a'
    if v=='E': return M([limb([(24,98),(60,98),(94,92),(104,72)],14,11)],b)+''.join(M(limb([(104,70),(104+d,56)],3.4,3),b,w=1.8,sh=False)+eye(104+d,55) for d in(0,9))+sh(56,74)
    f=[limb([(64,50),(64,102 if v=='S' else 108)],18,15)]; hd=both(M(limb([(67,96 if v=='S' else 48),(73,86 if v=='S' else 34)],3.4,3),b,w=1.8,sh=False)+eye(73,85 if v=='S' else 33)); return (sh(64,64)+M(el(64,100,11,9),b)+hd) if v=='S' else hd+M(el(64,50,10,9),b)+M(el(64,102,8,9),b)+sh(64,74)
def troll(v): return man(v,'#8a9482',cloth='#6b5a42',w=27,h=34,hr=13,arm=40,y=76,ear='round',er=1.8,post=lambda A:M(limb([(100,96),(106,70),(112,44)],7,14),'#6e5030',sh=False) if A['v']!='N' else M(limb([(28,96),(22,70),(16,44)],7,14),'#6e5030',sh=False))
def werewolf(v): return man(v,'#5a5450',w=20,h=28,hr=14,arm=30,ear='cat',snout=10,tail='bush',c2='#4a4541',ec='#d8b04a',belly='#7a736c')
def yeti(v): return man(v,'#dcdcd6',w=26,h=32,hr=15,arm=36,ec='#3a5a7a',y=76,post=lambda A:'' if A['v']=='N' else E(A['x']+(3 if A['v']=='E' else 0),A['hy']+3,8.5,7.5,'#8f9aa3')+eyes(A['x']+(3 if A['v']=='E' else 0),A['hy']+1,4,2))
def demiguise(v): return man(v,'#c9ccca',w=16,h=24,hr=14,arm=26,er=3.6,post=lambda A:'' if A['v']=='N' else E(A['x']+(4 if A['v']=='E' else 0),A['hy']+3,8.5,7,'#8f8a86')+eyes(A['x']+(4 if A['v']=='E' else 0),A['hy']+1,4.4,3.2))
def sphinx(v): return quad(v,'#c49a5c',l=31,h=15,nk=(6,-24),hr=12,sn=1,head='#c08a62',mane='#3f3228',tail='tuft',c2='#7c5a30',y=82)
def manticore(v): return quad(v,'#a8663c',l=31,h=16,nk=(8,-18),hr=12,sn=1,head='#c08a68',mane='#5f3424',tail='sting',c2='#3a2a24',y=82)
def hippocampus(v): return quad(v,'#6f9a94',l=27,h=14,nk=(13,-27),hr=9,sn=9,ear='horse',mane='#47706c',tail='fish',c2='#4f7f7c')
def hippogriff(v,c='#8f8d88'): return quad(v,c,l=31,h=15,nk=(12,-24),hr=10,sn=3,tail='horse',c2='#5a5752',wing='feather',wc=mul(c,.82),ec='#d88a2e',y=82,face=lambda A:beak(A,HORN))
def griffin(v): return quad(v,'#b8904e',l=31,h=16,nk=(11,-21),hr=11,sn=3,head='#d6cdb8',tail='tuft',c2='#7c5a30',wing='feather',wc='#8f6b3a',y=82,ear='cat',face=lambda A:beak(A,'#c9962e'))
def beak(A,c): return '' if A['v']=='N' else M(f"M{A['hx']+A['hr']*.6} {A['hy']-4}Q{A['hx']+A['hr']+13} {A['hy']-2} {A['hx']+A['hr']+9} {A['hy']+10}L{A['hx']+A['hr']*.6} {A['hy']+6}Z",c,w=2,sh=False) if A['v']=='E' else M(poly((A['hx']-5,A['hy']+4),(A['hx']+5,A['hy']+4),(A['hx'],A['hy']+16)),c,w=2,sh=False)
def snally(v): return quad(v,'#5f6f86',l=27,h=14,nk=(12,-22),hr=9,sn=3,tail='thick',wing='bat',wc='#47546a',y=82,ec='#d8b04a',face=lambda A:beak(A,'#a7a69e'))
def hodag(v): f,g=spines(BONE,5,9); return quad(v,'#5a6a48',l=29,h=16,nk=(9,-8),hr=13,sn=9,horn='bull',tail='thick',pre=f,post=g,ec='#c9462e',y=82)
def ramora(v): return fish(v,'#b9bfc0',l=26,h=12,fin='#8a9598',post=lambda v:M(el(82,60,9,3.6),'#6f7a7c',w=1.8,sh=False) if v=='E' else '')
def shrake(v): return fish(v,'#7a8a6c',l=28,h=13,fin='#56634a',post=lambda v:''.join(M(poly((44+i*10,61),(47+i*10,48),(52+i*10,60)),BONE,w=1.8,sh=False) for i in range(5)) if v=='E' else both(''.join(M(poly((73,56+i*11),(87,52+i*11),(74,63+i*11)),BONE,w=1.8,sh=False) for i in range(3))))
def graphorn(v): return quad(v,'#8a7690',l=33,h=19,nk=(8,-10),hr=12,sn=9,horn='long',tail='stub',y=80,fat=1.05,c2='#6d5c72')
def thunderbird(v): return bird(v,'#8f7440',r=22,tail=20,wc='#c0a050',spread=True,crest='#c0a050',tc='#6b552c')
def wampus(v): return quad(v,'#a88a5a',l=36,h=13,nk=(8,-12),hr=11,sn=6,ear='cat',tail='thin',ec='#d8c04a',y=82,mark=stripes('#7a5f38',5),six=True)
f_acro=lambda v:spider(v,'#2f2a28',r=23,hr=13,ne=4,ec='#c9b04a')
# 이름: (한글, 영문 원명, 크기 배율, 한 줄 특징, 그림)
Q=quad; L=[
('Acromantula','아크로맨투라',2.6,'말을 하는 거대 거미',f_acro),('Ashwinder','애시와인더',1.1,'꺼지지 않은 마법 불에서 생기는 재색 뱀',ashwinder),('Augurey','어거레이',1.0,'비를 예고하며 우는 검푸른 새',lambda v:bird(v,'#3f4f46',r=17,tail=22,bk=12,wc='#334038',y=76)),('Basilisk','바실리스크',3.0,'눈빛으로 죽이는 초록 거대 뱀',lambda v:snake(v,'#4f7a42',w=18,hr=12,ec='#e0c040',crest='#a83a2e')),('Billywig','빌리위그',.5,'머리 위 날개로 도는 푸른 벌레',lambda v:bug(v,'#3f6fa8',l=18,h=7,sting=BONE,legs=0,hr=6,wr=(13,5))),('Bowtruckle','보우트러클',.5,'지팡이 나무를 지키는 나무껍질 생물',bowtruckle),('Bundimun','번디먼',.6,'집을 썩히는, 눈 달린 곰팡이',bundimun),('Centaur','켄타우로스',2.1,'사람 상체와 말의 몸',centaur),('Chimaera','키메라',2.4,'사자 머리, 염소 몸, 용 꼬리',chimaera),('Chizpurfle','치즈퍼플',.4,'마법 물건을 갉는 작은 기생충',chizpurfle),
('Clabbert','클래버트',.8,'이마 돌기가 붉어져 위험을 알리는 나무 생물',clabbert),('Crup','크럽',.8,'꼬리가 갈라진 작은 개',lambda v:Q(v,'#d8cdb8',l=22,h=12,nk=(8,-13),hr=10,sn=7,ear='droop',tail='fork',c2='#8a5a38',y=82,mark=lambda A:E(A['bx']-6,A['by']-6,11,8,'#8a5a38'))),('Demiguise','데미가이즈',1.2,'모습을 감추는 긴 은빛 털의 유인원',demiguise),('Diricawl','디리콜',.8,'깃털을 날리며 사라지는 통통한 새',lambda v:bird(v,'#8a8578',r=22,tail=5,hr=11,bk=12,belly='#b9b19c',y=78)),('Doxy','독시',.4,'독니와 네 팔을 가진 검은 요정',doxy),('Dragon','용(헝가리 혼테일)',4.0,'품종 10종을 아래에 따로 표시',lambda v:DR['HungarianHorntail'][1](v)),('Dugbog','더그보그',1.0,'가만히 있으면 통나무로 보이는 늪 생물',dugbog),('Erkling','얼클링',.9,'아이를 꾀는 뾰족한 얼굴의 요정',erkling),('Erumpent','에럼펀트',3.2,'찌르면 터지는 액체를 품은 큰 뿔',lambda v:Q(v,'#8f8a84',l=34,h=21,nk=(8,-5),hr=14,sn=10,horn='nose',ear='round',tail='thin',y=76,fat=1.05)),('Fairy','요정',.3,'날개 달린 손바닥만 한 장식용 생물',fairy),
('FireCrab','불게',1.0,'보석 박힌 등딱지, 꽁무니의 불꽃',firecrab),('Flobberworm','플로버웜',.5,'점액을 내는 굵은 갈색 벌레',flobberworm),('Fwooper','푸퍼',.8,'노래로 듣는 이를 미치게 하는 화려한 새',lambda v:bird(v,'#c4607a',r=18,tail=18,crest='#d89a3c',tc='#d89a3c',y=78)),('Ghoul','구울',1.3,'다락에 사는 뻐드렁니 괴물',ghoul),('Glumbumble','글럼범블',.4,'우울을 부르는 꿀을 만드는 털벌레',lambda v:bug(v,'#6f6b72',l=17,h=13,hr=8,stripe='#55515a')),('Gnome','땅요정',.6,'감자 같은 큰 머리의 정원 해충',gnome),('Graphorn','그래폰',2.8,'긴 금빛 뿔 두 개와 질긴 회자색 가죽',graphorn),('Griffin','그리핀',2.4,'독수리 머리와 사자 몸',griffin),('Grindylow','그린딜로',.8,'긴 손가락으로 붙잡는 뿔 달린 물귀신',grindylow),('Hidebehind','하이드비하인드',1.5,'늘 등 뒤에 숨는 어두운 형체',hidebehind),
('Hippocampus','히포캄푸스',2.3,'말의 앞몸과 물고기 꼬리',hippocampus),('Hippogriff','히포그리프',2.4,'독수리 앞몸과 말의 몸',hippogriff),('Hodag','호다그',1.6,'등에 가시가 선 뿔 달린 짐승',hodag),('Horklump','호클럼프',.5,'분홍 버섯처럼 생긴 생물',horklump),('HornedSerpent','뿔뱀',3.0,'이마에 보석이 박힌 뿔 달린 큰 뱀',lambda v:snake(v,'#4a6a78',w=17,hr=11,horn='back')+(M(el(92,33,4,4),'#c9a243',w=1.6,sh=False) if v=='E' else M(el(64,86,4,4),'#c9a243',w=1.6,sh=False) if v=='S' else '')),('Imp','임프',.5,'장난을 즐기는 날개 없는 작은 요정',imp),('Jarvey','자베이',.8,'거친 말을 내뱉는 큰 족제비',lambda v:Q(v,'#8a6040',l=29,h=9,nk=(6,-9),hr=8,sn=6,ear='round',tail='bush',c2='#5f4029',y=84,mark=under('#cbb48e'))),('Jobberknoll','조버놀',.4,'죽을 때 들은 소리를 거꾸로 내는 푸른 새',lambda v:bird(v,'#4f78a8',r=15,tail=9,belly='#a9b9c4',y=82)),('Kappa','갓파',1.0,'머리 홈에 물을 담은 물귀신',kappa),('Kelpie','켈피',2.6,'갈기가 물풀인 물의 말',kelpie),
('Knarl','날',.5,'고슴도치를 닮은 의심 많은 생물',knarl),('Kneazle','니즐',.8,'큰 귀와 사자 꼬리를 가진 영리한 고양이',lambda v:Q(v,'#b08a5c',l=24,h=10,nk=(8,-14),hr=10,sn=4,ear='bat',tail='tuft',c2='#6b4c2e',y=82,mark=spots('#86643c',3))),('Leprechaun','레프리콘',.5,'사라지는 금화를 뿌리는 초록 옷의 소인',leprechaun),('Lethifold','레시폴드',1.4,'잠든 사람을 덮치는 검은 천 같은 생물',lethifold),('Lobalug','로발러그',.4,'독주머니를 단 바다 밑 생물',lobalug),('MackledMalaclaw','매클드 말라클로',.6,'물리면 재수가 없어지는 뭍가재',malaclaw),('Manticore','만티코어',2.6,'사람 머리, 사자 몸, 전갈 꼬리',manticore),('Merpeople','인어',1.3,'물속에 사는 지적 생물',merpeople),('Moke','모크',.5,'마음대로 줄어드는 은녹색 도마뱀',moke),('Mooncalf','문카프',1.1,'보름밤에 춤추는 큰 눈의 생물',mooncalf),
('Murtlap','머틀랩',.6,'등에 촉수가 난 쥐 같은 바닷가 생물',murtlap),('Niffler','니플러',.6,'반짝이는 것을 찾는 검은 털의 긴 주둥이 생물',niffler),('Nogtail','노그테일',1.0,'농장에 불운을 부르는 다리 긴 새끼돼지',lambda v:Q(v,'#a8807a',l=25,h=11,nk=(8,-6),hr=10,sn=8,ear='cat',tail='stub',snc='#7c5552',ec='#111',y=80)),('Nundu','눈두',3.6,'숨결로 병을 퍼뜨리는 거대 표범',lambda v:Q(v,'#b8954c',l=36,h=17,nk=(10,-14),hr=13,sn=8,ear='round',tail='thin',mark=spots('#4a3a22',4),mane='#9a7636',head='#b8954c',y=80)),('Occamy','오캐미',1.6,'날개 달린 푸른 뱀 모양의 새',occamy),('Phoenix','불사조',1.2,'재에서 다시 태어나는 붉은 새',lambda v:bird(v,'#a83a2a',r=19,tail=28,tc='#d09a34',wc='#c4632e',crest='#d09a34',spread=True,beak='#d09a34',y=78)),('Pixie','픽시',.4,'물건을 집어 던지는 새파란 장난꾼',pixie),('Plimpy','플림피',.4,'다리 두 개가 달린 둥근 물고기',plimpy),('Pogrebin','포그레빈',.6,'바위처럼 웅크리는 큰 머리의 생물',pogrebin),('Porlock','폴록',.7,'말을 지키는 털북숭이 생물',porlock),
('Puffskein','퍼프스킨',.5,'긴 혀를 가진 둥근 털뭉치',puffskein),('Quintaped','퀸타페드',1.6,'다리가 다섯인 붉은 털의 육식 생물',quintaped),('Ramora','라모라',.8,'배를 붙드는 은빛 물고기',ramora),('RedCap','레드캡',.8,'옛 싸움터에 숨어 사는 붉은 모자의 난쟁이',redcap),('Reem','리엠',3.2,'금빛 가죽의 거대한 소',lambda v:Q(v,'#c49a42',l=34,h=20,nk=(8,-9),hr=13,sn=9,horn='bull',ear='droop',tail='tuft',c2='#7c5a24',snc='#8a6a34',y=78)),('Runespoor','룬스푸어',1.6,'머리가 셋인 주황 줄무늬 뱀',lambda v:snake(v,'#c4703a',w=13,hr=7,heads=3,mark=lambda v:''.join(E(x,y,3,11,'#2f2622') for x,y in ((26,98),(42,95),(58,92),(74,97))) if v=='E' else ''.join(E(64,y,26,3,'#2f2622') for y in (28,42,56,70,84,98)))),('Salamander','살라맨더',.5,'불 속에 사는 흰 도마뱀',salamander),('SeaSerpent','바다뱀',4.0,'물 위로 등을 내미는 거대한 뱀',seaserpent),('Shrake','슈레이크',.8,'온몸에 가시가 난 물고기',shrake),('Snallygaster','스낼리개스터',2.6,'새와 파충류가 섞인 쇠 부리 짐승',snally),
('Snidget','스니젯',.3,'빠르게 나는 동그란 금빛 새',snidget),('Sphinx','스핑크스',2.2,'수수께끼를 내는 사람 머리의 사자',sphinx),('Streeler','스트릴러',1.0,'색이 변하고 독 자국을 남기는 큰 달팽이',streeler),('Tebo','테보',1.8,'투명해지는 잿빛 혹멧돼지',lambda v:Q(v,'#9a958c',l=28,h=16,nk=(8,-3),hr=13,sn=9,ear='cat',tail='thin',mane='#5f5a54',snc='#6f655e',y=78,face=lambda A:'' if A['v']=='N' else (M(limb([(A['hx']+12,A['hy']+8),(A['hx']+21,A['hy']+3),(A['hx']+20,A['hy']-6)],5,2),BONE,w=1.8,sh=False) if A['v']=='E' else both(M(limb([(69,A['hy']+12),(80,A['hy']+10),(80,A['hy']+1)],5,2),BONE,w=1.8,sh=False))))),('Thunderbird','천둥새',3.0,'날갯짓으로 폭풍을 부르는 금갈색 큰 새',thunderbird),('Troll','트롤',2.8,'몽둥이를 든 크고 느린 괴물',troll),('Unicorn','유니콘',2.4,'이마에 뿔이 난 흰 말',lambda v:Q(v,'#e2e0da',l=31,h=15,nk=(12,-26),hr=9,sn=9,ear='horse',horn='one',mane='#b9b6ae',tail='horse',c2='#b9b6ae',hc='#d8c48a')),('WampusCat','왐퍼스 고양이',2.0,'다리가 여섯인 산사자',wampus),('Werewolf','늑대인간',1.5,'보름달에 변하는 사람',werewolf),('WingedHorse','날개 달린 말',2.6,'아브락산, 세스트럴 등 여러 품종',lambda v:Q(v,'#b98f58',l=32,h=16,nk=(12,-26),hr=9,sn=9,ear='horse',mane='#e0d6c0',tail='horse',c2='#e0d6c0',wing='feather',wc='#d6c8a8',y=82)),('Yeti','예티',2.8,'불을 무서워하는 흰 털의 거인',yeti)]
DR={'AntipodeanOpaleye':('오스트레일리아 오팔아이',lambda v:dragon(v,'#c4c8c4',wc='#a9b4b4',eyec='#8f5f9a',horn='small',tail='thick')),'ChineseFireball':('중국 파이어볼',lambda v:dragon(v,'#a8382c',sp='#d09a34',hc='#d09a34')),'WelshGreen':('웨일스 그린',lambda v:dragon(v,'#5f8a48',horn='small',tail='thick')),'HebrideanBlack':('헤브리디스 블랙',lambda v:dragon(v,'#38343a',wc='#4a4250',eyec='#a05fb0',sp='#5a5460')),'HungarianHorntail':('헝가리 혼테일',lambda v:dragon(v,'#4a433a',wc='#5f5444',sp='#a8763c',hc='#a8763c',spk=10)),'NorwegianRidgeback':('노르웨이 리지백',lambda v:dragon(v,'#6b5038',sp='#2a2420',spk=14,horn='back',hc='#2a2420')),'PeruvianVipertooth':('페루 바이퍼투스',lambda v:dragon(v,'#b87340',l=27,h=14,horn='small',hc='#2a2420',tail='thick')),'RomanianLonghorn':('루마니아 롱혼',lambda v:dragon(v,'#47603c',horn='long',hc='#c9a243')),'SwedishShortSnout':('스웨덴 쇼트스나우트',lambda v:dragon(v,'#6f8fa8',wc='#8aa5b8',horn='back')),'UkrainianIronbelly':('우크라이나 아이언벨리',lambda v:dragon(v,'#8a8f94',l=36,h=21,eyec='#b8402f',horn='back',tail='thick',belly='#a9adb0'))}
def _fit(f): return lambda v:f'<g transform="translate(64 64) scale(.87) translate(-64 -66)">{f(v)}</g>'
DR={n:(k,_fit(f)) for n,(k,f) in DR.items()}   # 꼬리와 날개가 칸 밖으로 나가지 않게 줄인다
L=[(n,k,z,d,_fit(f) if n!='Dragon' else f) for n,k,z,d,f in L]
# ------------------------------------------------------------- 정착민 종족: 몸, 옷, 머리를 따로 그린다(머리는 128px 칸의 가운데)
def torso(v,c,w,h,y=76,arm=0,belly=None):
    s=man(v,c,w=w,h=h,hr=.1,y=y,arm=arm,ec='none',er=.01); return s
def headv(v,c,hr=14,**k): return f'<g transform="translate({-3 if v=="E" else 0} 0)">'+man(v,c,w=.1,h=.1,hr=hr,y=64+.1+hr*.45,**k)+'</g>'
def sack(v,c,w,h,y,hem=None):
    W=w*(.86 if v=='E' else 1)+2; return M(f'M{64-W*.6} {y-h-1}Q{64-W*1.15} {y-h*.4} {64-W*1.05} {y+h*.6}Q64 {y+h*.85} {64+W*1.05} {y+h*.6}Q{64+W*1.15} {y-h*.4} {64+W*.6} {y-h-1}Q64 {y-h+(7 if v=="S" else 1)} {64-W*.6} {y-h-1}Z',c,P(f'M20 {y+h*.18}H108V{y+h*.32}H20Z',hem) if hem else '')
RACES={
 'HouseElf':('집요정',.62,{'Body':lambda v:torso(v,'#b99a80',11,20),'Cloth':lambda v:sack(v,'#a89a78',11,20,76),'Head':lambda v:headv(v,'#b99a80',16,ear='bat',nose=7,er=4.2,ec='#5f7f4a',post=lambda A:'' if A['v']=='N' else (eye(A['x']+A['hr']*.45,A['hy']-1,1.8) if A['v']=='E' else eyes(A['x'],A['hy']+1,A['hr']*.42,1.8)))},22),
 'Goblin':('고블린',.74,{'Body':lambda v:torso(v,'#b08f6c',13,23),'Cloth':lambda v:sack(v,'#454a55',13,23,76,'#a98a4a'),'Head':lambda v:headv(v,'#b08f6c',15,ear='elf',nose=9,er=1.8)},26),
 'Giant':('거인',1.9,{'Body':lambda v:torso(v,'#b8906e',30,34,72,arm=34),'Cloth':lambda v:sack(v,'#6b5038',30,33,72,'#4a3624'),'Head':lambda v:headv(v,'#b8906e',15,hair='#4a3a2a',beard='#4a3a2a',nose=5,er=1.7)},33),
 'Centaur':('켄타우로스',1.35,None,0)}
def cent_part(v,part):
    if part=='Body': return centaur_body(v)
    if part=='Cloth':
        x=82 if v=='E' else 64; w=16 if v=='E' else 18; y=42 if v!='N' else 40; return M(f'M{x-w*.75} {y}Q{x-w} {y+14} {x-w*.85} {y+27}Q{x} {y+34} {x+w*.85} {y+27}Q{x+w} {y+14} {x+w*.75} {y}Q{x} {y+(7 if v=="S" else 2)} {x-w*.75} {y}Z','#5f6b45',P(f'M{x-20} {y+19}H{x+20}V{y+24}H{x-20}Z','#4a3322'))
    return headv(v,'#c99a74',13,hair='#3a2b20')
def centaur_body(v):
    c,skin,hair='#7a5236','#c99a74','#3a2b20'; t=lambda x,y,w:f'M{x-w*.75} {y}Q{x-w} {y+14} {x-w*.75} {y+32}H{x+w*.75}Q{x+w} {y+14} {x+w*.75} {y}Z'
    if v=='E': return quad(v,c,l=30,h=15,nk=(-6,-8),hr=1,sn=1,tail='horse',c2=hair,y=88,ec='none')+M(t(82,44,14),skin)
    b=[el(64,90,16,23),el(56,108,7,8),el(72,108,7,8)]; tr=M(t(64,42 if v=='S' else 40,16),skin); return M(b,c)+tr if v=='S' else tr+M(b,c)+tails('horse','N',64,96,c,hair)
def race(n,v,cloth=True):
    """화면 확인용 합성."""
    if n=='Centaur': g=[cent_part(v,'Body')]+([cent_part(v,'Cloth')] if cloth else []); dx,dy=(19,-33) if v=='E' else (0,-34); h=cent_part(v,'Head')
    else: _,_,L_,o=RACES[n]; g=[L_['Body'](v)]+([L_['Cloth'](v)] if cloth else []); h=L_['Head'](v); dx,dy=(4 if v=='E' else 0),12-o-(6 if n!='Giant' else 8)
    hd=f'<g transform="translate({dx} {dy})">{h}</g>'; return ''.join(g)+hd
