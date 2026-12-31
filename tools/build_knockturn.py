"""녹턴 앨리: 그림, Def, 60x60 배치(PrefabDef)를 만든다. python3 tools/build_knockturn.py [defs]
배치도 좌표는 왼쪽 위가 (0,0)이고 아래로 갈수록 y가 커진다. 게임 좌표 z는 59-y다."""
import json,sys,xml.etree.ElementTree as ET
from collections import deque
import ww_art as W, knockturn_art as K, build_wizard as BW
from build_wizard import el,clone,plain,G,write,render,TEX,svg,pad
BW.TALL|={n for n,t in K.T_.items() if t[6]}
N=60
# ---------------------------------------------------------------- 배치
# 건물은 평면도로 그린다. 공백은 건물 밖, '+'는 문, '@'는 주인, '-'는 여러 칸짜리 가구의 나머지 칸이다. 벽은 바닥 둘레에 저절로 생긴다.
LEG={'l':'Light_JarFlame','f':'Light_FloatingCandle','b':'KA_Barrel','c':'KA_Crates','s':'KA_SmallCage','t':'Chair_Stump','w':'Store_Wicker','g':'KA_HandOfGlory','e':'KA_GlassEye','n':'KA_OpalNecklace',
 'a':'Decor_Armour','k':'Clock_Longcase','h':('Chair_HighBack','N'),'x':'Decor_Charm','p':'Decor_Photo','q':'KA_Planks','o':'Bench_OpenCauldron','i':'Column_Ribbed','u':'School_Lectern','y':'Chair_Chintz','d':'Joy_Bones',
 'B':'KA_Basket','K':'KA_BookPile','S':'KA_SkullPost','J':'Store_Trunk','R':'Shelf_Scroll','L':'Shelf_Chained','C':'KA_VanishingCabinet','O':'KA_Tools','N':'KA_Counter','F':'Heat_Fireplace','D':'Table_Log','Z':'KA_SpiderCage','E':'KA_Coffin','A':'Bed_Brass','I':'KA_Bar','P':'Bench_Potions'}
