"""숲속 오두막의 허름한 마법사: 독자 디자인 시안. 64px = 1칸.
사용: python3 hut_art.py  ->  map.svg/png, sheet.svg/png"""
import random, os, sys, math
O='#23201d'; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../tools')); import ww_env as E
HERE=os.path.dirname(os.path.abspath(__file__))
WOOD,DW,LW='#80603f','#5a422e','#a08058'; ST,DST='#7d7a72','#5f5d57'
MOSS,DMOSS='#5f6b45','#46513a'; CREAM='#cbbf9f'; OCH='#b08a45'; RUST='#8f5138'; TEAL='#4f7470'; BONE='#d3c9ae'
CSS=f'''.o{{stroke:{O};stroke-width:1.3;stroke-opacity:.5;stroke-linejoin:round;stroke-linecap:round}}
.l{{fill:none;stroke:{O};stroke-width:1.2;stroke-opacity:.2;stroke-linecap:round;stroke-linejoin:round}}
.s{{fill:#000;fill-opacity:.17}}.h{{fill:#fff;fill-opacity:.13}}.t{{fill:none;stroke-width:1.6;stroke-linecap:round}}'''
def r(x,y,w,h,f,rx=2,c='o'): return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}"/>'
def e(x,y,a,b,f,c='o'): return f'<ellipse class="{c}" cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}"/>'
def p(d,f='none',c='o'): return f'<path class="{c}" d="{d}" fill="{f}"/>'
def sh(x,y,w,h,rx=2): return f'<rect class="s" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
def hi(x,y,w,h,rx=2): return f'<rect class="h" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
def ln(d): return f'<path class="l" d="{d}"/>'
def st(d,c,w=1.6): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def shadow(x,y,a,b): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#000" fill-opacity=".22"/>'
def flame(x,y,k=1): return f'<g transform="translate({x} {y}) scale({k})">'+p('M0 0C-11 -4 -9 -15 -3 -22C-3 -15 3 -17 3 -27C11 -18 13 -5 0 0Z','#c9803c')+p('M0 -2C-5 -5 -3 -11 1 -14C5 -9 5 -4 0 -2Z','#e3c069','x')+'</g>'

# ------------------------------------------------ 오브젝트 (칸 크기, 그림)
def fern_bed():
    return shadow(32,120,28,6)+r(5,5,54,118,DW,5)+r(10,10,44,104,MOSS,4)+r(13,11,38,20,CREAM,6)+r(8,44,48,74,'#77604a',5)+r(8,44,48,11,'#94806a',4)
def stump(): return shadow(32,50,22,7)+p('M13 28L11 48Q32 60 53 48L51 28Z',DW)+e(32,28,20,12,LW)+e(32,28,11,6.4,'#8f7049','x')
def table():
    s=shadow(96,118,86,8)+r(16,92,13,26,DW)+r(163,92,13,26,DW)+r(6,18,180,84,WOOD,4)
    for y in (46,74): s+=st(f'M10 {y}h172','#6b4f33',2)
    return s+p('M76 46q12 -6 22 0q11 -6 23 0l2 25q-13 -5 -25 0q-12 -5 -24 0Z',BONE)+r(146,42,10,18,CREAM)+flame(151,42,.55)
def hearth():
    s=shadow(96,120,92,8)+p('M6 10L186 10L188 118L4 118Z',ST)
    for x,y,w in ((12,24,38),(144,34,36),(10,62,30),(150,74,32),(16,94,26),(74,20,40)): s+=r(x,y,w,18,'#8a867c',7,'x')
    s+=p('M46 118L46 74Q48 42 96 42Q144 42 146 74L146 118Z',DST)+p('M56 118L56 76Q58 52 96 52Q134 52 136 76L136 118Z','#2a2420')
    return s+r(66,104,60,10,DW,4)+flame(82,104,1.15)+flame(112,104,1.1)+flame(97,104,1.6)+r(0,2,192,14,DW,3)
