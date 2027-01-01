"""건축, 가구, 의복 그림(독자 디자인). 기준: 굵은 외곽선 하나, 색 두세 가지, 특징 하나. 64px = 1칸."""
import json,math,os,random,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../시안')]
import forest_art as A, hut_art as H
from forest_art import P,E,limb,mass,uid
from hut_art import r,e,p,st,shadow,flame,WOOD,DW,LW,ST,DST,MOSS,DMOSS,CREAM,OCH,RUST,TEAL,BONE
OAK,DOAK='#6a4a30','#4a3322'; IRON='#5a5c5e'; BRASS='#a98a4a'; PLASTER='#b9ae98'; WINE='#74403a'; INK='#3a4558'
def O(s): return H.outlined(lambda:s)()
def mul(c,k): return '#'+''.join(f'{max(0,min(255,int(int(c[i:i+2],16)*k))):02x}' for i in (1,3,5))
def at(x,y,s,k=1): return f'<g transform="translate({x:.1f} {y:.1f}) scale({k})">{s}</g>'
# ---------------------------------------------------------------- 소품(중심 0,0)
def book(c): return r(-11,-8,22,16,c,2)+r(-8,3,16,3,BONE,0,'x')
def openbook(): return p('M-17 -9Q-8 -13 0 -9Q8 -13 17 -9L17 9Q8 5 0 9Q-8 5 -17 9Z',BONE)+st('M0 -9V8','#8f8266',1.4)
def flask(c): return p('M-4 -14h8v9L11 9Q11 13 7 13H-7Q-11 13 -11 9L-4 -5Z',c)
def candle(): return r(-4,-6,8,14,CREAM)+flame(-.5,-6,.5)
def pot(): return p('M-15 -6Q-17 14 0 14Q17 14 15 -6Z','#494a49')+e(0,-6,16,6,'#7a8a4d')
def scroll(): return r(-13,-5,26,10,BONE,4)
def spool(c): return r(-6,-8,12,16,c,2)+r(-8,-10,16,4,LW,1)+r(-8,6,16,4,LW,1)
def stick(c=LW,a=20): return f'<g transform="rotate({a})">'+p('M-20 -2.6L20 -1.2V1.2L-20 2.6Z',c)+'</g>'
def gem(c): return p('M0 -14L9 -3L5 11H-5L-9 -3Z',c)
def skull(): return e(0,-2,10,9,BONE)+r(-5,4,10,6,BONE,2)+e(-4,-2,2.4,2.8,'#2a2420','x')+e(4,-2,2.4,2.8,'#2a2420','x')
def cloth(c): return r(-18,-10,36,20,c,4)
def radio(): return r(-17,-13,34,25,OAK,6)+e(-5,0,7,7,'#c0b08a')+e(10,0,3,3,BRASS)
def lens(): return e(0,0,10,10,'#8aa3a6')+st('M7 7L15 15',DW,5)
# ---------------------------------------------------------------- 틀
def dims(v,w,d): return (d*64,w*64) if v=='E' else (w*64,d*64)
def place(v,W,D,props,lift=6):
    q=[]
    for u,k,s in props:
        x,y={'S':(u,k),'N':(1-u,1-k),'E':(k,1-u)}[v]; q.append((y,at(12+x*(W-24),6+y*(D-26)+lift,s)))
    return ''.join(s for _,s in sorted(q,key=lambda t:t[0]))
def bench(w,d,c,props=(),front=None,h=13,legs=True):
    """윗면과 앞판만 있는 작업대. 방향마다 소품 자리를 돌려 놓는다."""
    f=front or mul(c,.68)
    def g(v):
        W,D=dims(v,w,d); s=shadow(W/2,D-2,W*.47,6)
        if legs: s+=r(8,D-14,10,12,f)+r(W-18,D-14,10,12,f)
        return O(s+r(3,D-h-10,W-6,h,f,2)+r(3,3,W-6,D-h-9,c,3)+place(v,W,D,props))
    return g
def case(w,c,inside,tall=22):
    """높은 가구: 앞은 열린 칸, 뒤는 판, 옆은 좁은 면."""
    def g(v):
        W,D=dims(v,w,1); f=mul(c,.7); s=shadow(W/2,D-3,W*.46,6)
        if v=='S': return O(s+r(3,-tall,W-6,D+tall-5,c,3)+r(9,-tall+9,W-18,D+tall-22,'#33271e',1)+inside(W,D,tall))
        if v=='N': return O(s+r(3,-tall,W-6,D+tall-5,c,3)+r(3,-tall+14,W-6,D+tall-19,f,2))
        return O(s+r(16,-tall,34,D+tall-5,c,3)+r(16,D-26,34,21,f,2)+r(40,-tall+8,10,D+tall-38,'#33271e',1))
    return g
def one(s): return lambda v:O(s)
# ---------------------------------------------------------------- 침대, 의자
def bed(frame,sheet,cover,posts=None,rail=False):
    def g(v):
        def top():
            s=r(4,3,56,121,frame,5)+r(9,8,46,112,sheet,4)+r(13,11,38,21,CREAM,6)+r(8,46,48,74,cover,5)+r(8,46,48,11,mul(cover,1.18),4)
            if posts: s+=''.join(e(x,y,6.5,6.5,posts) for x in (7,57) for y in (7,121))
            if rail: s+=st('M8 5H56',BRASS,5)+st('M8 122H56',BRASS,5)+''.join(e(x,y,5,5,BRASS) for x in (7,57) for y in (5,122))
            return s
        if v=='S': return O(top())
        if v=='N': return O(f'<g transform="translate(64 128) rotate(180)">{top()}</g>')
        return O(f'<g transform="translate(0 64) rotate(-90)">{top()}</g>')
    return g