def shop(shelf,table,other=None): o=other or table; return {'H':'KA_Shelf'+shelf,'G':('KA_Shelf'+shelf,'E'),'T':'KA_Table'+table,'V':('KA_Table'+table,'E'),'U':'KA_Table'+o,'X':'KA_Table'+o}
PLAN={ # 왼쪽 위 칸, 벽, 바닥, 간판, 가게별 기호, 평면도
 '독약상':((29,48),'Sooty','Grime','Venom',shop('Venoms','Venoms','Herbs'),"""
  H-H-R-
 l...@..o
G..N--...x
-.........
.T-.U-..V
G.......-
-.U-.T-.V
 .......-
 bB..s
    +"""),
 '보긴 앤 버크':((16,7),'Panelled','Grime','Hand',shop('Masks','Curios'),"""
   H-H-F--C-
  k....---..a
 f....@...f..J-
G....N--.......
-...........e.K
..g.T-.T-......
..........V.n.s
 V........-..S
 -.T-.T-....V
 e..........-
  c.T-...f.O-
     ...
      +"""),
 '독 양초 가게':((47,13),'Sooty','Grime','Candle',shop('Candles','Candles'),"""
   H-H-H-
  f..@...f
  .N--...V
+........-
 ..T-.T-.B
 G.......c
 -.T-.T-.
  ......l
   b.cS"""),
 '쪼그라든 머리 가게':((22,22),'Wattle','Grime','Head',shop('Heads','Heads'),"""
    +
 H-..H-
l......
G.T-.V.
-....-B
..N--.
x..@.S
  T-c"""),
 '자물쇠 가게':((40,37),'Sooty','Grime','Key',shop('Keys','Keys'),"""
     +
    ..H-
 H-...l
G..T-.
-.....
.N--.B
c.@..
 T-J-"""),
 '마법 생물 거래상':((25,32),'Dungeon','WornFlag','Spider',shop('Bones','Herbs'),"""
    +
   ....Z-
  Z-...--.s
  --........
 s....@.....
 s..N--..Z-.
 ........--s
 Z-..T-....V
 --......s.-
 ....V..T-.s
  s..-.....
  l.Z-..Bc
    --..."""),
 '화이트 와이번':((8,43),'Wattle','Parquet','Wyvern',{},"""
    F--.bb.
  k.---.@..b
 t......I---
+.D--...tt.p
 .---t.....x
 ......D--.
  .y..t---t
   D--..t.
   ---t.l
    t...
      +"""),
 '뼈 가게':((31,19),'Sooty','WornFlag','Bone',shop('Bones','Bones'),"""
    H-H-H-
  l....@..
 G...N--...
 -.........+
 E.E.T-.V.
 -.-....-.
 ....T-...B
  E.E...V.S
  -.-T-.-d"""),
 '장물 창고':((34,4),'Sooty','Grime','Coin',{**shop('Keys','Loot','Curios'),'G':('Shelf_Chained','E')},"""
  cJ-C-.c
 c.....k.a
 p..@.....l
 .N--..T-..
 b..........+
 G.T-.U-.V
 -.......-.K
  T-.U-....
  .......b
  l.J-cJ-"""),
 '경매장':((2,27),'Castle','WornFlag','Gavel',shop('Masks','Curios'),"""
             +
   H-.n.H-g....
  i....@...i..J-
 f..g..u..e....a
 ...............s
 ..h.h.h.h.h..V..
 a............-.f
 ..h.h.h.h.h.....+
 f...............
  .h.h.h.h.h.i.
  i..........c
   .T-.f.T-"""),
 '하숙집':((2,13),'Sooty','Grime','Bed',{},"""
        +
  AwA......
  -.-...@.k
 p.....N--.
 A.A.......x
 -.-..D--...
 w...t---t.b
 A.A.y.t...l
 -.-.......
  l...K.F--
  A.A...---
  -.-w."""),
 '폐업한 가게':((44,25),'Sooty','Grime',None,shop('Keys','Empty'),"""
   R-..q
  c.....c.
 q...N--..b
 ........T-
+..T-.q..
 ......V.
 c.....-.b
  ..q....c
   bc.."""),
}
# 골목 지도. '.' 자갈길, ',' 진흙 뒷길, '#' 막힌 덩어리, '=' 가로 울타리, '|' 세로 울타리, 공백은 건물 자리.
# 울타리는 순환하는 길을 끊어 미로로 만든다. 하나를 지우면 지름길이 생긴다.
STREET="""
############################################################
#######################################,,,,,################
##################################,,,,|,,,,,,###############
###################...#####..####,,         ,,##############
##################,,,,#.......##,,           ,,#############
#################,,,,,,,,,,|,,#,,,            ,####..#######
##....####,#####,,           ,,,,,            ,,###..#######
##,,,,####,#..#,,             ,,,,             .###..#######
##,#######,,,,,,                ,,             .###..#######
##,##..#######,                 ,,             ..##..#######
##,#...######,,                 ,,             ...#..#..#,,#
#,,,,,,#...#...                 ,,             ......,,,,,,#
#,,,,,,,,......                 ,,,           ...        ,,#
#,,           .                 ,,,          ...          ,#
#,,           .                 ...         ....          ,#
#,            ..               ................           ,#
#,             .              .................           ,#
#,             .              .................           ,#
#,             ..             ....        ...,,           =#
#,             ..|,.     .......          ...,,           ,#
#=             ..|,............            ..,,          ,,#
#,             ..#,.........,,,            ..,,,         ,,#
#,            ..###...        ,            ..,,,,      ,,,,#
#,,           ...##..         ,            ..,,,,,|,,,,,,,,#
#,,           ..###..         ,            ,,,       ,,,,,##
#,,       ,,,,.......         =            ,,          ,,,##
#,,,,,,,,,,,,,.......         ,            =            ,,##
#,,,              ...         ,,           ,            ,###
#,,                ..        ...          ..            ,###
#,                 ..        ...............            ,###
#,                  ...     ................           ,,###
#,                  ...................###,,           ,####
#,                  .......        ...#####=           ,####
#,                  ..#,,,           ..####,,          ,####
#,                  .###,,            ..##,,,,      ,,,,####
#,                  .###,             ..#......,,,,,,#######
#=                  .###=             .........,,,,,########
#,,               ...###,             .....      ,,#########
#,,              ..#####,             ,,         ,##########
#,,,          ,,,...####,             ,          =##########
#,,,,,,,,.............#..             =         ,,......####
##,,,,,..................             ,        ,,........###
######.....         .....             ,        ,..........##
####,#...            ,,...           ,,        ...........##
####,#..             ,,...          ,,,       ............##
####,##.             ,,#....       .....      .#..........##
####,,..             =###......................#..........##
#######.             ,####....        .....######........###
#######.             ,####...          ,,,,,,,,##,......####
#######.            ,,##,##.            ,#####,##,##########
#######..           ,###,##.            =#####,##,,,,#######
########..         ,,,,,,##.            ,#####,#############
#########.        ,,,,#####.            ,###################
#########..      ,,,,##,###.           ,,###################
##########......,,,,###,###.           ,####################
################,,,####,###.           ,,###################
#######################,,,...          ,,###################
############################.       ,,,,,###################
############################.......,,,,,,###################
############################################################
""".strip('\n').split('\n')
P=[]; ROOMS={}; OWNER={} # P: 이름, x, y(왼쪽 위 칸), 방향
def put(n,*q,v='S'):
    for x,y in q: P.append((n,x,y,v))