def cauldron(): return shadow(32,56,24,7)+r(12,50,40,8,DW,3)+flame(23,56,.6)+flame(42,56,.6)+p('M9 26Q5 52 32 53Q59 52 55 26Z','#494a49')+e(32,25,25,10,'#5a5b59')+e(32,25,19,6.6,'#7a8a4d')+st('M42 24L54 4',LW,4.4)
def carve_bench(): return shadow(64,58,58,6)+r(10,42,11,18,DW)+r(107,42,11,18,DW)+r(4,14,120,32,WOOD,3)+st('M22 36L30 18',LW,5)+st('M38 36L46 18','#6b4a35',5)+p('M70 34l24 -8l4 5l-24 8Z','#a7a69e')+p('M94 26l14 -5l4 6l-14 5Z',RUST)
def jar_shelf():   # 단마다 큰 병 몇 개만
    s=shadow(64,60,60,5)+r(4,2,120,58,DW,3)+r(10,8,108,46,'#3e2f24',1)
    for y,g in ((29,((16,TEAL),(38,'#6f7d4a'),(88,OCH))),(54,((26,RUST),(66,TEAL),(94,'#6f7d4a')))):
        for x,c in g: s+=r(x,y-15,16,15,c,4)+r(x+4,y-18,8,4,LW,1,'x')
        s+=r(6,y,116,4,WOOD,1)
    return s
def scroll_rack():
    s=shadow(64,60,58,5)+r(4,4,120,56,DW,3)+r(10,10,108,44,'#3e2f24',2,'x')
    for y,xs in ((23,(24,44,64,104)),(43,(24,64,84,104))): s+=''.join(e(x,y,8,8,CREAM)+e(x,y,3,3,'#8f8266','x') for x in xs)
    return s
def rune_slab(): return shadow(32,58,25,6)+p('M9 56L12 20Q18 5 34 5Q52 8 53 22L56 56Q32 62 9 56Z',ST)+st('M32 15v30M32 22l9 8M32 33l-9 8',TEAL,4)
def chest(): return shadow(32,57,27,5)+r(6,22,52,35,'#8f7047',4)+r(4,12,56,16,'#ad8e5d',6)+r(27,22,10,11,DW)
def herb_rack(): return shadow(64,60,56,5)+r(8,8,7,52,DW)+r(113,8,7,52,DW)+r(3,6,122,7,WOOD,3)+''.join(p(f'M{x} 12l-11 28q11 9 22 0Z',c) for x,c in ((34,MOSS),(64,'#7d7a4a'),(94,DMOSS)))
def lantern(): # 유리병 불꽃
    return shadow(32,56,14,5)+r(20,24,24,31,'#a9b39a',7)+flame(32,51,.85)+r(22,18,20,8,DW,2)+f'<path class="o" d="M23 18q9 -15 18 0" fill="none"/>'+hi(23,29,4,20,2)
def broom(): return shadow(32,58,12,4)+st('M42 2L30 38',O,7)+st('M42 2L30 38',LW,3.6)+p('M25 34l11 4l2 22q-11 4 -22 -3Z','#a08545')+ln('M27 42l-5 14M30 42l-2 17M33 42l1 17')+p('M25 34l11 4l-1 5l-12 -4Z',RUST)
def logs():
    s=shadow(32,57,28,5)
    for y,xs in ((48,(13,32,51)),(33,(22,42)),(19,(32,))):
        for x in xs: s+=e(x,y,10,9,LW)+f'<circle class="l" cx="{x}" cy="{y}" r="5"/>'
    return s