def chair(c,seat,back,arms=False):
    def g(v):
        s=shadow(32,56,20,5); b=mul(c,.75)
        if v=='S': s+=r(13,32-back,38,back+6,seat if arms else c,7 if arms else 3)+(r(9,28,46,24,mul(seat,.9),6) if arms else r(15,46,7,11,b)+r(42,46,7,11,b))+r(14,30,36,18,seat,5)
        elif v=='N': s+=(r(9,30,46,24,mul(seat,.85),6) if arms else r(15,46,7,11,b)+r(42,46,7,11,b)+r(14,30,36,18,seat,5))+r(13,38-back,38,back+8,mul(seat,.92) if arms else c,7 if arms else 3)
        else: s+=(r(14,28,38,25,mul(seat,.9),6) if arms else r(16,46,7,11,b)+r(41,46,7,11,b))+r(15,31,36,17,seat,5)+r(11,34-back,11,back+14,seat if arms else c,5 if arms else 3)
        if arms: s+=''.join(e(x,y,2.6,2.6,'#d8c3a8','x')+e(x,y,1,1,'#7a4a44','x') for x,y in (((23,22),(41,24),(32,17),(25,40),(40,39)) if v!='E' else ((25,40),(40,39),(17,26))))
        return O(s)
    return g
# ---------------------------------------------------------------- 개별 가구
def shelf_scroll(W,D,t): return ''.join(r(9,y+9,W-18,4,WOOD,0,'x')+''.join(e(x,y,8,8,BONE)+e(x,y,3,3,'#8f8266','x') for x in xs) for y,xs in ((2,(24,44,64,104)),(32,(24,64,84,104))))
def shelf_book(W,D,t):
    s=''
    for y,cs in ((12,(WINE,WINE,INK,MOSS,OCH)),(43,(INK,MOSS,MOSS,WINE,OCH))): s+=''.join(r(14+i*20,y-20,17,20,c,1) for i,c in enumerate(cs))+r(9,y,W-18,4,WOOD,0,'x')
    return s+st('M12 -4Q64 12 116 -4',IRON,3.4)
def fireplace(green=False,w=3,d=2):
    def g(v):
        W,D=dims(v,w,d); fl='#6f9a5c' if green else None
        fire=(lambda x,y,k:at(x,y,p('M0 0C-11 -4 -9 -15 -3 -22C-3 -15 3 -17 3 -27C11 -18 13 -5 0 0Z',fl)+p('M0 -2C-5 -5 -3 -11 1 -14C5 -9 5 -4 0 -2Z','#c5d6a0','x'),k)) if green else flame
        if v=='S':
            c=W/2; k=min(1,W/192+.12); a=44*k; top=D*.36
            return O(shadow(c,D-3,W*.47,7)+r(5,8,W-10,D-12,ST,3)+''.join(r(x*W,y*D,W*.14,D*.12,'#8a867c',6,'x') for x,y in ((.07,.24),(.79,.3),(.06,.62),(.8,.7)))+p(f'M{c-a-9} {D-5}V{top+20}Q{c-a} {top-6} {c} {top-6}Q{c+a} {top-6} {c+a+9} {top+20}V{D-5}Z',DST)+p(f'M{c-a} {D-5}V{top+24}Q{c-a+8} {top+4} {c} {top+4}Q{c+a-8} {top+4} {c+a} {top+24}V{D-5}Z','#2a2420')+r(c-28*k,D-15,56*k,9,DW,3)+fire(c-14*k,D-14,1.05*k)+fire(c+15*k,D-14,k)+fire(c,D-14,1.5*k)+r(1,0,W-2,14,DW,3))
        if v=='N': return O(shadow(W/2,D-3,W*.47,7)+r(5,8,W-10,D-12,DST,3)+r(1,0,W-2,16,DW,3)+''.join(r(x*W,y*D,W*.15,D*.13,ST,6,'x') for x,y in ((.12,.36),(.58,.34),(.34,.62),(.72,.7))))
        return O(shadow(W/2,D-3,W*.45,7)+r(5,4,W-26,D-10,ST,3)+r(W-34,2,28,D-6,DST,3)+r(W-30,D*.3,24,D*.4,'#2a2420',3)+fire(W-17,D*.64,1.05)+r(5,4,16,D-10,DW,3))
    return g
def armour():
    return O(shadow(32,58,18,5)+r(16,52,32,7,DW,2)+p('M22 52L24 28H40L42 52H34V38H30V52Z',IRON)+p('M16 4Q32 -6 48 4L44 30Q32 36 20 30Z','#7a7e80')+p('M22 -8Q22 -26 32 -28Q42 -26 42 -8Q32 -3 22 -8Z','#7a7e80')+r(25,-17,14,4,'#1f1d1c',1,'x')+p('M32 -28Q38 -40 48 -36Q42 -30 36 -27Z',WINE))
def longcase(): return O(shadow(32,58,17,5)+r(16,-38,32,95,OAK,3)+r(12,-42,40,10,DOAK,3)+e(32,-18,12,12,BONE)+st('M32 -18V-26M32 -18L38 -15','#2a2420',2.4)+r(23,2,18,40,'#33271e',2)+e(32,30,6,6,BRASS))
def famclock(): return O(shadow(32,58,15,5)+r(26,34,12,23,DW,2)+e(32,12,25,25,OAK)+e(32,12,19,19,BONE)+st('M32 12L20 3',RUST,3.4)+st('M32 12L45 6',TEAL,3.4)+st('M32 12L34 27',OCH,3.4)+e(32,12,3,3,'#2a2420','x'))
def photo(): return O(shadow(32,56,15,4)+p('M30 40L42 58H36L28 44Z',DW)+r(12,6,40,44,BRASS,3)+r(18,12,28,32,'#8f9a86',1)+e(32,24,6,7,'#e0bb95','x')+p('M21 44Q23 32 32 32Q41 32 43 44Z',WINE,'x'))
def sunstone(): return O(shadow(32,54,25,7)+e(32,42,26,14,ST)+e(32,40,19,9,'#8a867c','x')+p('M26 42L32 2L38 42Z',DST)+st('M36 42L50 46','#4a4843',4))
def bones(): return O(shadow(32,50,22,6)+p('M8 40Q8 26 30 26Q56 26 56 40Q54 52 32 52Q10 52 8 40Z','#8a6a47')+''.join(at(x,y,r(-5,-5,10,10,BONE,2)+e(0,0,1.7,1.7,'#2a2420','x')) for x,y in ((22,38),(34,34),(42,43))))
def chess():
    s=shadow(32,58,24,5)+r(10,42,8,16,DW)+r(46,42,8,16,DW)+r(4,12,56,36,OAK,3)
    for i in range(4):
        for j in range(3):
            if (i+j)%2: s+=r(12+i*10,16+j*9,10,9,BONE,0,'x')
    return O(s+p('M16 24L14 8L20 11L23 5L26 11L32 8L30 24Z',CREAM)+p('M37 34L36 19L41 21L44 15L47 21L52 19L50 34Z','#3a3230'))