for k,((ox,oy),w,f,sg,own,plan) in PLAN.items():
    cells=set(); ds=[]; rest=set(); L={**LEG,**own}; k0=len(P)
    for j,row in enumerate(plan.strip('\n').split('\n')):
        for i,ch in enumerate(row):
            c=(ox+i,oy+j)
            if ch==' ': continue
            if ch=='+': ds.append(c); continue
            cells.add(c)
            if ch=='@': OWNER[k]=c
            elif ch=='-': rest.add(c)
            elif ch!='.': t=L[ch]; n,v=t if isinstance(t,tuple) else (t,'S'); put(n,c,v=v)
    cov=[(x+i,y+j) for n,x,y,v in P[k0:] for a,b in [W.B[n][:2][::-1] if v in 'EW' else W.B[n][:2]] for i in range(a) for j in range(b) if (i,j)!=(0,0)]
    assert sorted(cov)==sorted(rest),(k,'평면도의 - 칸이 가구와 다름',set(cov)^rest)
    ROOMS[k]=(cells,ds,w,f)
# 골목 소품: 노점과 매대는 벽을 등지거나 벽감에 넣고, 술통과 상자는 구석과 막다른 길 끝에 둔다
put('KA_SignVenom',(34,58))
put('KA_SignHand',(23,20))
put('KA_SignCandle',(46,17))
put('KA_SignHead',(27,21))
put('KA_SignKey',(46,36))
put('KA_SignSpider',(30,31))
put('KA_SignWyvern',(7,47))
put('KA_SignBone',(43,23))
put('KA_SignCoin',(47,9))
put('KA_SignGavel',(16,26))
put('KA_SignBed',(11,12))
put('KA_QuestBoard',(52,40))
put('KA_NailTray',(29,19))
put('KA_StallPotions',(2,6),(41,15))
put('KA_StallTrinkets',(19,3),(23,31))
put('KA_StallMeat',(32,29))
put('KA_TableLoot',(27,3),(20,40))
put('KA_TableHerbs',(5,9),(40,46))
put('KA_TableBones',(54,10))
put('KA_TableCurios',(12,7))
put('KA_TableKeys',(26,45))
put('KA_TableCandles',(35,15))
put('KA_Basket',(5,6),(35,29),(37,15))
put('KA_Crates',(40,15),(10,6),(23,53),(57,10),(9,11),(18,19),(42,1))
put('KA_Barrel',(46,51),(16,23),(52,50),(58,11),(41,35),(10,11),(19,19),(43,1),(19,51))
put('KA_SkullPost',(24,49),(4,43))
put('KA_StreetLamp',(41,29),(14,22),(48,9),(23,40),(25,4),(12,11),(38,15),(29,28),(28,46),(54,40),(24,20),(39,45),(11,40),(46,35))
put('KA_AlleyGate',(51,5))
put('KA_Portkey',(53,45))
put('KA_StreetSign',(51,10))
for y,row in enumerate(STREET):
    for x,ch in enumerate(row):
        if ch in '=|': put('KA_Fence',(x,y),v='S' if ch=='=' else 'E')