def books(): return shadow(32,55,22,5)+r(12,42,40,13,RUST)+r(15,29,34,13,TEAL)+r(12,16,36,13,OCH)
def charm(): return f'<path class="o" d="M32 0v13" fill="none"/><circle cx="32" cy="24" r="11" fill="none" stroke="{O}" stroke-width="5"/><circle cx="32" cy="24" r="11" fill="none" stroke="{LW}" stroke-width="2.4"/>'+ln('M24 17l16 14M40 17l-16 14M32 13v22')+p('M23 35l-4 17l7 -3l0 -13Z',TEAL)+p('M32 36l-3 21l7 -2l0 -19Z',BONE)+p('M41 35l5 15l-7 -1l-2 -12Z',RUST)
def barrel(): return shadow(32,57,20,5)+p('M14 14Q7 34 14 54Q32 61 50 54Q57 34 50 14Z',WOOD)+p('M10 32q22 8 44 0l0 7q-22 8 -44 0Z',DST)+e(32,14,18,7,'#5d7479')
def rug(w=256,h=192): return r(6,8,w-12,h-16,'#6d4b3a',10)+r(22,24,w-44,h-48,'#5c5646',6,'x')
def chop(): return stump()+st('M34 27L55 4',O,7)+st('M34 27L55 4',LW,3.6)+p('M27 21l9 -9l11 9l-10 11Q31 31 27 21Z','#92928b')
def perch():
    return shadow(32,58,13,4)+r(29,26,6,32,DW)+r(14,24,36,6,WOOD,3)+p('M21 26Q18 5 32 4Q46 5 43 26Q32 33 21 26Z','#8d7a5d')+p('M22 9l1 -8l6 5ZM42 9l-1 -8l-6 5Z','#6f5e47')+e(27,12,4.4,4.4,BONE)+e(37,12,4.4,4.4,BONE)+e(27,12,1.6,1.6,O,'x')+e(37,12,1.6,1.6,O,'x')+p('M30 15h4l-2 5Z',OCH)+ln('M26 22l2 3l2 -3l2 3l2 -3l2 3l2 -3')
def rune_circle():
    s='<circle cx="96" cy="96" r="82" fill="#5b5840" fill-opacity=".55"/>'+f'<circle cx="96" cy="96" r="54" fill="none" stroke="{TEAL}" stroke-width="3" stroke-dasharray="14 9" stroke-opacity=".8"/>'+st('M96 62L124 114L68 114Z',TEAL,2.4)
    for i in range(8):
        a=math.pi*2*i/8-.4; x,y=96+76*math.cos(a),96+70*math.sin(a); h=22+(i*7)%13
        s+=shadow(x,y+8,14,5)+p(f'M{x-11:.0f} {y+8:.0f}l3 {-h}q9 -8 16 1l4 {h-1}q-12 6 -23 0Z',[ST,'#878379',DST][i%3])+st(f'M{x:.0f} {y-h+14:.0f}v9m0 -6l4 3',TEAL,2)
    return s+e(96,99,12,9,'#3a342d')+flame(96,102,.8)
def well():
    s=shadow(64,112,50,10)+e(64,82,48,32,ST)
    for i in range(9):
        a=math.pi*i/8; x=64+45*math.cos(a); y=84+28*math.sin(a); s+=r(x-10,y-8,20,17,[ST,'#878379','#716e66'][i%3],6)
    return s+e(64,76,33,18,'#2d3b3e')+e(58,78,14,5,'#56737a','x')+r(16,14,8,66,DW)+r(104,14,8,66,DW)+r(18,34,92,7,WOOD,3)+st('M64 40v22',CREAM,2.4)+r(55,56,18,15,'#77604a')+p('M4 20L64 -10L124 20L118 28L64 4L10 28Z','#8a7a4c')
def mush(): return p('M22 54q-1 -14 2 -22h8q3 10 1 22Z',BONE)+p('M10 34Q12 14 28 14Q44 16 46 34Q28 40 10 34Z',RUST)+e(22,24,3,2.4,BONE,'x')+e(34,27,3.4,2.6,BONE,'x')+p('M44 56v-12h6v12Z',BONE)+p('M38 46Q40 34 47 34Q55 36 56 46Q47 50 38 46Z','#a0694a')
def rock(): return shadow(32,50,25,7)+p('M8 48L13 27L28 16L46 21L57 42L53 51Q30 58 8 48Z',ST)+p('M28 16L31 33L13 27M31 33L46 21M31 33L36 53',c='l')+p('M8 48q3 -9 12 -7q7 4 6 11Z',MOSS)
def fern():
    s=''
    for a in (-70,-42,-15,15,42,70):
        s+=f'<g transform="rotate({a} 32 54)">'+p('M32 54Q24 34 32 14Q40 34 32 54Z',MOSS if a%4 else '#6d7749')+ln('M32 52V20M32 42l-4 -4M32 42l4 -4M32 32l-3 -4M32 32l3 -4')+'</g>'
    return s