def trunk(v):
    W,D=dims(v,2,1); s=shadow(W/2,D-3,W*.45,6)
    if v=='E': return O(s+r(8,14,48,100,WINE,5)+r(8,14,48,62,mul(WINE,1.15),7)+r(8,30,48,9,BRASS,1)+r(8,88,48,9,BRASS,1))
    return O(s+r(8,24,112,34,WINE,4)+r(6,10,116,22,mul(WINE,1.15),8)+r(24,10,9,48,BRASS,1)+r(95,10,9,48,BRASS,1)+(r(56,28,16,13,BRASS,2) if v=='S' else ''))
def housetable(v):
    W,D=dims(v,5,2); s=shadow(W/2,D-4,W*.47,7)+r(3,D-20,W-6,15,DOAK,2)+r(3,4,W-6,D-22,OAK,3)
    if v=='E': return O(s+r(W/2-15,4,30,D-22,WINE,0,'x')+''.join(at(W/2,y,candle()) for y in (60,D/2,D-70)))
    return O(s+r(3,D/2-24,W-6,28,WINE,0,'x')+''.join(at(x,D/2-8,candle()) for x in (60,W/2,W-60)))
def floating(): return O(''.join(at(x,y,r(-4.5,-11,9,24,CREAM,2)+flame(-.5,-11,.72)) for x,y in ((18,26),(46,18),(33,46))))
def shade(): return O(shadow(32,58,13,4)+r(29,20,6,34,BRASS,1)+e(32,55,12,5,BRASS)+p('M20 -4H44L54 24H10Z','#c9b98f'))
def lectern(v):
    s=shadow(32,58,17,5)+p('M22 58L26 28H38L42 58Z',OAK)
    if v=='N': return O(s+p('M8 8H56L52 34H12Z',DOAK))
    if v=='E': return O(s+p('M16 34L50 10L54 18L22 42Z',DOAK)+p('M18 30L46 10L50 14L22 35Z',BONE))
    return O(s+p('M8 10H56L52 36H12Z',OAK)+at(32,22,openbook(),.95))
def duel(v):
    W,D=dims(v,7,2); s=r(3,D-20,W-6,16,DOAK,2)+r(3,4,W-6,D-22,OAK,3)
    if v=='E': return O(s+r(W/2-22,4,44,D-22,INK,0,'x')+e(W/2,70,14,10,BRASS,'x')+e(W/2,D-80,14,10,BRASS,'x'))
    return O(s+r(3,D/2-30,W-6,42,INK,0,'x')+e(70,D/2-9,14,10,BRASS,'x')+e(W-70,D/2-9,14,10,BRASS,'x'))
def greenhouse(v):
    W,D=dims(v,2,4); return O(shadow(W/2,D-3,W*.47,6)+r(3,3,W-6,D-7,WOOD,4)+r(12,12,W-24,D-28,'#4a382a',3)+(''.join(r(12,y,W-24,3,'#8aa3a6',0,'x') for y in range(64,D-20,64)) if W<D else ''.join(r(x,12,3,D-28,'#8aa3a6',0,'x') for x in range(64,W-20,64))))
def owlery(v):
    owl=lambda c:p('M-13 13Q-16 -16 0 -17Q16 -16 13 13Q0 20 -13 13Z',c)+e(-5,-6,4.5,4.5,BONE,'x')+e(5,-6,4.5,4.5,BONE,'x')+e(-5,-6,2,2,'#1f1b18','x')+e(5,-6,2,2,'#1f1b18','x')+p('M-2 -3H2L0 3Z',OCH,'x')
    back=lambda c:p('M-13 13Q-16 -16 0 -17Q16 -16 13 13Q0 20 -13 13Z',mul(c,.85)); a=back if v=='N' else owl
    return O(shadow(96,184,84,8)+r(10,40,172,144,'#5a4836',4)+r(18,48,156,128,'#7a6a4c',2,'x')+r(4,10,184,40,OAK,4)+r(18,92,156,8,DW,2)+r(18,146,156,8,DW,2)+at(56,78,a('#8d7a5d'),1.1)+at(128,78,a('#a9a294'),1.1)+at(92,132,a('#6f5e47'),1.1))
def potrack(): return pot()
def archive(v):
    W,D=dims(v,3,2)
    if v=='E': return O(shadow(W/2,D-3,W*.45,6)+r(4,-14,44,D+8,DOAK,3)+r(40,-6,10,D-12,'#33271e',1)+r(58,30,W-64,D-58,OAK,3)+at(88,92,openbook(),.9))
    if v=='N': return O(shadow(W/2,D-3,W*.47,6)+r(20,4,W-40,44,OAK,3)+r(3,30,W-6,D-36,DOAK,3)+r(3,50,W-6,D-56,mul(DOAK,.8),2))
    s=shadow(W/2,D-3,W*.47,6)+r(3,-26,W-6,92,DOAK,3)+r(10,-18,W-20,72,'#33271e',1)
    for y,cs in ((12,(INK,INK,WINE,MOSS,WINE,INK,OCH)),(48,(WINE,MOSS,INK,INK,WINE,MOSS,INK))): s+=''.join(r(16+i*23,y-24,20,24,c,1) for i,c in enumerate(cs))+r(10,y,W-20,4,WOOD,0,'x')
    return O(s+st('M14 -4Q96 18 178 -4',IRON,4)+r(30,72,W-60,D-86,OAK,3)+r(30,D-18,W-60,12,mul(OAK,.7),2)+at(96,86,openbook()))
