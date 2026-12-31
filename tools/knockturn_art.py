"""녹턴 앨리 전용 그림(독자 디자인). 기준은 ww_art와 같다: 굵은 외곽선 하나, 색 두세 가지, 특징 하나."""
import random
from ww_art import *
from ww_art import R0
import ww_art as W   # 별표 가져오기가 W를 덮으므로 마지막에 둔다
BLK='#35302e'; BLK2='#26211f'; GREEN='#6f8a4a'; SKINP='#b7a58c'; GL='#8aa3a6'; PURP='#5d4a6b'
# ---------------------------------------------------------------- 소품
def hand(c=SKINP): return r(-6,2,12,12,c,3)+''.join(r(x,y,4.6,14,c,2.3) for x,y in ((-10,-8),(-4.6,-12),(.8,-11),(6,-7)))+r(-13,2,9,5,c,2.5)
def vial(c): return r(-6,-6,12,15,c,4)+r(-3,-12,6,7,LW,1)
def head(c='#7d5f48'): return p('M-9 -8Q0 -17 9 -8Q11 4 5 11H-5Q-11 4 -9 -8Z',c)+st('M-5 -1H-1M1 -1H5M-3 6H3','#1f1814',2.2)+st('M0 -13V-20','#1f1814',2.4)
def mask(c,h=False): return (p('M-9 -8L-13 -18L-3 -11ZM9 -8L13 -18L3 -11Z',c) if h else '')+p('M-10 -11Q0 -16 10 -11Q12 4 0 14Q-12 4 -10 -11Z',c)+p('M-7 -4L-1 -1L-6 2ZM7 -4L1 -1L6 2Z','#1b1614','x')
def bone(a=0): return f'<g transform="rotate({a})">'+e(-12,-3,4.5,4,BONE)+e(-12,3,4.5,4,BONE)+e(12,-3,4.5,4,BONE)+e(12,3,4.5,4,BONE)+r(-12,-3,24,6,BONE,2)+'</g>'
def spider(c='#1f1c1d',k=1): return f'<g transform="scale({k})">'+''.join(st(f'M0 0Q{s*12} {y-9} {s*17} {y+5}',c,3.2) for s in (-1,1) for y in (-7,0,7))+e(0,3,9,10,c)+e(0,-8,6,5.5,c)+e(-2.4,-9,1.6,1.6,'#c9a24a','x')+e(2.4,-9,1.6,1.6,'#c9a24a','x')+'</g>'
def key(c=BRASS): return e(-9,0,7,7,c)+e(-9,0,2.8,2.8,'#2a2420','x')+r(-3,-2.4,19,5,c,1)+r(9,1,4,8,c,1)
def coin(): return e(0,0,11,11,'#b8974a')+st('M-4 -4L4 4M4 -4L-4 4','#6d5526',2.4)
def gavel(): return '<g transform="rotate(-30)">'+r(-3,-2,6,22,LW,2)+r(-13,-12,26,12,OAK,3)+'</g>'
def dcandle(c=GREEN): return r(-5,-7,10,17,c,2)+flame(-.5,-7,.55)
def wyvern(): return p('M-15 6Q-14 -10 -3 -6Q-4 -15 6 -15L14 -10L6 -8Q9 0 3 6Q10 12 15 8Q10 17 0 12Q-8 9 -15 6Z','#cfc8b8')+p('M-3 -4L-15 -14L-11 2Z','#a9a293')
def boot(): return p('M-12 -18H4V2Q16 3 17 13H-12Z','#6a4a33')+r(-14,-19,20,6,'#8a6a4a',2)+r(-13,12,31,5,BLK2,1)+st('M-3 -8H4M-3 -2H4','#c9b98f',2)
def nail(): return ''.join(p(f'M{x} {y}q3 -5 6 0v5h-6Z',BONE) for x,y in ((-14,-2),(-5,-4),(4,-2),(-9,5),(1,5)))
def chain(x0,x1,y,n=5): return ''.join(e(x0+(x1-x0)*i/(n-1),y+6*(1-abs(2*i/(n-1)-1)),4.4,3.4,IRON) for i in range(n))
# ---------------------------------------------------------------- 진열
def row(W_,tall,items,ys): # 책장 틀 안쪽 두 단
    s=''
    for y,its in zip(ys,items): s+=r(9,y,W_-18,4,WOOD,0,'x')+''.join(at(22+i*(W_-44)/max(1,len(its)-1),y-11,g) for i,g in enumerate(its))
    return s