FLOORPATCH=[('Parquet','경매장',(2,1,13,4)),('Rush','하숙집',(1,1,4,11)),('Rush','마법 생물 거래상',(2,2,4,5)),('Chequer','보긴 앤 버크',(4,4,9,8))]   # 건물 왼쪽 위 칸 기준
def at(k,x,y): a,b=PLAN[k][0]; return a+x,b+y
_o=OWNER
NPC=[ # 번호, 이름, 옷, x, y, 방향, 고정 여부
 (1,'보긴',['Tweed','DressRobe'],*_o['보긴 앤 버크'],'S',1),(2,'독약상 주인',['DruidTunic','Robe3','PointedHat'],*_o['독약상'],'S',1),(3,'독 양초 상인',['Robe1'],*_o['독 양초 가게'],'S',1),(4,'머리 가게 주인',['DruidTunic','FeatherHood','BoneBelt'],*_o['쪼그라든 머리 가게'],'N',1),
 (5,'자물쇠공',['Denim'],*_o['자물쇠 가게'],'N',1),(6,'마법 생물 거래상',['DruidTunic','HideJacket'],*_o['마법 생물 거래상'],'S',1),(7,'와이번 주인',['KnitJumper'],*_o['화이트 와이번'],'S',1),(8,'뼈 상인',['DressRobe'],*_o['뼈 가게'],'S',1),
 (9,'먼던거스 플레처',['MuggleDisguise'],*_o['장물 창고'],'S',1),(10,'경매사',['Tweed','Robe4'],*_o['경매장'],'S',1),(11,'하숙집 주인',['KnitJumper','HealerRobe'],*_o['하숙집'],'S',1),(12,'손톱 파는 마녀',['MossCloak','PointedHat'],30,19,'S',1),
 (0,'손님',['Robe2','PointedHat'],*at('보긴 앤 버크',7,6),'E',0),('Goblin','손님',None,*at('화이트 와이번',6,8),'S',0),(0,'손님',['AurorCoat'],*at('화이트 와이번',8,3),'N',0),(0,'손님',['Robe3'],*at('경매장',9,7),'N',0),(0,'손님',['SchoolRobe_Slytherin','HouseScarf_Slytherin'],*at('경매장',5,5),'N',0),
 (0,'손님',['Robe1','PointedHat'],3,7,'N',0),(0,'손님',['MossCloak'],20,4,'N',0),(0,'손님',['Robe2'],33,30,'N',0),(0,'손님',['HideJacket'],42,16,'N',0),(0,'손님',['AurorCoat'],24,32,'N',0)]
PCELL=(53,46)
# ---------------------------------------------------------------- 격자
def ring(cells): return {(x+i,y+j) for x,y in cells for i in (-1,0,1) for j in (-1,0,1)}
def grid():
    mud=lambda x,y,ch:ch==',' or ch in '=|' and ',' in {STREET[y+b][x+a] for a,b in ((1,0),(-1,0),(0,1),(0,-1))}
    fl={(x,y):'Mud' if mud(x,y,ch) else 'Cobble' for y,row in enumerate(STREET) for x,ch in enumerate(row) if ch in '.,=|'}; wall={}; door={}
    for k,(cells,ds,w,f) in ROOMS.items():
        for c in ring(cells)-cells: fl.pop(c,None); wall[c]=w
        for c in cells: fl[c]=f
        for d in ds: door[d]='OakIron'; fl[d]=f
    for f,k,(x0,y0,x1,y1) in FLOORPATCH: a,b=PLAN[k][0]; fl.update({c:f for c in ROOMS[k][0] if x0<=c[0]-a<=x1 and y0<=c[1]-b<=y1})
    for x in range(N):
        for y in range(N):
            if (x,y) not in fl: wall.setdefault((x,y),'Sooty')
    for d in door: wall.pop(d,None)
    return fl,wall,door