def column(): return O(shadow(32,58,20,5)+r(14,46,36,12,ST,2)+r(20,-40,24,88,'#8f8b81',2)+r(25,-36,4,82,'#6c6962',0,'x')+r(35,-36,4,82,'#6c6962',0,'x')+r(13,-52,38,14,ST,3))
def wandspot(): return O(shadow(32,56,22,5)+e(32,42,24,13,LW)+e(32,42,14,7,'#8f7049','x')+at(30,36,stick('#6b4a35',-25))+st('M44 30L52 14',DW,5)+st('M36 40L45 28','#a7a69e',5))
def window(kind):
    def g(v):
        fr,gl=(DST,'#8aa3a6') if kind=='lancet' else ('#c9c2b0','#9fb4b6')
        if v=='E': return O(r(16,0,32,64,fr,1)+r(26,6,12,52,gl,1))
        s=r(0,10,64,48,fr,1)
        return O(s+(p('M10 52V34Q10 20 20 14Q30 20 30 34V52Z',gl)+p('M34 52V34Q34 20 44 14Q54 20 54 34V52Z',gl) if kind=='lancet' else r(8,16,48,17,gl,1)+r(8,36,48,17,gl,1)))
    return g
B={}   # 이름: (폭, 깊이, 방향별 그림, 회전 여부)
def reg(n,w,d,f,rot=True): B[n]=(w,d,f,rot)
F=lambda s:(lambda v:s())
reg('Bed_Fern',1,2,bed(DW,MOSS,'#77604a')); reg('Bed_FourPoster',1,2,bed(DOAK,'#8f8570',WINE,posts=OAK)); reg('Bed_Brass',1,2,bed('#8a7440','#b9ae98','#6f8178',rail=True)); reg('Bed_Healer',1,2,bed('#8f9490','#c4c4b8','#8fa39a'))
reg('Chair_Stump',1,1,F(H.stump),False); reg('Chair_HighBack',1,1,chair(OAK,WINE,34)); reg('Chair_Chintz',1,1,chair('#8a7a68','#a3857c',18,True))
reg('Table_Log',3,2,bench(3,2,WOOD)); reg('Table_House',5,2,housetable)
reg('Light_JarFlame',1,1,F(H.lantern),False); reg('Light_FloatingCandle',1,1,F(floating),False); reg('Light_Shade',1,1,F(shade),False)
reg('Heat_Fireplace',3,2,fireplace()); reg('Travel_Floo',2,1,fireplace(True,2,1))
reg('Store_Wicker',1,1,F(H.chest),False); reg('Store_Trunk',2,1,trunk); reg('Shelf_Scroll',2,1,case(2,DW,shelf_scroll)); reg('Shelf_Chained',2,1,case(2,OAK,shelf_book))
reg('Joy_Bones',1,1,F(bones),False); reg('Joy_WizardChess',1,1,F(chess),False); reg('Joy_Wireless',1,1,lambda v:O(shadow(32,58,20,5)+r(10,40,7,17,DW)+r(47,40,7,17,DW)+r(5,30,54,14,WOOD,2)+at(32,17,radio() if v!='N' else r(-17,-13,34,25,DOAK,6),1.15)),False)
reg('Decor_Charm',1,1,F(H.charm),False); reg('Decor_Armour',1,1,F(armour),False); reg('Decor_Photo',1,1,F(photo),False)
reg('Clock_Sunstone',1,1,F(sunstone),False); reg('Clock_Longcase',1,1,F(longcase),False); reg('Clock_Family',1,1,F(famclock),False)
def circle():
    s='<circle cx="96" cy="96" r="58" fill="none" stroke="#4f7470" stroke-width="4" stroke-opacity=".7"/>'
    for i in range(6):
        a=math.pi*2*i/6-math.pi/2; x,y=96+74*math.cos(a),98+70*math.sin(a); s+=O(shadow(x,y+12,17,6)+p(f'M{x-14:.0f} {y+12:.0f}l3 -34q11 -11 22 0l4 34q-14 7 -29 0Z',ST if i%2 else '#8a867c')+st(f'M{x:.0f} {y-14:.0f}v15',TEAL,4))
    return s
reg('Bench_RuneCircle',3,3,F(circle),False); reg('Bench_OpenCauldron',1,1,F(H.cauldron),False); reg('Bench_WandSpot',1,1,F(wandspot),False)
reg('Bench_Potions',3,1,bench(3,1,'#77746c',[(.18,.4,pot()),(.52,.4,flask(TEAL)),(.68,.55,flask(RUST)),(.88,.4,book(INK))]))
reg('Bench_Wandmaker',3,1,bench(3,1,OAK,[(.2,.4,stick('#a98a5d',-12)+at(0,9,stick('#6b4a35',-12))),(.55,.45,scroll()),(.85,.4,gem(WINE))]))
reg('Bench_Robes',3,1,bench(3,1,OAK,[(.26,.45,cloth(INK)),(.64,.4,spool(WINE)),(.76,.5,spool(OCH)),(.9,.4,spool(MOSS))]))
reg('Study_RuneSlab',1,1,F(H.rune_slab),False)
reg('Study_SpellDesk',3,2,bench(3,2,OAK,[(.5,.62,openbook()),(.14,.25,book(WINE)+at(2,-11,book(INK))),(.86,.3,candle()),(.8,.75,stick(LW,-20))]))
reg('Study_Archive',3,2,archive); reg('School_Lectern',1,1,lectern); reg('School_DuelStage',7,2,duel); reg('School_Greenhouse',2,4,greenhouse); reg('School_Owlery',3,3,owlery,False)
reg('Bench_MuggleArtefact',3,2,bench(3,2,'#7d8486',[(.22,.35,radio()),(.55,.6,lens()),(.85,.35,at(0,0,r(-13,-11,26,22,'#6b6f70',2)+e(0,0,6,6,'#a9b7b3')))]))
reg('Column_Ribbed',1,1,F(column),False); reg('Window_Lancet',1,1,window('lancet')); reg('Window_Sash',1,1,window('sash'))
# ---------------------------------------------------------------- 벽: 80px 칸 16개를 잇는 아틀라스
def rows(cols,ys,off,wd,line):
    """세로 줄눈이 60px(한 칸)마다 반복되는 쌓기 무늬."""
    s=''
    for i,(y0,y1) in enumerate(ys):
        for k in range(-3,8):
            x=10+off[i]+k*wd[i]; s+=f'<rect x="{x}" y="{y0}" width="{wd[i]-1.6}" height="{y1-y0-1.6}" fill="{cols[(k+i*2)%len(cols)]}"/>'
    return s