shelf=lambda *it:(lambda W_,D,t:row(W_,t,it,(13,45)))
def glasscase(inner,base=OAK): # 유리 진열장: 받침 위에 물건 하나, 유리는 흰 테두리만
    return O(shadow(32,58,24,5)+r(8,34,48,24,base,3)+r(8,34,48,6,mul(base,1.2),2,'x')+r(11,-10,42,45,'#4b5254',3)+at(32,24,p('M-15 8Q-15 -1 0 -1Q15 -1 15 8Z',WINE))+at(32,12,inner)+st('M17 -3V20','#c9d2d0',2.6))
def counter(v):
    return bench(3,1,BLK,[(.16,.4,book(WINE)),(.5,.45,r(-11,-2,22,5,BRASS,1)+e(-10,-6,6,3,BRASS)+e(10,-3,6,3,BRASS)+r(-1.5,-13,3,18,BRASS,1)),(.86,.42,coin())],front='#241f1e')(v)
def bar(v):
    mug=r(-6,-7,12,14,'#9a7a4a',2)+r(-6,-9,12,5,CREAM,2)
    return bench(4,1,OAK,[(.12,.42,mug),(.36,.42,mug),(.66,.42,flask(GREEN)),(.88,.42,mug)],front=DOAK,h=17)(v)
def cabinet(open_=False): # 사라지는 캐비닛
    s=shadow(64,58,56,6)+r(8,-52,112,110,BLK,4)+r(2,-60,124,13,'#453c3a',4)
    if open_: s+=r(20,-40,88,88,'#141112',2)+p('M20 -40L4 -32V52L20 48Z','#453c3a')+p('M108 -40L124 -32V52L108 48Z','#453c3a')+e(64,4,17,25,'#3f5a55','x')
    else: s+=r(18,-40,44,88,'#453c3a',2)+r(66,-40,44,88,'#453c3a',2)+r(25,-32,30,30,BLK2,2,'x')+r(73,-32,30,30,BLK2,2,'x')+r(25,8,30,32,BLK2,2,'x')+r(73,8,30,32,BLK2,2,'x')+e(57,4,3.4,3.4,BRASS)+e(71,4,3.4,3.4,BRASS)
    return O(s)
def necklace(): return O(shadow(32,58,20,5)+r(16,46,32,12,BLK,3)+p('M24 46V20Q24 8 32 8Q40 8 40 20V46Z','#5b4038')+p('M14 46Q18 26 32 26Q46 26 50 46Z','#5b4038')+st('M20 32Q32 50 44 32',BRASS,3)+''.join(e(x,y,4.4,4.4,c) for x,y,c in ((22,36,'#9fc0bd'),(32,42,'#c3d3c4'),(42,36,'#9fc0bd'))))
def spidercage():
    s=shadow(64,122,58,8)+r(6,18,116,104,'#3a332c',4)+r(14,28,100,84,'#5b4f3d',2,'x')+at(44,58,spider(k=1.35))+at(86,84,spider('#2b2527',1.6))
    return O(s+''.join(r(x,22,4,94,IRON,1) for x in (28,46,64,82,100))+r(2,8,124,16,IRON,3)+r(4,110,120,13,IRON,3))