def crop(kind): 
    if kind==0: return p('M32 54Q14 48 13 32Q27 32 32 48Q36 28 51 30Q51 48 32 54Z',MOSS)+ln('M32 53l-13 -17M33 52l12 -18')+e(32,36,6,6,TEAL)+e(32,36,2,2,BONE,'x')
    return ''.join(p(f'M{x} 56q-2 -18 0 -30q5 12 2 30Z','#6d7749')+e(x,24,3.6,6,OCH) for x in (17,28,39,49))
def tree(kind,seed=0):
    R=random.Random(seed*7+kind); s=shadow(64,144,36,9)
    if kind==0: # 활엽수
        s+=p('M54 146Q58 112 53 84L75 84Q70 114 78 146Q64 152 54 146Z',DW)+ln('M61 96v36M68 100v34')
        g=['#566343','#5f6d48','#4c593d']
        for x,y,a in ((38,76,30),(90,74,31),(64,86,30),(44,46,30),(84,44,30),(64,28,27)): s+=e(x+R.randint(-3,3),y,a,a*.86,R.choice(g))
        s+=p('M38 40q9 -14 24 -14M72 58q12 -2 20 5M30 72q6 -10 18 -8',c='l')+p('M46 94Q66 112 92 90Q100 84 96 100Q66 120 40 98Z','#000','s')
    elif kind==1: # 침엽수
        s+=r(57,118,14,30,DW)
        for i,(y,w) in enumerate(((128,44),(98,37),(70,29),(44,20))): s+=p(f'M64 {y-50}L{64+w} {y}Q{64+w*.6} {y-7} {64+w*.45} {y+4}Q64 {y-5} {64-w*.45} {y+4}Q{64-w*.6} {y-7} {64-w} {y}Z',['#3f5042','#46594a','#4c6050','#546957'][i])+ln(f'M{64-w*.4} {y-9}l6 -9M{64+w*.35} {y-10}l-5 -9')
    else: # 마른 고목
        s+=p('M52 146Q60 112 52 82L30 58L33 54L55 70L52 30L58 28L66 66L88 36L92 40L74 82Q70 114 80 146Q64 152 52 146Z','#6e6152')+ln('M62 90v42M68 100v32M58 60l4 16')+e(63,104,5,8,'#2f2823')+p('M50 144q2 -12 12 -9q4 6 2 13Z',MOSS)
    return s
def door(): return r(3,14,58,38,DW,2)+''.join(r(6+i*13,16,13,34,[WOOD,'#896846'][i%2],1) for i in range(4))+r(5,22,54,5,DST,1)+r(5,40,54,5,DST,1)+e(50,33,3,3,OCH)