def rep60(f): return ''.join(f(10+60*k) for k in (-1,0,1))
R0=lambda x,y,w,h,c,o=1:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" opacity="{o}"/>'
WALLS={ # 윗면, 앞면 바탕, 앞면 무늬
 'Wattle':('#6b5840','#97805c',lambda:rep60(lambda x:''.join(R0(x+i*15+5,44,4,26,'#5f4a30') for i in range(4)))+R0(0,52,80,2.4,'#77603f')+R0(0,60,80,2.4,'#77603f')),
 'RuneLog':('#5f4630','#8a6a47',lambda:R0(0,55,80,2.4,'#4f3823')+rep60(lambda x:st(f'M{x+30} 48V65M{x+30} 53L{x+36} 57',TEAL,2.6))),
 'Megalith':('#5c5a55','#8b887f',lambda:rep60(lambda x:p(f'M{x} 44V70L{x+4} 70L{x+3} 44Z','#55534e','x')+p(f'M{x+34} 44L{x+31} 70H{x+34}L{x+37} 44Z','#55534e','x'))),
 'Castle':('#8f8f8f','#6f6f6f',lambda:rows(['#dcdcdc','#cdcdcd','#d6d6d6'],[(46,57),(57,69)],[0,-9],[30,20],0)),
 'Panelled':('#6e685c','#5a3f29',lambda:R0(0,44,80,10,PLASTER)+R0(0,54,80,2,'#3f2b1b')+rep60(lambda x:''.join(R0(x+i*20+2,57.5,16,10,'#77563a') for i in range(3)))),
 'Portrait':('#6e685c','#8a7a62',lambda:rep60(lambda x:R0(x+18,46,24,21,BRASS)+R0(x+21.5,49,17,15,'#4a5148')+E(x+30,55,3.6,4,'#d9b592')+R0(x+25,59,10,5,WINE))),
 'Dungeon':('#7a7a7a','#5c5c5c',lambda:rows(['#a9a9a9','#9c9c9c'],[(46,69)],[0],[30],0)+rep60(lambda x:f'<circle cx="{x+30}" cy="58" r="5" fill="none" stroke="#3a3a3a" stroke-width="2.6"/>')),
 'Brick':('#6b4a3f','#b3a08c',lambda:rows(['#9a5a46','#8f5140','#a2624d'],[(46,53),(53,60),(60,68)],[0,-7.5,0],[15,15,15],0)),
 'Wallpaper':('#75705f','#c9bfa0',lambda:rep60(lambda x:''.join(R0(x+i*12,44,6,26,'#8d9a80') for i in range(5)))+R0(0,63,80,5,'#e0d8c4')),
 'Tiled':('#9a9a9a','#a9a9a9',lambda:rows(['#ececec','#e2e2e2'],[(46,56.5),(56.5,68)],[0,0],[12,12],0))}
def wall_cell(n,i):
    top,face,pat=WALLS[n]; N,Ee,Ss,Ww=(bool(i&k) for k in (1,2,4,8)); L,Rr,T,Bt=13,67,13,67; l,q,t,b=24,56,16,46; sd=mul(face,.74); lip=mul(top,1.25); FS=[]; SD=[]; LP=[]
    pg=lambda *a:'M'+'L'.join(f'{x} {y}' for x,y in a)+'Z'
    s=R0(0,0,80,80,'#0d0b0a')+R0(L,T,Rr-L,Bt-T,top)
    for on,a in ((N,(L,0,Rr-L,T+1)),(Ss,(L,Bt-1,Rr-L,14)),(Ww,(0,T,L+1,Bt-T)),(Ee,(Rr-1,T,14,Bt-T))):
        if on: s+=R0(*a,top)
    if not Ss: FS.append(pg((0 if Ww else L,Bt),(80 if Ee else Rr,Bt),(80 if Ee else q,b),(0 if Ww else l,b)))
    else:
        if Ee: FS.append(pg((Rr,Bt),(80,Bt),(80,b),(q,b)))
        if Ww: FS.append(pg((L,Bt),(0,Bt),(0,b),(l,b)))
    for on,x,xi in ((Ee,Rr,q),(Ww,L,l)):
        if not on: SD.append(pg((x,0 if N else T),(x,80 if Ss else Bt),(xi,80 if Ss else b),(xi,0 if N else t)))
        else:
            if Ss: SD.append(pg((xi,b),(x,Bt),(x,80),(xi,80)))
            if N: SD.append(pg((xi,t),(x,T),(x,0),(xi,0)))
    if not N: LP.append(pg((0 if Ww else L,T),(80 if Ee else Rr,T),(80 if Ee else q,t),(0 if Ww else l,t)))
    else:
        if Ee: LP.append(pg((Rr,T),(80,T),(80,t),(q,t)))
        if Ww: LP.append(pg((L,T),(0,T),(0,t),(l,t)))
    s+=''.join(P(d,sd) for d in SD)+''.join(P(d,lip) for d in LP)
    if FS: k=uid(); s+=f'<clipPath id="{k}">'+''.join(P(d,'#000') for d in FS)+f'</clipPath><g clip-path="url(#{k})">{R0(0,40,80,40,face)}{pat()}</g>'
    return s
def wall_atlas(n):
    s=''.join(f'<svg x="{i%4*80}" y="{(3-i//4)*80}" width="80" height="80" viewBox="0 0 80 80">{wall_cell(n,i)}</svg>' for i in range(16))
    return s+R0(156,124,8,8,WALLS[n][0])   # 모서리 채움이 읽는 자리(여백이라 벽에는 안 보인다)