def smallcage(v=None): return O(shadow(32,57,24,5)+r(10,16,44,40,'#3a332c',3)+e(27,40,3,3,'#d8b04a','x')+e(37,40,3,3,'#d8b04a','x')+''.join(r(x,17,3.4,38,IRON,1) for x in (19,30,41))+r(7,10,50,9,IRON,3)+r(7,50,50,8,IRON,2)+st('M25 10Q32 -2 39 10',IRON,4))
def tools(): # 녹슨 고문 도구 걸이
    return O(shadow(64,58,56,5)+r(8,-4,7,60,DW)+r(113,-4,7,60,DW)+r(3,-8,122,9,DW,2)+st('M30 2V22',IRON,3)+e(30,32,11,11,'#7a4f38')+''.join(p(f'M{30+a} {32+b}l{a*.5} {b*.5}l{b*.25} {-a*.25}Z','#7a4f38') for a,b in ((11,0),(-11,0),(0,11),(8,8),(-8,8)))+st('M64 2V40','#7a4f38',5)+p('M55 38Q64 58 73 38L68 34H60Z','#8a8c8a')+st('M96 2V14',IRON,3)+st('M88 46Q84 22 96 20Q108 22 104 46','#7a4f38',5))
def lamp(): return O(shadow(32,58,14,5)+r(24,50,16,8,IRON,2)+r(29,-16,6,68,IRON,1)+p('M20 -40H44L40 -14H24Z','#c9a24a')+r(17,-45,30,7,IRON,2)+p('M24 -45L32 -54L40 -45Z',IRON)+r(22,-15,20,5,IRON,1)+r(30,-38,4,22,'#7a5a2a',0,'x'))
def streetsign(): return O(shadow(32,58,13,4)+r(28,-30,8,88,DW,2)+p('M-14 -36H58L70 -25L58 -14H-14Z','#54483a')+st('M-4 -28H20M26 -28H48M4 -21H40','#c9bfa0',3))
def shopsign(icon,c='#4a3a2c'): return O(shadow(20,58,11,4)+r(14,-30,7,88,DW,2)+r(14,-34,44,6,IRON,2)+st('M28 -29V-20M52 -29V-20',IRON,3)+r(18,-21,44,42,c,4)+at(40,0,icon))
def board(): # 의뢰 게시판
    return O(shadow(64,58,54,5)+r(12,-10,8,68,DW)+r(108,-10,8,68,DW)+r(5,-24,118,64,OAK,3)+''.join(f'<g transform="rotate({a} {x} {y})">'+r(x-13,y-15,26,31,c,1)+st(f'M{x-7} {y+3}H{x+7}M{x-7} {y+9}H{x+4}','#6d6450',2)+e(x,y-6,5,5,k,'x')+'</g>' for x,y,a,c,k in ((28,6,-5,BONE,WINE),(63,9,3,CREAM,INK),(98,5,-3,BONE,MOSS))))
def portkey(): return O(shadow(32,57,27,7)+e(32,46,27,13,ST)+e(32,41,24,11,'#8a867c')+at(31,24,boot(),1.05))
def gate(): # 다이애건 앨리로 나가는 계단문
    return O(r(4,-34,120,92,DST,4)+p('M20 58V-2Q22 -26 64 -26Q106 -26 108 -2V58Z',BLK2)+''.join(r(24+i*5,44-i*13,80-i*10,14,c,1) for i,c in enumerate(('#8a867c','#77736a','#65625a','#54514b')))+chain(22,106,8,7))