# ------------------------------------------------ 인물: 128x160
SK={'a':'#d9b592','b':'#a9795a','c':'#e0c2a2'}
def pawn(kind,face='south'):
    E=face=='east'; N=face=='north'; s=shadow(64,146,30,7); sk=SK[{'wizard':'a','apprentice':'b','herbalist':'c'}[kind]]
    coat={'wizard':'#5f6b45','apprentice':'#7c6a55','herbalist':'#7b5f4a'}[kind]; hair={'wizard':'#9a8a75','apprentice':'#3b2d26','herbalist':'#7d472e'}[kind]; cx=67 if E else 64
    s+=p('M44 82Q64 70 84 82Q92 104 98 136Q82 148 64 147Q46 148 30 136Q36 104 44 82Z' if not E else 'M50 82Q65 72 79 82Q87 106 88 138Q76 148 64 147Q50 147 42 138Q42 106 50 82Z',coat)
    if kind=='wizard':
        if not N: s+=p(f'M{cx-6} 84L{cx-10} 146L{cx+10} 146L{cx+6} 84Z','#8a7a5c','x')
        s+=p(f'M{cx-23} 80Q{cx} 92 {cx+23} 80Q{cx+24} 92 {cx} 96Q{cx-24} 92 {cx-23} 80Z',OCH)
    elif kind=='apprentice': s+=p(f'M{cx-25} 82Q{cx} 68 {cx+25} 82Q{cx+30} 100 {cx} 104Q{cx-30} 100 {cx-25} 82Z',TEAL)
    elif not N: s+=p(f'M{cx-13} 92h26l6 48q-19 7 -38 0Z',BONE)
    s+=e(cx,52,25,27,hair if N else sk)
    if not N:
        for x in ((80,) if E else (54,74)): s+=e(x,54,2.4,3.2,O,'x')
    if kind=='wizard':
        if not N: s+=p(f'M{cx-23} 60Q{cx} 72 {cx+23} 60Q{cx+22} 84 {cx+(6 if E else 0)} 92Q{cx-22} 84 {cx-23} 60Z',hair)
        s+=p(f'M{cx-24} 40Q{cx-20} 14 {cx+2} 6Q{cx+18} 4 {cx+27} 16Q{cx+16} 18 {cx+24} 40Z','#5b4a3b')+p(f'M{cx-41} 44Q{cx} 26 {cx+41} 44Q{cx} 52 {cx-41} 44Z','#675443')
    elif kind=='apprentice':
        if not N: s+=p(f'M{cx-26} 54Q{cx-29} 22 {cx} 22Q{cx+29} 22 {cx+(20 if E else 26)} {40 if E else 54}Q{cx+14} 36 {cx} 38Q{cx-16} 38 {cx-26} 54Z',hair)
    else:
        s+=p(f'M{cx-28} 60Q{cx-32} 20 {cx} 20Q{cx+32} 20 {cx+(20 if E else 28)} {40 if E else 60}Q{cx+(12 if E else 20)} 38 {cx} 38Q{cx-20} 38 {cx-28} 60Z' if not N else f'M{cx-28} 58Q{cx-30} 20 {cx} 20Q{cx+30} 20 {cx+28} 58Q{cx} 82 {cx-28} 58Z','#9c8c62')
    return s
def outlined(f):
    """안쪽 선은 약하게 두고, 합친 모양의 바깥에만 굵은 검은 선을 두른다."""
    def g(*a,**k): return '<filter id="ol" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB"><feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="linear" slope="4" intercept="-2.4"/></feComponentTransfer><feMorphology in="a" operator="dilate" radius="1.7" result="d"/><feFlood flood-color="#14110f"/><feComposite in2="d" operator="in" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><g filter="url(#ol)">'+f(*a,**k)+'</g>'
    return g
for _n in 'fern_bed stump table hearth cauldron carve_bench jar_shelf scroll_rack rune_slab chest herb_rack lantern broom logs books charm barrel perch chop well crop pawn'.split(): globals()[_n]=outlined(globals()[_n])

# ------------------------------------------------ 배치
T=64
def at(x,y,art,k=1.0,rot=None):
    return f'<g transform="translate({x*T:.1f} {y*T:.1f}) scale({k})">{art}</g>'
def pw(x,y,kind,face='south'): return (y+1.0,at(x-.75,y-1.15,pawn(kind,face),.86))
def wall_map(cells):
    s='';S=set(cells)
    for x,y in cells: s+=f'<rect x="{x*T-1}" y="{y*T+8}" width="66" height="66" fill="#000" fill-opacity=".22"/>'
    for x,y in sorted(cells,key=lambda c:c[1]):
        X,Y=x*T,y*T; n=lambda a,b:(x+a,y+b) in S; hor=n(1,0) or n(-1,0)
        s+=f'<rect x="{X}" y="{Y}" width="64" height="64" fill="{DW}"/>'
        if hor or not (n(0,1) or n(0,-1)):
            for i,c in enumerate(('#8a6a47','#7b5c3d','#6d5136')): s+=f'<rect x="{X}" y="{Y+i*21.3:.1f}" width="64" height="21.4" fill="{c}"/><path class="l" d="M{X} {Y+(i+1)*21.3:.1f}h64M{X+8+i*9} {Y+i*21.3+11:.1f}h{26-i*4}"/>'
        else:
            for i,c in enumerate(('#6d5136','#8a6a47','#7b5c3d')): s+=f'<rect x="{X+i*21.3:.1f}" y="{Y}" width="21.4" height="64" fill="{c}"/><path class="l" d="M{X+(i+1)*21.3:.1f} {Y}v64M{X+i*21.3+10:.1f} {Y+9+i*8}v{24-i*3}"/>'
        if hor and (n(0,1) or n(0,-1)): s+=e(X+32,Y+32,23,22,LW)+f'<circle class="l" cx="{X+32}" cy="{Y+32}" r="15"/><circle class="l" cx="{X+32}" cy="{Y+32}" r="8"/>'
        elif (x*5+y*3)%4==0: s+=p(f'M{X+6} {Y+64}q3 -17 17 -13q13 2 12 13Z',MOSS)
        for a,b,d in ((0,-1,f'M{X} {Y}h64'),(0,1,f'M{X} {Y+64}h64'),(-1,0,f'M{X} {Y}v64'),(1,0,f'M{X+64} {Y}v64')):
            if not n(a,b): s+=f'<path d="{d}" stroke="{O}" stroke-width="3" stroke-linecap="square"/>'
    return s