def wall_icon(n): return f'<svg width="64" height="64" viewBox="10 10 60 60">{wall_cell(n,0)}</svg>'
# ---------------------------------------------------------------- 문: 왼쪽 문짝 하나를 게임이 뒤집어 맞춘다
def leaf(k):
    b={'Hide':'#8a6a4c','OakIron':OAK,'Password':OAK,'Muggle':'#4f6b63','Platform':'#8f5140','Vanishing':'#8b887f'}[k]
    s=R0(0,10,34,44,'#14110f')+R0(0,13,31,38,b)
    if k=='Hide': s+=P('M0 51L6 44L12 51L19 43L25 51L31 45V51Z','#6b5038')+st('M4 14V40',mul(b,.75),2)
    if k=='OakIron': s+=R0(0,19,31,5,IRON)+R0(0,39,31,5,IRON)+R0(24,28,4,8,'#2a2420')
    if k=='Password': s+=R0(3,16,22,29,BRASS)+R0(6,19,16,23,'#4a5148')+E(14,28,4,4.6,'#d9b592')+R0(8,34,12,8,WINE)
    if k=='Muggle': s+=R0(4,17,20,12,mul(b,1.2))+R0(8,37,14,4,BRASS)+R0(25,29,3.5,6,BRASS)
    if k=='Platform': s+=''.join(R0(x,y,14,5.2,'#a2624d') for j,y in enumerate((14,21,28,35,42)) for x in ((0,15.5) if j%2 else (-7,8.5,24)) if x<17 or j%2==0)[:0]+''.join(R0(max(x,0),y,min(x+14,31)-max(x,0),5.6,'#a2624d') for j,y in enumerate((14,21,28,35,42)) for x in ((0,15.5) if j%2 else (-8,7.5,23)))
    if k=='Vanishing': s+=R0(0,30,31,2.4,'#5f5d57')+R0(18,13,2.4,17,'#5f5d57')+R0(9,32,2.4,19,'#5f5d57')
    return s
DOORS=('Hide','OakIron','Password','Platform','Vanishing','Muggle')
def door_icon(k): return leaf(k)+f'<g transform="translate(64 0) scale(-1 1)">{leaf(k)}</g>'
# ---------------------------------------------------------------- 바닥: 1024px = 16칸, 64px = 1칸
def floor(k):
    R=random.Random(sum(map(ord,k))); s=''
    if k=='Rush':
        s=R0(0,0,1024,1024,'#80704a')
        for y in range(0,1024,16):
            for x in range(0,1024,32): s+=R0(x+(16 if y//16%2 else 0),y+1.5,30,13,R.choice(('#8a7a52','#7a6a46','#847550')))
        return s+''.join(R0(-16,y+1.5,30,13,'#7a6a46') for y in range(16,1024,32))
    if k=='WornFlag':
        s=R0(0,0,1024,1024,'#8c8c8c')
        for y in range(0,1024,64):
            for x in range(0,1024,128): o=64 if y//64%2 else 0; c=R.choice(('#c2c2c2','#b8b8b8','#cacaca')); s+=''.join(f'<rect x="{x+o+dx+1.5}" y="{y+1.5}" width="125" height="61" rx="7" fill="{c}"/>' for dx in ((0,-1024) if x+o+128>1024 else (0,)))
    if k=='Chequer': s=R0(0,0,1024,1024,'#a8a294')+''.join(R0(x,y,64,64,'#4a4643') for y in range(0,1024,64) for x in range(y%128,1024,128))
    if k=='HouseCarpet': s=R0(0,0,1024,1024,'#dedede')+''.join(R0(x+28,y+28,8,8,'#c4c4c4') for y in range(0,1024,64) for x in range(0,1024,64))
    if k=='Lino': s=R0(0,0,1024,1024,'#9aa394')+''.join(R0(x,y,32,32,'#a6ae9f') for y in range(0,1024,32) for x in range(y%64,1024,64))
    if k=='Parquet':
        s=R0(0,0,1024,1024,'#5c4129')
        for y in range(0,1024,64):
            for x in range(0,1024,64):
                for i in range(4): c=R.choice(('#80603f','#775838','#866644')); s+=R0(x+1,y+i*16+1,62,14.4,c) if (x+y)//64%2 else R0(x+i*16+1,y+1,14.4,62,c)
    return s
FLOORS=('Rush','WornFlag','Chequer','HouseCarpet','Lino','Parquet')
# ---------------------------------------------------------------- 의복: 바닐라 체형 윤곽을 실측한 값 위에 그린다(128px)
BP={k:sorted((int(y),a,b) for y,(a,b) in v.items()) for k,v in json.load(open(os.path.join(HERE,'body_profile.json'),encoding='utf-8')).items()}
TYPES=('Male','Female','Thin','Fat','Hulk'); VIEW={'S':'south','E':'east','N':'north'}
def outline(t,v,pad,cut,ext,flare):
    """어깨부터 밑단까지의 좌우 윤곽. ext가 있으면 허리 아래를 밑단까지 넓혀 내린다."""
    q=BP[f'{t}_{VIEW[v]}']; y0,y1=q[0][0],q[-1][0]; H0=y1-y0; w=max(b-a for _,a,b in q); out=[]
    for y,a,b in q[1:-1]:
        if y>y0+H0*cut or y>119: break
        if ext is not None and y>y0+H0*.5: break
        out.append((y,a-pad,b+pad))
    if ext is not None:
        _,a,b=out[-1]; m=max(out,key=lambda o:o[2]-o[1]); c=(a+b)/2; hw=max((m[2]-m[1])/2*flare,(b-a)/2+3); hem=min(y1+ext,118); c2=c-(3 if v=='E' else 0)
        for k in (.2,.4,.6,.8,1):
            yy=q[0][0]+H0*.5+(hem-q[0][0]-H0*.5)*k; _,qa,qb=min(q,key=lambda o:abs(o[0]-yy)); out.append((yy,min(a+(c2-hw-a)*k,qa-pad*.6),max(b+(c2+hw-b)*k,qb+pad*.6)))
    y,a,b=out[0]; top=[(y0-pad*.6,a+(b-a)*.24,b-(b-a)*.24)]
    return top+out
def garment(t,v,c,pad=1.5,cut=1,ext=None,flare=1.05,feats=()):
    o=outline(t,v,pad,cut,ext,flare); L=[(a,y) for y,a,b in o]; Rr=[(b,y) for y,a,b in o]; d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in Rr)+f'Q{(L[-1][0]+Rr[-1][0])/2:.1f} {L[-1][1]+4:.1f} '+'L'.join(f'{x:.1f} {y:.1f}' for x,y in L[::-1])+'Z'
    y0,yh=o[0][0],o[-1][0]; X=lambda y:next(((a+(a2-a)*(y-p0)/(p1-p0),b+(b2-b)*(y-p0)/(p1-p0)) for (p0,a,b),(p1,a2,b2) in zip(o,o[1:]) if p0<=y<=p1),o[-1][1:]); neck=min(63,y0+(yh-y0)*.34)
    s=''
    def band(ya,yb,col): a,b=X((ya+yb)/2); return P(f'M{a-6:.1f} {ya:.1f}Q{(a+b)/2:.1f} {ya+4:.1f} {b+6:.1f} {ya:.1f}V{yb:.1f}Q{(a+b)/2:.1f} {yb+4:.1f} {a-6:.1f} {yb:.1f}Z',col)
    cx=lambda y:(X(y)[0]+X(y)[1])/2
    if v=='E': a,b=X((y0+yh)/2); s+=P(f'M{a-8} {y0-4}H{a+(b-a)*.36:.1f}L{a+(b-a)*.26:.1f} {yh+4}H{a-8}Z','#000',o=.14)
    for f in feats:
        k,col=f[0],f[1]; w=f[2] if len(f)>2 else None
        if k=='open':     # 앞이 열려 보이는 안쪽 옷
            w=w or 7
            if v=='S': s+=P(f'M{cx(y0)-w*.6} {y0-4}L{cx(yh)-w*1.25} {yh+5}H{cx(yh)+w*1.25}L{cx(y0)+w*.6} {y0-4}Z',col)
            if v=='E': s+=P(f'M{X(neck)[1]-w*.7} {y0-4}L{X(yh)[1]-w*1.1} {yh+5}H{X(yh)[1]+9}V{y0-4}Z',col)
        if k=='line' and v!='N': x=cx(neck) if v=='S' else X(neck)[1]-6; x2=cx(yh) if v=='S' else X(yh)[1]-7; s+=st(f'M{x} {y0}L{x2} {yh+3}',col,w or 2)
        if k=='lapel':
            if v=='S': s+=P(f'M{cx(neck)-15} {neck-8}L{cx(neck)-3} {neck+18}L{cx(neck)} {neck-4}Z',col)+P(f'M{cx(neck)+15} {neck-8}L{cx(neck)+3} {neck+18}L{cx(neck)} {neck-4}Z',col)
            if v=='E': s+=P(f'M{X(neck)[1]-17} {neck-9}L{X(neck)[1]-4} {neck+17}L{X(neck)[1]+4} {neck-9}Z',col)
        if k=='collar': s+=band(y0-6,neck+(w or 3),col)
        if k=='hem': s+=band(yh-(w or 8),yh+6,col)
        if k=='belt': y=y0+(yh-y0)*.62; s+=band(y,y+(w or 6),col)
        if k=='chest': y=neck+4; s+=band(y,y+(w or 9),col)
        if k=='tie' and v!='N': x=cx(neck) if v=='S' else X(neck+8)[1]-5; s+=P(f'M{x-3} {neck-4}H{x+3}L{x+5} {neck+17}L{x} {neck+23}L{x-5} {neck+17}Z',col)
        if k=='stripes':
            for i in range(1,5): y=neck+(yh-neck)*i/5; s+=band(y,y+3.6,col)
        if k=='patch' and v!='N': x=cx(neck)+(8 if v=='S' else 2); s+=E(x,neck+11,4.4,4.4,col)
        if k=='back' and v=='N': y=neck+8; s+=E(cx(y),y+8,9,9,col)
    return mass([d],mul(c,.86) if v=='N' else c,'#14110f',3.1,s)
def cape(t,v,c,trim):   # 등을 덮고 앞이 벌어진 망토
    if v=='S':
        o=outline(t,v,4,1,3,1.2); k=uid(); cx=(o[0][1]+o[0][2])/2; yh=o[-1][0]; s=''
        for sg in (-1,1): pts=[((b if sg>0 else a),y) for y,a,b in o]; d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in [(cx,o[0][0]+6)]+pts+[(cx+sg*(abs(pts[-1][0]-cx)*.42),yh)])+'Z'; s+=mass([d],c,'#14110f',3.1)
        return s+E(cx,66,4.6,4.6,trim,'#14110f',2.2)
    return garment(t,v,c,4,1,3,1.2,[('collar',mul(c,.8),5)])