def crates(): return O(shadow(32,58,27,5)+r(4,28,34,30,WOOD,2)+r(34,34,27,24,LW,2)+r(14,4,32,27,LW,2)+st('M7 43H35M37 46H58M17 17H43',DW,3))
def fgtray(): return O(shadow(32,58,22,5)+r(14,40,6,18,DW)+r(44,40,6,18,DW)+r(6,24,52,19,OAK,3)+at(32,33,nail(),1.15))
def coffin(): return O(shadow(32,122,24,6)+p('M18 6H46L58 38L48 122H16L6 38Z',DOAK)+p('M22 14H42L51 39L43 114H21L13 39Z',mul(DOAK,1.25),'x')+st('M32 26V74M22 42H42',BRASS,5))
def boards(): return O(shadow(32,58,26,4)+'<g transform="rotate(-14 32 40)">'+r(2,30,60,11,LW,1)+'</g><g transform="rotate(11 32 44)">'+r(3,44,58,11,WOOD,1)+'</g>')
SIGNS={'Hand':('보긴 앤 버크',at(0,1,hand(),.95),'#2f2a28'),'Venom':('독약상',vial(GREEN),'#4a3a2c'),'Candle':('독 양초 가게',at(0,4,dcandle()),'#4a3a2c'),'Head':('쪼그라든 머리 가게',at(0,3,head(),.95),'#66553c'),'Key':('자물쇠 가게',key(),'#3c4640'),'Spider':('마법 생물 거래상',at(0,0,spider(),.85),'#8a7a58'),'Wyvern':('화이트 와이번',wyvern(),'#3a4558'),'Bone':('뼈 가게',bone(-30),'#4a3a2c'),'Coin':('장물 창고',coin(),'#4a3a2c'),'Gavel':('경매장',gavel(),'#6a3a36'),'Bed':('하숙집',r(-15,-3,30,10,WINE,2)+r(-15,-8,10,8,CREAM,2)+r(-17,-11,4,22,LW,1)+r(13,-4,4,15,LW,1),'#4a3a2c')}
T_={} # 이름: (한글 이름, 설명, 폭, 깊이, 그림, 회전, 재료, 아름다움, 통행, 추가)
def add(n,ko,d,w,h,f,rot=False,cost=None,b=0,solid=False,cat='Furniture',tall=False,glow=None): W.reg(n,w,h,f if rot else (lambda v,f=f:f()),rot); T_[n]=(ko,d,cost or {'WoodLog':20},b,solid,cat,tall,glow)
add('KA_HandOfGlory','영광의 손','쥔 사람에게만 빛을 비춘다는 메마른 손. 유리 진열장 안에 있다.',1,1,lambda:glasscase(at(0,2,hand()),BLK),b=6,cost={'WoodLog':20,'Silver':40})
add('KA_GlassEye','노려보는 의안','지나가는 사람을 따라 움직이는 유리 눈알.',1,1,lambda:glasscase(e(0,0,11,11,CREAM)+e(0,0,6,6,TEAL)+e(0,0,2.8,2.8,'#1b1614','x')),b=4,cost={'WoodLog':20,'Silver':20})
add('KA_OpalNecklace','저주받은 오팔 목걸이','만진 사람을 죽음으로 이끈다는 목걸이.',1,1,necklace,b=10,cost={'WoodLog':10,'Silver':60})
add('KA_VanishingCabinet','사라지는 캐비닛','짝이 되는 캐비닛과 이어지는 검은 장식장.',2,1,cabinet,b=4,solid=True,tall=True,cost={'WoodLog':80,'Silver':50})
add('KA_Tools','녹슨 도구 걸이','가시가 돋은 녹슨 도구를 매단 걸이.',2,1,tools,b=-4,cost={'WoodLog':10,'Steel':25})
add('KA_Counter','가게 계산대','장부와 저울이 놓인 검은 계산대.',3,1,counter,True,b=1,cost={'WoodLog':50})
add('KA_ShelfMasks','사악한 가면 진열장','벽을 노려보는 가면을 늘어놓은 진열장.',2,1,W.case(2,BLK,shelf((mask('#8a4a3a',True),mask('#6f7a5a'),mask('#a58a4a',True)),(mask(PURP),mask('#b0a58c',True),mask('#4f5a5c')))),True,b=2,solid=True,tall=True)
add('KA_ShelfVenoms','독약 진열장','색이 짙은 독약병을 채운 진열장.',2,1,W.case(2,DW,shelf((vial(GREEN),vial(PURP),vial(WINE),vial(GREEN)),(vial(WINE),vial(GREEN),vial(OCH),vial(PURP)))),True,b=2,solid=True,tall=True)
add('KA_ShelfHeads','쪼그라든 머리 진열장','실에 매단 쪼그라든 머리를 늘어놓은 진열장.',2,1,W.case(2,OAK,shelf((head(),head('#94704f'),head('#6a5140')),(head('#94704f'),head('#6a5140'),head()))),True,b=-2,solid=True,tall=True)
add('KA_ShelfCandles','독 양초 진열장','초록과 보라 불꽃이 타는 독 양초.',2,1,W.case(2,DW,shelf((dcandle(),dcandle(PURP),dcandle(BLK)),(dcandle(PURP),dcandle(),dcandle(WINE)))),True,b=3,solid=True,tall=True,glow=(4,'(130,170,90,0)'))
add('KA_ShelfBones','뼈 진열장','사람 뼈와 두개골을 늘어놓은 진열장.',2,1,W.case(2,'#5a5148',shelf((skull(),bone(-20),skull()),(bone(15),skull(),bone(-10)))),True,b=-2,solid=True,tall=True)
add('KA_ShelfKeys','열쇠와 자물쇠 진열장','무엇을 여는지 알 수 없는 열쇠 다발.',2,1,W.case(2,OAK,shelf((key(),key('#8f9490'),key('#7a4f38')),(key('#8f9490'),key('#7a4f38'),key()))),True,b=1,solid=True,tall=True)
add('KA_SpiderCage','거대 거미 우리','거대한 검은 거미가 든 쇠 우리.',2,2,spidercage,b=-4,solid=True,cost={'Steel':80})
add('KA_SmallCage','작은 쇠 우리','안에서 두 눈이 빛나는 우리.',1,1,smallcage,b=-1,cost={'Steel':25})
add('KA_Bar','선술집 바','술잔이 놓인 긴 바.',4,1,bar,True,b=2,cost={'WoodLog':70})
add('KA_Barrel','낡은 술통','무엇이 들었는지 적히지 않은 술통.',1,1,lambda:O(H.barrel()),b=0)
add('KA_Crates','낡은 상자 더미','표식을 긁어낸 상자 더미.',1,1,crates,b=-1)
add('KA_Coffin','관','뚜껑이 닫힌 어두운 관.',1,2,coffin,b=-3,cost={'WoodLog':40})
add('KA_NailTray','손톱 좌판','온전한 사람 손톱을 담은 쟁반.',1,1,fgtray,b=-3,cost={'WoodLog':10})
add('KA_QuestBoard','의뢰 게시판','이름을 밝히지 않은 의뢰가 붙은 게시판.',2,1,board,b=1,tall=True,cat='Misc')
add('KA_StreetLamp','녹슨 가로등','누런 불빛이 흔들리는 가로등.',1,1,lamp,b=1,tall=True,cost={'Steel':30},glow=(9,'(214,170,92,0)'))
add('KA_StreetSign','녹턴 앨리 표지판','글씨가 닳은 낡은 나무 표지판.',1,1,streetsign,b=0,tall=True)
add('KA_Portkey','고정 포트키','돌 받침에 놓인 낡은 장화. 정해 둔 두 장소를 잇는다.',1,1,portkey,b=3,cat='Misc',cost={'BlocksGranite':15,'Leather_Plain':10,'Silver':100},glow=(4,'(110,150,190,0)'))
add('KA_AlleyGate','다이애건 앨리 계단문','다이애건 앨리로 올라가는 계단. 지금은 사슬로 막혀 있다.',2,1,gate,b=0,solid=True,tall=True,cost={'BlocksGranite':60},cat='Misc')
add('KA_Planks','못질한 널빤지','길을 막은 널빤지.',1,1,boards,b=-2,cost={'WoodLog':10})
for k,(ko,ic,c) in SIGNS.items(): add('KA_Sign'+k,f'간판({ko})',f'{ko} 앞에 세운 매달린 간판.',1,1,lambda ic=ic,c=c:shopsign(ic,c),b=1,tall=True)
# ---------------------------------------------------------------- 매대
def herb(c=GREEN): return st('M0 9V-9',LW,2.4)+e(-5,-5,5,4,c)+e(5,-2,5,4,c)+e(0,-11,5,4,c)
def pouch(c): return p('M-9 -2Q-12 11 0 11Q12 11 9 -2L4 -6H-4Z',c)+r(-5,-10,10,4,BRASS,1)
def meat(): return p('M-10 -8Q0 -14 10 -7Q13 6 2 11Q-12 9 -10 -8Z','#8c4a42')+e(1,0,3.4,3.4,BONE)
def lock(c=IRON): return st('M-6 -1V-8Q0 -16 6 -8V-1',c,4)+r(-9,-2,18,14,BRASS,2)+e(0,5,2.4,2.4,'#2a2420','x')
def ring(c=TEAL): return e(0,3,8,7,BRASS)+e(0,3,4,3.4,'#2a2420','x')+e(0,-6,4.4,4.4,c)
def table(c,*it): n=len(it); return bench(2,1,c,[(.1+.8*i/(n-1),(.24,.6)[i%2],at(0,0,g,.8)) for i,g in enumerate(it)])
def stall(a,b,*it): # 천막 노점: 뒤 기둥 둘, 줄무늬 천막, 앞 매대
    s=shadow(96,58,86,6)+r(10,-34,8,90,DW)+r(174,-34,8,90,DW)+r(5,14,182,36,OAK,3)+r(5,38,182,14,DOAK,2)
    s+=''.join(at(28+i*136/(len(it)-1),22,g,.95) for i,g in enumerate(it))
    s+=r(2,-52,188,34,a,4)+''.join(r(12+i*46,-52,22,34,b,0,'x') for i in range(4))+p('M2 -20'+''.join(f'q11.75 17 23.5 0' for _ in range(8))+'Z',a)
    return O(s)