def build_map():
    R=random.Random(21); W,H=40*T,20*T
    s=f'<rect width="{W}" height="{H}" fill="#5c5f41"/>'
    for _ in range(260): x,y=R.random()*W,R.random()*H; s+=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{R.randint(20,90)}" ry="{R.randint(14,50)}" fill="{R.choice(["#54583b","#666846","#5b5439","#4f5539"])}" fill-opacity=".4"/>'
    for _ in range(900):
        x,y=R.random()*W,R.random()*H; s+=f'<path d="M{x:.0f} {y:.0f}l-3 -8M{x+3:.0f} {y:.0f}l1 -10M{x+6:.0f} {y:.0f}l4 -7" stroke="{R.choice(["#737a4e","#474d34","#7d7f55"])}" stroke-width="1.7" fill="none"/>'
    # 흙길, 연못
    path='M1056 1000Q1050 1120 960 1300M1056 1050Q1400 1130 1870 960Q1960 900 1960 610M1040 1080Q700 1130 520 980Q360 860 350 700'
    for c,w in (('#4f4731',84),('#75674a',70),('#7f7152',44)): s+=f'<path d="{path}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-opacity=".85"/>'
    s+=p('M2130 1290Q2110 1130 2230 1090Q2350 1010 2470 1070L2570 1060L2570 1290Z','#6d6246','x')+p('M2165 1290Q2150 1160 2260 1120Q2360 1050 2470 1105L2570 1100L2570 1290Z','#3f5a5b')+st('M2260 1170h70M2380 1210h90M2230 1240h50M2440 1140h60','#6b8a88',3)
    # 텃밭
    s+=r(30*T,5*T,6*T,5*T,'#4d3c2c',8)
    for i in range(5): s+=r(30*T+8,5*T+10+i*T,6*T-16,44,'#5d4934',12,'x')+ln(f'M{30*T+20} {5*T+32+i*T}h340')
    # 실내 바닥
    for y in range(4,16):
        x=11*T
        while x<29*T:
            w=min(R.choice([128,160,192,224]),29*T-x)
            for k in range(2): s+=f'<rect x="{x}" y="{y*T+k*32}" width="{w}" height="32" fill="{R.choice(["#725941","#6a523b","#785f46","#6e553d"])}" stroke="{O}" stroke-opacity=".35" stroke-width="1.2"/>'
            x+=w
    for _ in range(26): x,y=R.randint(12*T,27*T),R.randint(6*T,14*T); s+=st(f'M{x} {y}l{R.randint(-14,14)} {R.randint(-9,9)}','#a89560',2)
    s+=f'<rect x="{12*T}" y="{5*T}" width="{16*T}" height="22" fill="#000" fill-opacity=".25"/>'
    s+=at(14,8.4,rug())+at(24,8.4,rug(),.72)
    cells=[(x,y) for x in range(11,29) for y in (4,15) if not (y==15 and x==16)]+[(x,y) for x in (11,28) for y in range(5,15)]+[(22,y) for y in range(5,15) if y!=11]
    s+=wall_map(cells)+at(16,15,door())+at(22,11,f'<g transform="rotate(90 32 32)">{door()}</g>')
    for x,y in ((13,4),(25,4),(19,15)): s+=r(x*T+4,y*T+18,120 if x==25 else 56,27,'#8fa09a',2)+ln(f'M{x*T+32} {y*T+18}v27')+(ln(f'M{x*T+64} {y*T+18}v27M{x*T+96} {y*T+18}v27') if x==25 else '')
    it=[]
    def put(x,y,art,h=1,k=1): it.append((y+h,at(x,y,art,k)))
    put(12,5,carve_bench()); put(14.1,5,logs()); put(15,5,hearth(),1.8); put(18.6,6,cauldron(),1,1.25); put(20,5,jar_shelf())
    put(14.5,9,table(),1.7); put(13.4,9.4,stump()); put(17.6,9.5,stump()); put(15.5,10.9,stump())
    put(12,13.9,scroll_rack()); put(20.3,13,rune_slab(),1,1.25); put(12,11.6,books()); put(20.9,10,broom()); put(18.2,14,barrel()); put(20.9,7.6,charm()); put(14.2,14,lantern()); 
    put(26.6,5.1,fern_bed(),1.9,1.1); put(23.1,5,chest(),1,1.1); put(25.4,5.1,lantern()); put(23.1,13.9,herb_rack()); put(26.9,13.9,books()); put(24.6,9,stump()); put(26.8,9.6,chest())
    it.append((8.2,pw(18.1,7.8,'wizard','east')[1])); it.append(pw(19.6,13.2,'apprentice','east')); it.append(pw(29.45,11.6,'herbalist','south'))
    for y in range(5,10):
        for x in range(30,36): put(x,y,crop((y)%2),1)
    for x in range(30,36): put(x,4,f'{r(4,26,6,34,DW)}{r(54,26,6,34,DW)}{r(0,32,64,6,WOOD)}{r(0,46,64,6,WOOD)}',.9); 
    for x in range(30,36): put(x,10,f'{r(4,16,6,34,DW)}{r(54,16,6,34,DW)}{r(0,22,64,6,WOOD)}{r(0,36,64,6,WOOD)}',.9)
    put(3.8,8,rune_circle(),2.6); put(8.8,12.6,chop()); put(9.7,11.4,logs(),1,1.1); put(18.4,16.4,perch(),1,1.15); put(29.6,12.4,well(),1.9); put(14.4,16.1,barrel()); put(13.4,16.1,logs())
    # 나무: 가장자리는 빽빽하게, 오두막과 길 주변은 비움
    pts=[]
    def ok(x,y):
        if 9.6<x<30 and 2.9<y<18.2: return False
        if 28.5<x<37.4 and 3.2<y<15.6: return False
        if 2.4<x<9.8 and 6.8<y<16.8: return False
        if 32.6<x and 15.6<y: return False
        if 13.2<x<18 and y>16: return False
        return all((x-a)**2+((y-b)*1.35)**2>2.5 for a,b in pts)
    for _ in range(5000):
        x,y=R.uniform(-.4,40.3),R.uniform(1.2,20.9)
        if ok(x,y): pts.append((x,y))
    for i,(x,y) in enumerate(pts):
        k=R.uniform(.92,1.2); kd=R.choices((0,1,2),(5,6,1))[0]; it.append((y,at(x-k,y-2.28*k,tree(kd,i),k)))
    for _ in range(48):
        x,y=R.uniform(0,39),R.uniform(1,19)
        if (10<x<28.6 and 3<y<15.8) or (29<x<36.5 and 3.5<y<10.8) or (3<x<8 and 7<y<11.5) or (x>32 and y>15.6): continue
        put(x,y,R.choice((fern,fern,mush,rock))(),1,R.uniform(.6,.95))
    s+=''.join(a for _,a in sorted(it,key=lambda t:t[0]))
    glow=''
    for x,y,rad,o in ((16.5,6.6,330,.42),(19.1,6.8,170,.25),(16.8,9.6,170,.22),(14.7,14.6,190,.28),(25.9,5.8,230,.34),(5.3,9.5,170,.25)): glow+=f'<circle cx="{x*T}" cy="{y*T}" r="{rad}" fill="url(#g)" opacity="{o}"/>'
    s+=f'<rect width="{W}" height="{H}" fill="#1c2430" fill-opacity=".13"/>'+glow
    return W,H,s