def scarf(t,v,c,c2):
    q=BP[f'{t}_{VIEW[v]}']; y,a,b=min(q,key=lambda o:abs(o[0]-60)); a+=2; b-=2; cx=(a+b)/2; w=(b-a)/2; w=min(w,24); tail=''
    if v=='S': tail=f'M{cx+4} 64L{cx+15} 64L{cx+16} 92H{cx+5}Z'
    if v=='E': tail=f'M{cx-w+1} 62L{cx-w+11} 64L{cx-w+5} 90L{cx-w-5} 87Z'
    if v=='N': tail=f'M{cx-14} 64H{cx-4}L{cx-5} 90H{cx-15}Z'
    ring=f'M{cx-w} 54Q{cx} 64 {cx+w} 54Q{cx+w+3} 66 {cx} 71Q{cx-w-3} 66 {cx-w} 54Z'
    x0={'S':cx+3,'E':cx-w-7,'N':cx-17}[v]
    return mass([tail],c,'#14110f',2.2,R0(x0,72,22,5,c2)+R0(x0,82,22,5,c2))+mass([ring],c,'#14110f',2.2,''.join(P(f'M{cx+k*w-3} 50H{cx+k*w+3}V76H{cx+k*w-3}Z',c2) for k in (-.55,0,.55)))
def gloves(t,v):
    q=BP[f'{t}_{VIEW[v]}']; y,a,b=min(q,key=lambda o:abs(o[0]-(q[0][0]*.4+q[-1][0]*.6))); m=lambda x,s:mass([f'M{x-6} {y-8}H{x+6}L{x+7} {y+5}Q{x} {y+13} {x-7} {y+5}Z'],'#7a5a3c','#14110f',2.2,R0(x-9,y-9,18,6,'#a08a66'))
    return m(a+2,-1)+m(b-2,1) if v!='E' else m((a+b)/2+4,1)