def basket(): return O(shadow(32,58,23,5)+p('M8 30H56L50 57H14Z',WOOD)+st('M13 39H51M15 48H49',DW,2.4)+at(20,25,herb(),.9)+at(33,23,skull(),.85)+at(46,26,pouch(PURP),.75))
def bookpile(): return O(shadow(32,58,22,5)+r(10,45,42,12,WINE,2)+r(14,34,38,11,MOSS,2)+r(9,23,40,11,PURP,2)+r(16,13,34,10,OCH,2)+st('M16 51H44M20 39H44M15 28H42',BONE,2))
def skullpost(): return O(shadow(32,58,15,5)+r(20,50,24,8,DST,2)+r(28,14,8,38,DW,1)+at(32,6,skull(),1.35)+st('M22 26L42 34M42 26L22 34','#8a7a58',3))
for n,ko,d,c,it,b in (
 ('Venoms','독약 매대','작은 독약병과 주머니를 늘어놓은 매대.',DW,(vial(GREEN),vial(PURP),pouch(OCH),vial(WINE),vial(GREEN)),2),
 ('Herbs','독초 매대','말린 독초와 뿌리를 묶어 놓은 매대.',WOOD,(herb(),herb('#8a7a45'),pouch('#6a5a48'),herb('#5d6f5a')),2),
 ('Curios','저주받은 골동품 매대','의안, 반지, 가면이 뒤섞인 매대.',BLK,(ring(),mask(PURP),e(0,0,8,8,CREAM)+e(0,0,4,4,TEAL),book(WINE),ring(WINE)),4),
 ('Heads','쪼그라든 머리 매대','머리를 크기별로 늘어놓은 매대.',OAK,(head(),head('#94704f'),head('#6a5140'),head()),-2),
 ('Keys','열쇠와 자물쇠 매대','녹슨 자물쇠와 열쇠를 늘어놓은 매대.',OAK,(lock(),key(),lock('#7a4f38'),key('#8f9490')),1),
 ('Candles','독 양초 매대','불을 붙이지 말라고 적힌 양초 매대.',DW,(dcandle(),dcandle(PURP),dcandle(WINE),dcandle(BLK),dcandle()),2),
 ('Bones','뼈 매대','종류를 알 수 없는 뼈를 놓은 매대.','#5a5148',(bone(-20),skull(),bone(25),skull()),-2),
 ('Loot','장물 매대','출처를 묻지 않는 물건을 늘어놓은 매대.',WOOD,(coin(),ring(),book('#3a4558'),lock(),pouch(WINE)),2),
 ('Empty','빈 매대','먼지만 쌓인 매대.','#5b4b3c',(book('#4d463f'),e(0,0,5,3,'#4d463f')),-1)): add('KA_Table'+n,ko,d,2,1,table(c,*it),True,b=b,cost={'WoodLog':30})