def foot(n,x,y,v): w,d,_,rot=W.B[n]; a,b=(d,w) if v in 'EW' else (w,d); return [(x+i,y+j) for i in range(a) for j in range(b)]
SOLID={'Heat_Fireplace','Shelf_Chained','Shelf_Scroll','Column_Ribbed'}
def solid(n): return n in SOLID or (n in K.T_ and K.T_[n][4])
def check():
    fl,wall,door=grid(); occ={}; bad=[]
    for n,x,y,v in P:
        for c in foot(n,x,y,v):
            if c in wall or c not in fl: bad.append((n,c,'벽'))
            if c in door: bad.append((n,c,'문'))
            if c in occ: bad.append((n,c,'겹침 '+occ[c]))
            occ[c]=n
    S={c for n,x,y,v in P if solid(n) for c in foot(n,x,y,v)}; soft={c for c in occ if c not in S}
    seen={PCELL}; q=deque(seen)
    while q:
        x,y=q.popleft()
        for c in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if c in fl and c not in S and (c not in occ or 'Sign' in occ[c]) and c not in seen: seen.add(c); q.append(c)   # 가구를 밟지 않고 갈 수 있는 칸
    for d in door:
        if d not in seen: bad.append(('문',d,'막힘'))
    for i,n,_,x,y,_,_ in NPC:
        if (x,y) not in fl or (x,y) in S: bad.append((n,(x,y),'설 수 없음'))
        if not any((x+a,y+b) in seen for a in range(-2,3) for b in range(-2,3)): bad.append((n,(x,y),'손님이 못 감'))
    for d in door:
        if d in occ: bad.append(('문',d,'가림'))
    for n,x,y,v in P:   # 모든 가구 옆에 걸어서 닿는 칸이 하나는 있어야 한다
        if not any((x+a,y+b) in seen for x,y in foot(n,x,y,v) for a,b in ((1,0),(-1,0),(0,1),(0,-1))): bad.append((n,(x,y),'다가갈 수 없음'))
    R={k:ring(v[0]) for k,v in ROOMS.items()}; own={c:k for k,q in R.items() for c in q}
    for k,q in R.items():
        for c in q-ROOMS[k][0]:   # 실내는 벽과 문으로 완전히 막혀야 안개로 가려진다
            if c not in wall and c not in door: bad.append((k,c,'벽이 뚫림'))
        for c in ring(q)-q:       # 건물은 다른 건물이나 바깥벽과 모서리도 닿지 않는다
            if c in wall: bad.append((k,c,'붙어 있음 '+own.get(c,'바깥벽')))
    return bad,fl,wall,door
# ---------------------------------------------------------------- Def
def rects(cells):
    """칸 묶음을 직사각형으로 나눈다. 게임 좌표 (minX,minZ,maxX,maxZ)."""
    s={(x,N-1-y) for x,y in cells}; o=[]
    while s:
        x,z=min(s,key=lambda c:(c[1],c[0])); x1=x
        while (x1+1,z) in s: x1+=1
        z1=z
        while all((i,z1+1) in s for i in range(x,x1+1)): z1+=1
        s-={(i,j) for i in range(x,x1+1) for j in range(z,z1+1)}; o.append(f'({x},{z},{x1},{z1})')
    return o
ROT={'S':'Opposite','E':'Clockwise','N':None}
def center(n,x,y,v):
    w,d,_,rot=W.B[n]; a,b=(d,w) if v in 'EW' else (w,d); mx,mz=x,N-1-(y+b-1); cx,cz=mx+(a-1)//2,mz+(b-1)//2
    if rot and (w,d)!=(1,1): cx,cz=adj(cx,cz,a,b,v)
    return cx,cz
def adj(cx,cz,a,b,v): # GenAdj.AdjustForRotation의 반대 방향
    if v=='E' and b%2==0: cz+=1
    if v=='S': cx+=a%2==0; cz+=b%2==0
    return cx,cz
def thing(tag,pos=None,rs=None,rot=None,stuff=None):
    e=ET.Element(tag)
    if rs: e.append(el('rects',rs))
    elif len(pos)>1: e.append(el('positions',[f'({x},0,{z})' for x,z in pos]))
    else: e.append(el('position',f'({pos[0][0]},0,{pos[0][1]})'))
    if rot: e.append(el('relativeRotation',rot))
    if stuff: e.append(el('stuff',stuff))
    return e
STUFFED={'Panelled':'BlocksGranite','Castle':'BlocksSlate','Dungeon':'BlocksSlate','Sooty':'BlocksSlate'}
def prefab(fl,wall,door):
    e=ET.Element('PrefabDef'); e.append(el('defName','WW_Prefab_KnockturnAlley')); e.append(el('rotations','North')); e.append(el('size',f'({N},{N})')); t=ET.SubElement(e,'things')
    for w in sorted(set(wall.values())): t.append(thing('WW_Wall_'+w,rs=rects([c for c in wall if wall[c]==w]),stuff=STUFFED.get(w)))
    t.append(thing('WW_Door_OakIron',[(x,N-1-y) for x,y in door]))
    g={}
    for n,x,y,v in P: g.setdefault((n,v),[]).append(center(n,x,y,v))
    for (n,v),q in sorted(g.items()): t.append(thing('WW_'+n,q,rot=ROT[v] if W.B[n][3] else None))
    r=ET.SubElement(e,'terrain'); base=dict(fl); base.update({c:'Cobble' for c in wall})
    for f in sorted(set(base.values())): x=ET.SubElement(r,'WW_Floor_'+f); x.append(el('rects',rects([c for c in base if base[c]==f])))
    return e