def bonebelt(t,v):
    q=BP[f'{t}_{VIEW[v]}']; y,a,b=min(q,key=lambda o:abs(o[0]-(q[0][0]*.36+q[-1][0]*.64))); cx=(a+b)/2
    s=mass([f'M{a-1} {y-3}Q{cx} {y+3} {b+1} {y-3}V{y+4}Q{cx} {y+10} {a-1} {y+4}Z'],'#6b5038','#14110f',2.2)
    return s+(''.join(mass([limb([(x,y+4),(x+1,y+16)],5,3.4)],BONE,'#14110f',1.1) for x in ((cx-11,cx,cx+11) if v=='S' else (b-9,))) if v!='N' else '')
RB=dict(pad=3,ext=5,flare=1.12)
W={ # 이름: 그리는 함수(체형, 방향)
 'DruidTunic':lambda t,v:garment(t,v,'#8a7a55',pad=1.5,ext=-4,flare=1.02,feats=[('belt','#5a422e',6)]),
 'MossCloak':lambda t,v:cape(t,v,'#5f6b45',BONE),
 'SchoolUniform':lambda t,v:garment(t,v,'#c9c4b6',pad=.8,feats=[('tie',WINE),('hem','#4a4a4c',30)]),
 'SchoolVest':lambda t,v:garment(t,v,'#6b6e70',pad=1.4,cut=.72,feats=[('open','#c9c4b6',4),('hem',WINE,4)]),
 'HealerRobe':lambda t,v:garment(t,v,'#a3b59a',**RB,feats=[('belt','#d9d6c8',6),('patch','#d9d6c8')]),
 'QuidditchKit':lambda t,v:garment(t,v,WINE,pad=3,ext=1,flare=1.08,feats=[('chest',OCH,10),('back',OCH)]),
 'DressRobe':lambda t,v:garment(t,v,'#3f3a4a',**RB,feats=[('open','#8f7f9a',8),('lapel','#2c2834')]),
 'AurorCoat':lambda t,v:garment(t,v,'#4f4036',**RB,feats=[('line','#2a211b',2.4),('lapel','#352a23'),('belt','#2a211b',5)]),
 'HideJacket':lambda t,v:garment(t,v,'#5b6b52',pad=3.4,cut=.86,feats=[('line','#38432f',2.4),('stripes','#4a5842')]),
 'KnitJumper':lambda t,v:garment(t,v,'#7e3f3a',pad=2.2,cut=.84,feats=[('chest',OCH,7),('hem','#66322e',6)]),
 'Tweed':lambda t,v:garment(t,v,'#85755a',pad=1.8,cut=.92,feats=[('open',BONE,5),('lapel','#6a5c46'),('tie',MOSS)]),
 'Denim':lambda t,v:garment(t,v,'#56687c',pad=2.6,cut=.8,feats=[('line','#38465a',2.4),('collar','#465670',2)]),
 'MuggleDisguise':lambda t,v:garment(t,v,'#a08a4c',pad=3,ext=0,flare=1.04,feats=[('stripes','#6b7f8a'),('collar','#8f5b6b',3)]),
 'MinistrySuit':lambda t,v:garment(t,v,'#3c4048',pad=2.8,ext=2,flare=1.04,feats=[('open','#c9c4b6',5),('lapel','#2b2e35'),('tie','#8a7440')]),
 'FlakRobe':lambda t,v:garment(t,v,'#4a4d48',**RB,feats=[('chest','#6c7168',24),('belt','#2f312e',5)]),
 'BoneBelt':bonebelt,'ThickGloves':gloves}
for i,(c,fs) in enumerate((('#5d5a55',[('hem','#7a766e',6)]),('#3f4a5c',[('hem','#9a9c9a',6)]),('#4a3f58',[('open','#75688a',7),('hem','#9a9c9a',5)]),('#6a3040',[('open','#3a2028',7),('hem',OCH,7),('collar',OCH,3)]),('#2f4a52',[('open','#c4b48a',8),('hem',OCH,9),('belt',OCH,5),('collar',OCH,3)])),1): W[f'Robe{i}']=lambda t,v,c=c,fs=fs:garment(t,v,c,**RB,feats=fs)
HOUSES={'Gryffindor':('그리핀도르','#7e3530','#b59a4e'),'Hufflepuff':('후플푸프','#b8974a','#35312c'),'Ravenclaw':('래번클로','#3a4e6b','#8c6b4a'),'Slytherin':('슬리데린','#3c5b47','#9a9c9a')}
for h,(_,a,b) in HOUSES.items():
    W['SchoolRobe_'+h]=lambda t,v,a=a:garment(t,v,'#33322f',**RB,feats=[('open',a,8),('lapel',a)]); W['HouseScarf_'+h]=lambda t,v,a=a,b=b:scarf(t,v,a,b)
def pointed(v):
    d={'S':('M43 50Q50 22 70 10Q74 22 85 50Z','M22 52Q64 34 106 52Q64 68 22 52Z'),'E':('M42 50Q40 24 26 12Q58 14 84 50Z','M20 54Q62 34 106 50Q66 68 20 54Z'),'N':('M43 50Q54 22 58 10Q78 22 85 50Z','M22 52Q64 34 106 52Q64 68 22 52Z')}[v]
    return mass([d[0]],'#3b3835','#14110f',2.6,P('M36 42Q64 34 92 42V52H36Z',WINE))+mass([d[1]],'#46423e','#14110f',2.6)
def hood(v):
    d={'S':'M36 74Q32 32 64 28Q96 32 92 74L82 70Q84 48 64 46Q44 48 46 70Z','E':'M32 76Q28 32 62 28Q86 30 88 48Q70 46 66 58Q64 70 58 80Z','N':'M35 78Q30 32 64 28Q98 32 93 78Q64 90 35 78Z'}[v]; x=64 if v!='E' else 54
    fe=lambda x,y,a,c:f'<g transform="rotate({a} {x} {y})">'+mass([f'M{x-4} {y}Q{x-5} {y-18} {x} {y-24}Q{x+5} {y-18} {x+4} {y}Z'],c,'#14110f',1.2)+'</g>'
    return fe(x-10,34,-24,BONE)+fe(x+10,34,24,BONE)+fe(x,32,0,RUST)+mass([d],'#7a5f42','#14110f',2.6)
HATS={'PointedHat':pointed,'FeatherHood':hood}