for n,ko,a,c,it in (('Potions','물약 노점',PURP,'#8a7a9a',(vial(GREEN),vial(WINE),flask(TEAL),vial(PURP),pouch(OCH))),('Trinkets','부적 노점','#4f5f45','#8a8a62',(ring(),skull(),coin(),mask('#8a4a3a',True),ring(WINE))),('Meat','수상한 고기 노점','#6a3a36','#a58c74',(meat(),bone(20),meat(),herb(),meat()))):
    add('KA_Stall'+n,ko,'찢어진 천막을 친 골목의 노점.',3,1,lambda a=a,c=c,it=it:stall(a,c,*it),b=2,tall=True,cost={'WoodLog':50,'Cloth':20})
add('KA_Basket','잡동사니 바구니','약초와 뼈를 담아 파는 바구니.',1,1,basket,b=1)
add('KA_BookPile','금서 더미','표지가 벗겨진 책 더미.',1,1,bookpile,b=1)
add('KA_SkullPost','해골 받침대','두개골을 꽂아 세운 장식.',1,1,skullpost,b=-1,tall=True)
def fence(v): # 녹슨 쇠울타리: 옆으로 이어 붙이면 길을 막는다
    if v=='E': return O(shadow(32,58,9,5)+''.join(r(29,y,6,44,IRON,1)+p(f'M27 {y}L32 {y-9}L37 {y}Z',IRON) for y in (-22,-3,16))+st('M32 -12V42','#7a4f38',4))
    return O(shadow(32,58,30,4)+r(0,-6,64,5,'#7a4f38',0)+r(0,38,64,5,'#7a4f38',0)+''.join(r(x-3,-14,6,72,IRON,1)+p(f'M{x-5} -14L{x} -24L{x+5} -14Z',IRON) for x in (8,24,40,56)))