def defs(fl,wall,door):
    BW.load(); o=[]
    for n,(ko,d,cost,b,sd,cat,tall,glow) in K.T_.items():
        k=dict(graphicData=G(n),costList=cost,size=BW.size(n),statBases={'MaxHitPoints':120,'WorkToBuild':900,'Mass':10,'Flammability':0 if 'WoodLog' not in cost else .7,'Beauty':b})
        if not W.B[n][3]: k['rotatable']='false'
        if glow: k['comps']=[('CompProperties_Glower',{'glowRadius':glow[0],'glowColor':glow[1]})]
        e=plain('WW_'+n,ko,d,cat,**k)
        if sd: e.find('passability').text='Impassable'
        o.append(e)
    white=[{'stuff':s,'color':'(1,1,1)'} for s in ('BlocksSandstone','BlocksGranite','BlocksLimestone','BlocksSlate','BlocksMarble')]
    o.append(clone('Wall','WW_Wall_Sooty','그을린 벽돌벽','그을음이 밴 어두운 벽돌벽.',graphicData={'texPath':'WW/Wall/Sooty','graphicClass':'Graphic_Single','linkType':'CornerFiller','linkFlags':['Wall','Rock']},uiIconPath='WW/Wall/Sooty_Icon',researchPrerequisites=['ComplexFurniture'],costStuffCount=5,stuffCategories=['Stony'],colorPerStuff=white,stats={'MaxHitPoints':300,'Beauty':-1}))
    for k,l,d,c,st in (('Cobble','젖은 자갈길','물기가 마르지 않는 어두운 자갈길.',{'BlocksGranite':3},dict(Beauty=-1,Flammability=0)),('Mud','진흙 뒷길','돌이 드문드문 박힌 질척한 뒷길.',{'BlocksGranite':1},dict(Beauty=-2,Cleanliness=-.1,Flammability=0)),('Grime','때 묻은 마루','오래 닦지 않은 어두운 마루.',{'WoodLog':3},dict(Beauty=-1,Cleanliness=-.1))): o.append(clone('WoodPlankFloor','WW_Floor_'+k,l,d,'TerrainDef',texturePath=f'WW/Terrain/{k}',costList=c,color='-',researchPrerequisites=['ComplexFurniture'],uiOrder=2210,stats={'WorkToBuild':300,**st}))
    for f,L in (('Knockturn',o),('KnockturnMap',[prefab(fl,wall,door)])):
        r=ET.Element('Defs'); r.extend(L); ET.indent(r); write(f'Defs/WW_{f}.xml','<?xml version="1.0" encoding="utf-8"?>\n'+ET.tostring(r,encoding='unicode')+'\n')
    return len(o)
def textures():
    L=[]
    for n in K.T_:
        w,d,f,rot=W.B[n]; q=pad(n)
        for v in ('SEN' if rot else 'S'): a,b=W.dims(v,w,d); L.append((f'WW/Building/{n}'+('_'+W.VIEW[v] if rot else ''),a+2*q,b+2*q,f'<g transform="translate({q} {q})">{f(v)}</g>'))
    L+=[('WW/Wall/Sooty',320,320,W.wall_atlas('Sooty')),('WW/Wall/Sooty_Icon',64,64,W.wall_icon('Sooty'))]
    return L
if __name__=='__main__':
    bad,fl,wall,door=check(); print('배치 문제',len(bad)); [print(' ',*b) for b in bad]
    if not bad: print('Def',defs(fl,wall,door),'배치물',len(P),'벽',len(wall),'바닥',len(fl))
    if 'defs' not in sys.argv: print('텍스처',render(textures(),TEX,[(f'WW/Terrain/{k}',K.floor(k)) for k in K.FLOORS]))