def build_sheet():
    W,H=1600,1500; s=f'<rect width="{W}" height="{H}" fill="#4b4a3e"/>'
    tx=lambda x,y,t,z=17,c='#e6dfcb',a='middle',w=500:f'<text x="{x}" y="{y}" font-family="Apple SD Gothic Neo,sans-serif" font-size="{z}" font-weight="{w}" text-anchor="{a}" fill="{c}">{t}</text>'
    s+=tx(40,52,'인물과 의복',28,a='start',w=700)
    for i,(k,n,d) in enumerate((('wizard','허름한 마법사','펠트 모자, 이끼색 로브, 황토 목도리'),('apprentice','견습생','거친 튜닉, 짧은 어깨 망토'),('herbalist','약초꾼','두건, 앞치마'))):
        x0=40+i*510; s+=f'<rect x="{x0}" y="76" width="500" height="312" rx="6" fill="#5a594b"/>'
        for j,f in enumerate(('south','east','north')): s+=f'<g transform="translate({x0+4+j*162} 92) scale(1.3)">{pawn(k,f)}</g>'
        s+=tx(x0+250,340,n,22,w=700)+tx(x0+250,368,d,16,'#cfc7ae')
    s+=tx(40,440,'오브젝트',28,a='start',w=700)
    items=[('돌 벽난로','3x2',hearth(),3,2),('통나무 상','3x2',table(),3,2),('지팡이 깎는 작업대','2x1',carve_bench(),2,1),('약병 선반','2x1',jar_shelf(),2,1),('두루마리 걸이','2x1',scroll_rack(),2,1),('약초 건조대','2x1',herb_rack(),2,1),('고사리 잠자리','1x2',fern_bed(),1,2),('노천 가마솥','1x1',cauldron(),1,1),('룬 석판','1x1',rune_slab(),1,1),('그루터기 의자','1x1',stump(),1,1),('버들 궤','1x1',chest(),1,1),('유리병 불꽃','1x1',lantern(),1,1),('매단 부적','1x1',charm(),1,1),('싸리 빗자루','1x1',broom(),1,1),('책 더미','1x1',books(),1,1),('장작','1x1',logs(),1,1),('물통','1x1',barrel(),1,1),('올빼미 횃대','1x1',perch(),1,1),('장작 패는 자리','1x1',chop(),1,1),('우물','2x2',well(),2,2),('룬석 원','3x3',rune_circle(),3,3)]
    cols=7; cw,chh=217,332
    for i,(n,z,a,w,h) in enumerate(items):
        x=40+(i%cols)*cw; y=462+(i//cols)*chh; k=min(176/(w*64),220/(h*64),2.1); s+=f'<rect x="{x}" y="{y}" width="{cw-9}" height="{chh-12}" rx="6" fill="#5a594b"/>'
        s+=f'<g transform="translate({x+(cw-9)/2-w*32*k:.1f} {y+132-h*32*k:.1f}) scale({k:.3f})">{a}</g>'+tx(x+(cw-9)/2,y+274,n,18,w=700)+tx(x+(cw-9)/2,y+300,z+'칸',15,'#cfc7ae')
    return W,H,s
def save(name,W,H,s):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs><style>{CSS}</style><radialGradient id="g"><stop offset="0" stop-color="#f0b45c"/><stop offset="1" stop-color="#f0b45c" stop-opacity="0"/></radialGradient></defs>{s}</svg>'
    f=os.path.join(HERE,name); open(f+'.svg','w',encoding='utf-8').write(svg)
    E.chrome('--hide-scrollbars','--force-device-scale-factor=1',f'--window-size={W},{H}',f'--screenshot={os.path.abspath(f)}.png',E.url(f+'.svg'),check=True,capture_output=True)
if __name__=='__main__': save('map',*build_map()); save('sheet',*build_sheet())