add('KA_Fence','녹슨 쇠울타리','골목을 막은 녹슨 울타리. 너머는 보이지만 지나갈 수 없다.',1,1,fence,True,b=-1,solid=True,cost={'Steel':10})
# ---------------------------------------------------------------- 벽과 바닥
W.WALLS['Sooty']=('#3f3b3a','#4b423d',lambda:rows(['#6a564c','#5e4c44','#735f54'],[(46,53),(53,60),(60,68)],[0,-7.5,0],[15,15,15],0))
def floor(k):
    R=random.Random(7); s=''
    if k=='Cobble':
        s=R0(0,0,1024,1024,'#47474a')
        for j in range(48):
            y=j*1024/48; q=0
            for i in range(32):
                x=i*32+(16 if j%2 else 0); c=R.choice(('#66676a','#5f6063','#6d6d6e','#625f5d')); s+=''.join(f'<rect x="{x+o+1.4:.1f}" y="{y+1.4:.1f}" width="29.2" height="18.6" rx="6" fill="{c}"/>' for o in ((0,-1024) if x+32>1024 else (0,)))
    if k=='Grime':
        s=R0(0,0,1024,1024,'#33271f')
        for j in range(64):
            x=-R.randint(0,150); y=j*16; first=None
            L=[]; 
            while x<1024: w=R.choice((128,160,192,224)); L.append((x,w)); x+=w
            for x,w in L: s+=R0(x+1,y+1,w-2,14.2,R.choice(('#5a4636','#534030','#604b3a')))
    if k=='Mud':
        s=R0(0,0,1024,1024,'#4a4139')
        for i in range(520):
            x,y=R.randint(0,1023),R.randint(0,1023); a,b=R.randint(10,46),R.randint(6,20); c=R.choice(('#443b34','#50463d','#3f3730','#554a3f'))
            s+=''.join(f'<ellipse cx="{x+o}" cy="{y+q}" rx="{a}" ry="{b}" fill="{c}"/>' for o in (-1024,0,1024) for q in (-1024,0,1024) if -60<x+o<1084 and -30<y+q<1054)
        for i in range(150):
            x,y=R.randint(12,1010),R.randint(8,1014); s+=f'<rect x="{x}" y="{y}" width="{R.randint(9,18)}" height="{R.randint(7,12)}" rx="4" fill="{R.choice(("#66676a","#5f6063","#625f5d"))}"/>'
    return s
FLOORS=('Cobble','Grime','Mud')
