"""WizardingWorld 모드 생성: 텍스처와 Def. 바닐라 정의를 읽어 복제한 뒤 문서(사용 03, 04)의 값으로 바꾼다."""
import copy,glob,os,sys,tempfile,xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import ww_art as W, build_forest as F, ww_env as E
ROOT=os.path.join(HERE,'..'); MOD=os.path.join(ROOT,'WizardingWorld'); TEX=os.path.join(MOD,'Textures')
CORE=E.CORE
TALL={'Decor_Armour','Clock_Longcase','Column_Ribbed'}
pad=lambda n:64 if n in TALL else 32
svg=lambda w,h,g,vb='':f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb or f"0 0 {w} {h}"}">{g}</svg>'
# ------------------------------------------------------------------ 텍스처
def textures():
    L=[]
    for n,(w,d,f,rot) in W.B.items():
        q=pad(n)
        for v in ('SEN' if rot else 'S'):
            a,b=W.dims(v,w,d); L.append((f'WW/Building/{n}'+('_'+W.VIEW[v] if rot else ''),a+2*q,b+2*q,f'<g transform="translate({q} {q})">{f(v)}</g>'))
    for n in W.WALLS: L+=[(f'WW/Wall/{n}',320,320,W.wall_atlas(n)),(f'WW/Wall/{n}_Icon',64,64,W.wall_icon(n))]
    for k in W.DOORS: L+=[(f'WW/Door/{k}',64,64,W.leaf(k)),(f'WW/Door/{k}_Icon',64,64,W.door_icon(k))]
    for n,f in W.W.items():
        for t in W.TYPES: L+=[(f'WW/Apparel/{n}_{t}_{W.VIEW[v]}',128,128,f(t,v)) for v in 'SEN']
        L.append((f'WW/Apparel/{n}',64,64,svg(64,64,f('Male','S'),'14 26 100 100' if n not in('BoneBelt','ThickGloves') and 'Scarf' not in n else '29 44 70 70')))
    for n,f in W.HATS.items():
        L+=[(f'WW/Apparel/{n}_{W.VIEW[v]}',128,128,f(v)) for v in 'SEN']; L.append((f'WW/Apparel/{n}',64,64,svg(64,64,f('S'),'16 0 96 96')))
    return L
def job(a):
    tex,i,W0,H0,its=a; s=''.join(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{g}</svg>' for p,w,h,g,x,y in its)
    t=os.path.join(tempfile.mkdtemp(),f'{i}.png'); F.shoot(svg(W0,H0,s),W0,H0,t); img=F.read(t); os.remove(t)
    for p,w,h,g,x,y in its: F.crop(img,x,y,w,h,os.path.join(tex,p+'.png'))
    return len(its)
def render(L,tex,full=(),maxh=900):
    """작은 그림은 묶어서, 1024 바닥은 한 장씩. 모두 병렬."""
    os.makedirs(tex,exist_ok=True); J=[];cur=[];x=y=row=0
    for p,w,h,g in sorted(L,key=lambda t:-t[2]):
        if x+w>1024: x=0;y+=row;row=0
        if cur and y+h>max(maxh,h): J.append((cur,y+row));cur=[];x=y=row=0
        cur.append((p,w,h,g,x,y)); x+=w; row=max(row,h)
    if cur: J.append((cur,y+row))
    with ProcessPoolExecutor(5) as ex:
        A=[ex.submit(job,(tex,i,1024,h,c)) for i,(c,h) in enumerate(J)]
        for p,g in full: os.makedirs(os.path.dirname(os.path.join(tex,p)),exist_ok=True); A.append(ex.submit(F.shoot,svg(1024,1024,g),1024,1024,os.path.join(tex,p+'.png')))
        for a in A: a.result()
    return len(L)+len(full)
# ------------------------------------------------------------------ Def 복제
V={}
def load():
    for f in glob.glob(CORE+'/**/*.xml',recursive=True):
        for e in ET.parse(f).getroot():
            if isinstance(e.tag,str) and e.findtext('defName'): V[e.findtext('defName'),e.tag]=e
def el(k,v):
    """dict는 자식, list는 li, None은 상속 비우기, 문자열은 글자. '키@속성=값'도 받는다."""
    k,*at=k.split('@'); e=ET.Element(k,dict(a.split('=') for a in at))
    if v is None: e.set('Inherit','False')
    elif isinstance(v,dict): e.extend(el(a,b) for a,b in v.items())
    elif isinstance(v,list):
        for i in v: e.append(i if isinstance(i,ET.Element) else el('li',i) if not isinstance(i,tuple) else el('li@Class='+i[0],i[1]))
    else: e.text=str(v)
    return e
def put(e,k,v):
    n=el(k,v); o=e.find(n.tag)
    if o is not None: e.remove(o)
    e.append(n)
def drop(e,*ks):
    for k in ks:
        o=e.find(k)
        if o is not None: e.remove(o)
def merge(e,k,d):
    o=e.find(k)
    if o is None: o=ET.SubElement(e,k)
    for a,b in d.items(): put(o,a,b)
def clone(src,name,label,desc,kind='ThingDef',**kw):
    e=copy.deepcopy(V[src,kind]); e.attrib.pop('Name',None)
    drop(e,'uiIconPath','uiIconPathsStuff','uiIconScale','uiIconOffset','designationHotKey','possessionCount')
    put(e,'defName',name); put(e,'label',label); put(e,'description',desc)
    stats=kw.pop('stats',None); bld=kw.pop('bld',None)
    for k,v in kw.items():
        if v=='-': drop(e,k)
        else: put(e,k.replace('__','@'),v)
    if stats: merge(e,'statBases',stats)
    if bld: merge(e,'building',bld)
    return e
def plain(name,label,desc,cat='Furniture',**kw):
    e=ET.Element('ThingDef',{'ParentName':kw.pop('parent','FurnitureBase')})
    for k,v in dict(defName=name,label=label,description=desc,altitudeLayer='Building',passability='PassThroughOnly',pathCost=42,fillPercent=.4,designationCategory=cat,**kw).items(): e.append(el(k.replace('__','@'),v))
    return e
def gfx(n):
    w,d,f,rot=W.B[n]; k=pad(n)//32; return dict(texPath=f'WW/Building/{n}',graphicClass='Graphic_Multi' if rot else 'Graphic_Single',drawSize=f'({w+k},{d+k})')
NOST=dict(costStuffCount='-',stuffCategories=None)
STAGE={0:'-',1:['ComplexFurniture'],2:['Electricity']}   # 문서 7장의 전용 연구가 생기기 전까지 쓰는 바닐라 연구
def G(n,**k): return {**gfx(n),**k}
def size(n): return f'({W.B[n][0]},{W.B[n][1]})'
def base(src,n,label,desc,stage,cost,stats=None,**kw):
    r=STAGE[stage]; kw={**NOST,'graphicData':G(n),'costList':cost,'size':size(n),'researchPrerequisites':r,**kw}
    if not W.B[n][3]: kw['rotatable']='false'
    return clone(src,'WW_'+n,label,desc,stats=stats or {},**kw)
def buildings():
    o=[]; NY=' 마법 효과는 아직 구현되지 않아 지금은 장식으로만 쓰인다.'
    # 침대, 의자, 식탁
    o+=[base('Bed','Bed_Fern','고사리 잠자리','마른 고사리를 깐 잠자리.',0,{'WoodLog':15,'Hay':20},{'BedRestEffectiveness':.92,'Beauty':0,'WorkToBuild':400}),
        base('Bed','Bed_FourPoster','사주식 침대','굵은 기둥 네 개가 선 참나무 침대.',1,{'WoodLog':60,'Cloth':30},{'Beauty':6,'WorkToBuild':2400,'MaxHitPoints':180}),
        base('Bed','Bed_Brass','놋쇠 틀 침대','놋쇠 난간이 달린 침대.',2,{'Steel':45,'Cloth':20},{'Beauty':4,'WorkToBuild':1800,'MaxHitPoints':170}),
        base('HospitalBed','Bed_Healer','치유사 침대','치유사가 환자를 돌보는 침대. 치료 품질이 오른다.',2,{'Steel':80,'Cloth':40,'ComponentIndustrial':3},{'MedicalTendQualityOffset':.3}),
        base('Stool','Chair_Stump','그루터기','베어 낸 그루터기를 다듬은 의자.',0,{'WoodLog':15}),
        base('DiningChair','Chair_HighBack','높은 등받이 의자','등받이가 높은 참나무 의자.',1,{'WoodLog':45}),
        base('Armchair','Chair_Chintz','꽃무늬 안락의자','푹신한 천을 씌운 안락의자.',2,{'WoodLog':20,'Cloth':80}),
        base('Table2x2c','Table_Log','통나무 상','통나무를 갈라 만든 넓은 상.',0,{'WoodLog':60},{'Beauty':0},rotatable='true'),
        base('Table2x2c','Table_House','기숙사 긴 식탁','여럿이 나란히 앉는 긴 식탁.',1,{'WoodLog':120,'Cloth':10},{'Beauty':4,'MaxHitPoints':250,'WorkToBuild':3500},rotatable='true')]
    # 수납, 책장
    o+=[base('ShelfSmall','Store_Wicker','버들 궤','버들가지를 엮은 궤.',0,{'WoodLog':12}),base('Shelf','Store_Trunk','여행 트렁크','놋쇠 띠를 두른 큰 트렁크.',1,{'WoodLog':20,'Leather_Plain':15},{'Beauty':2}),
        base('Bookcase','Shelf_Scroll','두루마리 걸이','책과 두루마리를 두는 선반.',0,{'WoodLog':25}),base('Bookcase','Shelf_Chained','사슬 책장','사슬로 책을 묶어 둔 책장.',1,{'WoodLog':40,'Steel':10},{'Beauty':3})]
    # 조명, 난방
    glow=lambda r,c:[('CompProperties_Glower',{'glowRadius':r,'glowColor':c})]
    lt=lambda n,l,d,s,c,r,col:plain('WW_'+n,l,d,graphicData=G(n),costList=c,size=size(n),rotatable='false',statBases={'MaxHitPoints':50,'WorkToBuild':300,'Mass':2,'Flammability':.2,'Beauty':2},comps=glow(r,col),**({'researchPrerequisites':STAGE[s]} if s else {}))
    o+=[lt('Light_JarFlame','유리병 불꽃','병 속에서 꺼지지 않는 불꽃. 연료가 들지 않는다.',0,{'WoodLog':5,'Steel':5},8,'(236,170,96,0)'),lt('Light_FloatingCandle','떠 있는 양초','공중에 뜬 양초 세 자루. 연료가 들지 않는다.',1,{'WoodLog':5,'Cloth':3,'Silver':5},10,'(240,190,120,0)'),
        base('StandingLamp','Light_Shade','갓 전등','천 갓을 씌운 전등.',2,{'Steel':20,'Cloth':5})]
    def fire(n,l,d,s,c,h):
        e=base('Campfire',n,l,d,s,c,{'MaxHitPoints':300,'WorkToBuild':2500,'Beauty':8},interactionCellOffset='(0,0,-2)' if n=='Heat_Fireplace' else '(0,0,-1)',passability='Impassable',fillPercent=.8,recipes='-',hasInteractionCell='-',thingClass='Building',placeWorkers=['PlaceWorker_Heater','PlaceWorker_GlowRadius'])
        cs=e.find('comps')
        for c0 in list(cs):
            if c0.get('Class') in('CompProperties_FireOverlay','CompProperties_MeditationFocus'): cs.remove(c0)
        cs.find("li[@Class='CompProperties_HeatPusher']/heatPerSecond").text=str(h); return e
    o+=[fire('Heat_Fireplace','석조 벽난로','장작을 때는 큰 돌 벽난로.',1,{'BlocksGranite':60,'WoodLog':20},28),
        plain('WW_Travel_Floo','플루 벽난로','초록 불꽃이 타는 벽난로.'+NY,'Misc',graphicData=G('Travel_Floo'),costList={'BlocksGranite':50,'Steel':20},size='(2,1)',researchPrerequisites=STAGE[2],statBases={'MaxHitPoints':300,'WorkToBuild':3000,'Mass':60,'Flammability':0,'Beauty':6},comps=glow(6,'(120,200,120,0)'))]
    # 오락
    o+=[base('ChessTable','Joy_Bones','뼈 주사위','뼈를 깎아 만든 주사위 놀이판.',0,{'WoodLog':20},{'Beauty':0,'JoyGainFactor':.8,'WorkToBuild':1200},minTechLevelToBuild='-'),base('ChessTable','Joy_WizardChess','마법사 체스','말이 스스로 움직이는 체스판.',1,{'WoodLog':50,'BlocksMarble':10},{'JoyGainFactor':1.15}),
        base('TubeTelevision','Joy_Wireless','마법사 라디오','마법사 방송이 나오는 라디오.',2,{'WoodLog':30,'Steel':20,'ComponentIndustrial':1},{'JoyGainFactor':1,'WorkToBuild':4000},constructionSkillPrerequisite='-')]
    # 장식, 시계
    de=lambda n,l,d,s,c,b,hp=80:plain('WW_'+n,l,d,graphicData=G(n),costList=c,size=size(n),rotatable='false',statBases={'MaxHitPoints':hp,'WorkToBuild':900,'Mass':6,'Flammability':.6,'Beauty':b},**({'researchPrerequisites':STAGE[s]} if s else {}))
    o+=[de('Decor_Charm','매단 부적','뼈와 깃털을 엮은 부적.',0,{'WoodLog':5,'Leather_Plain':5},6),de('Decor_Armour','갑옷 장식','빈 갑옷 한 벌.',1,{'Steel':60},18,200),de('Decor_Photo','움직이는 가족사진','사진 속 사람이 손을 흔든다.',2,{'WoodLog':5,'Silver':10},10),
        de('Clock_Sunstone','해그림자 돌','그림자로 시각을 읽는 돌.',0,{'BlocksGranite':15},4,150),de('Clock_Longcase','대형 괘종시계','키 큰 괘종시계.',1,{'WoodLog':50,'Steel':15},14),de('Clock_Family','가족 위치 시계','바늘마다 가족의 이름이 있다.'+NY,2,{'WoodLog':20,'Gold':5},14)]
    # 작업대와 시설
    o+=[base('SimpleResearchBench','Study_SpellDesk','주문 연구대','주문서를 펼쳐 놓고 연구하는 책상. 지금은 일반 연구대로 작동한다.',1,{'WoodLog':90,'Steel':20},{'Beauty':2},interactionCellOffset='(0,0,-1)'),
        base('SimpleResearchBench','Study_Archive','금서 서고','사슬로 묶은 책장이 딸린 연구 책상. 지금은 일반 연구대로 작동한다.',1,{'WoodLog':140,'Steel':40,'Gold':5},{'Beauty':5,'ResearchSpeedFactor':.9},interactionCellOffset='(0,0,-1)'),
        base('HandTailoringBench','Bench_Robes','마법사 재봉대','로브, 망토, 모자를 짓는 재봉대.',1,{'WoodLog':75,'Steel':10},{'WorkTableWorkSpeedFactor':.8})]
    g=base('HydroponicsBasin','School_Greenhouse','온실 화단','기름진 흙을 채운 화단. 지붕 아래에서는 조명이 필요하다.',1,{'WoodLog':80,'Steel':20},{'Beauty':2,'Cleanliness':-1,'Flammability':.8},fertility=1.6,constructionSkillPrerequisite='-',defaultPlacingRot='-'); cs=g.find('comps')
    for c in list(cs):
        if c.get('Class')!='CompProperties_Forbiddable': cs.remove(c)
    o.append(g)
    fc=lambda n,l,d,s,c,b,cat='Production',**k:plain('WW_'+n,l,d+NY,cat,graphicData=G(n),costList=c,size=size(n),statBases={'MaxHitPoints':200,'WorkToBuild':2000,'Mass':30,'Flammability':.6,'Beauty':b},**({'rotatable':'false'} if not W.B[n][3] else {}),**({'researchPrerequisites':STAGE[s]} if s else {}),**k)
    o+=[fc('Bench_RuneCircle','룬석 원','선돌 여섯 개를 둥글게 세운 자리.',0,{'BlocksGranite':60},8,parent='BuildingBase'),fc('Bench_OpenCauldron','노천 가마솥','모닥불에 얹은 무쇠솥.',0,{'Steel':30,'WoodLog':10},1),fc('Bench_WandSpot','지팡이 깎는 자리','나무를 깎는 그루터기.',0,{'WoodLog':10},0),
        fc('Bench_Potions','마법약 작업대','솥과 유리병이 놓인 돌 작업대.',1,{'BlocksGranite':40,'Steel':30},1),fc('Bench_Wandmaker','지팡이 공방','지팡이 재료를 늘어놓은 작업대.',1,{'WoodLog':80,'Silver':20},2),fc('Study_RuneSlab','룬 석판','룬 하나를 깊게 새긴 돌판.',0,{'BlocksGranite':20},4),
        fc('School_Lectern','교탁','책을 펼쳐 놓는 교탁.',1,{'WoodLog':35},3),fc('School_DuelStage','결투 연단','긴 융단을 깐 연단.',1,{'WoodLog':150,'Cloth':40},8,parent='BuildingBase'),fc('School_Owlery','부엉이장','부엉이가 쉬는 횃대.',1,{'WoodLog':100},4,parent='BuildingBase'),fc('Bench_MuggleArtefact','머글 물건 작업대','머글 전자제품을 뜯어보는 작업대.',2,{'Steel':80,'ComponentIndustrial':2},0)]
    # 벽
    white=[{'stuff':s,'color':'(1,1,1)'} for s in ('BlocksSandstone','BlocksGranite','BlocksLimestone','BlocksSlate','BlocksMarble')]
    def wall(n,l,d,pct,b,wood=None,stone=0,extra=None,tint=False,s=1,**st):
        kw=dict(graphicData={'texPath':f'WW/Wall/{n}','graphicClass':'Graphic_Single','linkType':'CornerFiller','linkFlags':['Wall','Rock']},uiIconPath=f'WW/Wall/{n}_Icon',researchPrerequisites=STAGE[s])
        if stone: kw.update(costStuffCount=stone,stuffCategories=['Stony']); extra and kw.update(costList=extra); (not tint) and kw.update(colorPerStuff=white); hp=300*pct
        else: kw.update(**NOST,costList=wood,useStuffTerrainAffordance='-'); hp=510*pct
        return clone('Wall','WW_Wall_'+n,l,d,stats={'MaxHitPoints':round(hp),'Beauty':b,**st},**kw)
    o+=[wall('Wattle','욋가지 흙벽','가지를 엮고 흙을 바른 벽.',.25,-1,{'WoodLog':3,'Hay':5},s=0),wall('RuneLog','룬 새김 통나무벽','통나무마다 룬을 새긴 벽.',.4,0,{'WoodLog':8},s=0),wall('Megalith','거석벽','다듬지 않은 큰 돌을 세운 벽.',.9,0,stone=5,s=0,WorkToBuild=400),
        wall('Castle','성벽','크기가 다른 석재를 엇갈려 쌓은 벽.',1.4,1,stone=8,tint=True,WorkToBuild=300),wall('Panelled','목재 패널벽','아래는 참나무 판, 위는 회벽이다.',.9,2,stone=4,extra={'WoodLog':4}),wall('Portrait','초상화 벽','액자를 건 벽.',.9,6,stone=5,extra={'Cloth':5}),wall('Dungeon','지하 감옥 벽','쇠고리가 박힌 두꺼운 벽.',1.5,-3,stone=8,extra={'Steel':2},tint=True,WorkToBuild=300),
        wall('Brick','벽돌벽','적갈색 벽돌벽.',1,1,stone=4,extra={'Steel':1},s=2),wall('Wallpaper','벽지 벽','줄무늬 벽지를 바른 벽.',.45,3,{'WoodLog':4,'Cloth':2},s=2),wall('Tiled','타일 벽','닦기 쉬운 타일 벽.',.8,1,stone=5,tint=True,s=2,Cleanliness=.1)]
    # 문, 창, 기둥
    dr=lambda k,l,d,s,c,hp,**st:clone('Door','WW_Door_'+k,l,d,graphicData={'texPath':f'WW/Door/{k}','graphicClass':'Graphic_Single','damageData':{'enabled':'false'}},uiIconPath=f'WW/Door/{k}_Icon',**NOST,costList=c,useStuffTerrainAffordance='false',stats={'MaxHitPoints':hp,**st},**({'researchPrerequisites':STAGE[s]} if s else {}))
    o+=[dr('Hide','가죽 가리개','가죽을 늘어뜨린 가리개. 빨리 열린다.',0,{'Leather_Plain':20,'WoodLog':5},60,DoorOpenSpeed=2),dr('OakIron','쇠띠 참나무 문','쇠띠를 두른 두꺼운 문. 천천히 열린다.',1,{'WoodLog':30,'Steel':20},400,DoorOpenSpeed=.7),dr('Password','암호 초상화 문','초상화가 암호를 묻는 문. 암호 기능은 아직 없다.',1,{'WoodLog':25,'Cloth':10,'Gold':2},250,Beauty=5),
        dr('Platform','승강장 벽','벽돌벽처럼 보이는 문.',2,{'BlocksGranite':25,'Steel':5},350),dr('Vanishing','사라지는 문','돌벽처럼 보이는 문.',1,{'BlocksGranite':30,'Silver':10},350),dr('Muggle','머글 현관문','우편 투입구가 달린 현관문.',2,{'WoodLog':25,'Steel':10},200,Beauty=2)]
    win=lambda n,l,d,s,c,**k:clone('Wall','WW_'+n,l,d,graphicData={**G(n),'linkFlags':['Wall','Rock']},**NOST,costList=c,rotatable='true',blockLight='false',castEdgeShadows='false',useStuffTerrainAffordance='-',terrainAffordanceNeeded='Light',drawStyleCategory='-',researchPrerequisites=STAGE[s],stats={'MaxHitPoints':120,'Beauty':3,'WorkToBuild':600})
    o+=[win('Window_Lancet','첨두 창','뾰족한 아치 창. 빛을 막지 않는다.',1,{'BlocksGranite':5,'Steel':5}),win('Window_Sash','내리닫이창','위아래로 여닫는 창. 빛을 막지 않는다.',2,{'WoodLog':5,'Steel':5}),
        base('Column','Column_Ribbed','갈비 기둥','지붕을 받치는 돌기둥.',1,{'BlocksGranite':20},{'Beauty':5,'Flammability':0})]
    for e in o[-3:-1]: # 창은 벽 전용 청사진 그림을 쓰지 않는다
        drop(e.find('building'),'blueprintGraphicData','isPlaceOverableWall')
    return o
def floors():
    o=[]
    def fl(k,l,d,s,c,w,name=None,color=None,**st):
        o.append(clone('WoodPlankFloor','WW_Floor_'+(name or k),l,d,'TerrainDef',texturePath=f'WW/Terrain/{k}',costList=c,color=color or '-',researchPrerequisites=STAGE[s],uiOrder=2200,stats={'WorkToBuild':w,**st}))
    fl('Rush','골풀 깔개','골풀을 엮어 깐 바닥.',0,{'Hay':4},60,Cleanliness=-.1,Flammability=.5); fl('WornFlag','닳은 판석','발길에 모서리가 닳은 판석.',1,{'BlocksGranite':4},900,color='(150,146,136)',Beauty=1,Flammability=0); fl('Chequer','체스판 바닥','밝고 어두운 돌을 번갈아 깐 바닥.',1,{'BlocksMarble':3,'BlocksSlate':3},1300,Beauty=3,Flammability=0)
    for h,(ko,a,b) in W.HOUSES.items(): fl('HouseCarpet',f'기숙사 양탄자({ko})',f'{ko} 색 양탄자.',1,{'Cloth':7},800,'HouseCarpet_'+h,'({},{},{})'.format(*(int(a[i:i+2],16) for i in(1,3,5))),Beauty=3,Flammability=.32)
    fl('Lino','리놀륨','닦기 쉬운 얇은 바닥재.',2,{'Cloth':2,'Steel':1},200,Cleanliness=.1); fl('Parquet','쪽모이 마루','나무 조각을 짜 맞춘 마루.',2,{'WoodLog':5},400,Beauty=2)
    return o
LAY={'OnSkin':('Apparel_BasicShirt',['Torso','Shoulders']),'Middle':('Apparel_BasicShirt',['Torso','Shoulders','Arms']),'Shell':('Apparel_Duster',['Torso','Neck','Shoulders','Arms','Legs']),'Overhead':('Apparel_CowboyHat',['UpperHead','FullHead'][:1]),'Belt':('Apparel_BasicShirt',['Waist'])}
def apparel():
    o=[]
    def ap(n,l,d,layer,cost,sharp,cold,off=None,work=4000,parts=None,tag='WW_Medieval',tex=None):
        src,gr=LAY[layer]; f='WW/Apparel/'+(tex or n)
        A={'bodyPartGroups':parts or gr,'wornGraphicPath':f,'layers':[layer],'tags':['WW_Wizard',tag],'defaultOutfitTags':['Worker'],'canBeDesiredForIdeo':'false'}
        if layer=='Overhead': A['countsAsClothingForNudity']='false'
        if layer=='Belt': A['wornGraphicData']={'renderUtilityAsPack':'false'}; A['countsAsClothingForNudity']='false'
        e=clone(src,'WW_Apparel_'+n,l,d,**{**NOST},costList=cost,graphicData={'texPath':f,'graphicClass':'Graphic_Single'},colorGenerator='-',apparel=A,equippedStatOffsets=off or '-',
            stats={'WorkToMake':work,'ArmorRating_Sharp':sharp,'ArmorRating_Blunt':round(sharp*.5,3),'ArmorRating_Heat':round(sharp*.6,3),'Insulation_Cold':cold,'Insulation_Heat':round(cold*.35,1)},
            recipeMaker={'researchPrerequisite@Inherit=False':'' } if False else {'recipeUsers':['WW_Bench_Robes'],'displayPriority':300})
        for s in ('StuffEffectMultiplierArmor','StuffEffectMultiplierInsulation_Cold','StuffEffectMultiplierInsulation_Heat'): drop(e.find('statBases'),s)
        o.append(e)
    P='WW_Primitive'; M='WW_Modern'
    ap('DruidTunic','드루이드 덧옷','허리를 끈으로 묶는 거친 덧옷.','OnSkin',{'Cloth':50},.05,6,{'PlantHarvestYield':.05},1800,['Torso','Shoulders','Legs'],P)
    ap('MossCloak','이끼 망토','이끼 빛깔 가죽 망토.','Shell',{'Leather_Plain':70,'Hay':10},.12,14,None,5000,None,P); ap('FeatherHood','깃털 두건','깃털을 꽂은 가죽 두건.','Overhead',{'Leather_Plain':25},.08,5,{'TameAnimalChance':.1},1800,None,P); ap('BoneBelt','뼈 부적 띠','뼈를 매단 허리띠.','Belt',{'Leather_Plain':15},0,0,None,900,None,P)
    ap('SchoolUniform','교복 셔츠와 넥타이','셔츠, 넥타이, 짙은 하의 한 벌.','OnSkin',{'Cloth':45},.03,4,{'GlobalLearningFactor':.03},2000,['Torso','Shoulders','Arms','Legs']); ap('SchoolVest','교복 조끼','양털로 짠 조끼.','Middle',{'WoolSheep':35},.05,6,None,2200,['Torso','Shoulders'])
    for h,(ko,a,b) in W.HOUSES.items(): ap('SchoolRobe_'+h,f'학생 로브({ko})',f'{ko} 색 안감을 댄 검은 로브.','Shell',{'Cloth':80},.08,10,{'GlobalLearningFactor':.05},6000); ap('HouseScarf_'+h,f'기숙사 목도리({ko})',f'{ko} 색 줄무늬 목도리.','Belt',{'WoolSheep':20},0,4,None,1200)
    ap('PointedHat','뾰족모자','끝이 휜 뾰족모자.','Overhead',{'Cloth':25},.05,4,None,1800); ap('ThickGloves','두꺼운 보호 장갑','약초를 다룰 때 끼는 장갑.','Belt',{'Leather_Heavy':15},.2,2,{'PlantWorkSpeed':.03},1000,['Hands'])
    for i,(l,c,s) in enumerate((('수습 로브',{'Cloth':80},.08),('상급생 로브',{'Cloth':90,'Silver':10},.12),('교수 로브',{'DevilstrandCloth':80},.2),('위즌가모트 로브',{'DevilstrandCloth':90,'Gold':15},.25),('대마법사 로브',{'Hyperweave':60,'Gold':30},.32)),1): ap(f'Robe{i}',l,f'{i}단계 마법사의 로브.','Shell',c,s,10+i*2,None,5000+i*2500)
    ap('AurorCoat','오러 가죽 외투','띠를 졸라매는 긴 가죽 외투.','Shell',{'Leather_Plain':90,'Steel':10},.45,14,None,12000); ap('HideJacket','두꺼운 가죽 재킷','비늘 결이 남은 두꺼운 가죽 재킷.','Shell',{'Leather_Heavy':100},.58,16,{'MoveSpeed':-.1},14000,['Torso','Neck','Shoulders','Arms'])
    ap('HealerRobe','치유사 로브','연두색 치유사 로브.','Shell',{'Cloth':80},.08,8,{'MedicalTendQuality':.1},6000); ap('QuidditchKit','퀴디치 경기복','가슴에 금색 띠를 두른 경기복.','Shell',{'Cloth':60,'Leather_Plain':25},.18,10,None,7000); ap('DressRobe','무도회 예복','보랏빛 앞단을 댄 예복.','Shell',{'Cloth':70,'Silver':15},.05,8,{'SocialImpact':.1},9000)
    ap('KnitJumper','손뜨개 스웨터','금색 줄을 넣어 뜬 스웨터.','Middle',{'WoolSheep':45},.05,10,None,2600,None,M); ap('Tweed','트위드 정장','단정한 트위드 정장.','Middle',{'Cloth':70},.08,8,{'ResearchSpeed':.04},6000,None,M); ap('Denim','청재킷','빛바랜 청재킷.','Shell',{'Cloth':60},.14,8,None,4000,['Torso','Neck','Shoulders','Arms'],M); ap('MuggleDisguise','어긋난 머글 차림','색도 계절도 맞지 않는 머글 옷차림.','Shell',{'Cloth':60},.06,6,None,3500,None,M); ap('MinistrySuit','마법부 직원 정장','각 잡힌 짙은 정장.','Shell',{'Cloth':80},.1,8,{'TradePriceImprovement':.06},8000,None,M)
    ap('FlakRobe','방탄 로브','가슴에 방탄판을 넣은 로브.','Shell',{'DevilstrandCloth':60,'Steel':40,'ComponentIndustrial':2},.8,12,{'MoveSpeed':-.1},16000,['Torso','Neck','Shoulders'],M)
    return o
def pawns():
    o=[]
    for n,l,r in (('ShabbyWizard','허름한 마법사',['DruidTunic','MossCloak','PointedHat']),('Apprentice','견습생',['SchoolUniform','SchoolRobe_Gryffindor','HouseScarf_Gryffindor']),('Herbalist','약초꾼',['DruidTunic','FeatherHood','BoneBelt'])):
        e=ET.Element('PawnKindDef',{'ParentName':'BasePlayerPawnKind'})
        for k,v in dict(defName='WW_'+n,label=l,race='Human',defaultFactionDef='PlayerColony',combatPower=35,apparelRequired=['WW_Apparel_'+a for a in r],apparelTags=['WW_Wizard'],apparelMoney='0~0',apparelIgnoreSeasons='true',initialWillRange='0~1',initialResistanceRange='10~17').items(): e.append(el(k,v))
        o.append(e)
    return o
PATCH='''<?xml version="1.0" encoding="utf-8"?>
<Patch>
  <Operation Class="PatchOperationAdd"><xpath>Defs/JoyGiverDef[defName="Play_Chess"]/thingDefs</xpath><value><li>WW_Joy_WizardChess</li><li>WW_Joy_Bones</li></value></Operation>
  <Operation Class="PatchOperationAdd"><xpath>Defs/JoyGiverDef[defName="WatchTelevision"]/thingDefs</xpath><value><li>WW_Joy_Wireless</li></value></Operation>
</Patch>
'''
ABOUT='''<?xml version="1.0" encoding="utf-8"?>
<ModMetaData>
  <name>위저딩 월드 (Wizarding World)</name>
  <author>local</author>
  <packageId>local.wizardingworld</packageId>
  <supportedVersions><li>1.7</li></supportedVersions>
  <modDependencies>
    <li>
      <packageId>brrainz.harmony</packageId>
      <displayName>Harmony</displayName>
      <steamWorkshopUrl>steam://url/CommunityFilePage/2009463077</steamWorkshopUrl>
    </li>
  </modDependencies>
  <loadAfter><li>brrainz.harmony</li></loadAfter>
  <description>개인용. 벽, 문, 바닥, 가구, 작업대, 의복과 인물 3종을 추가한다. 그림은 모두 새로 그렸다.</description>
</ModMetaData>
'''
def write(p,t): p=os.path.join(MOD,p); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w',encoding='utf-8').write(t)
def defs():
    load(); n={}
    for f,L in (('Buildings',buildings()),('Floors',floors()),('Apparel',apparel()),('PawnKinds',pawns())):
        r=ET.Element('Defs'); r.extend(L); ET.indent(r); write(f'Defs/WW_{f}.xml','<?xml version="1.0" encoding="utf-8"?>\n'+ET.tostring(r,encoding='unicode')+'\n'); n[f]=len(L)
    write('Patches/WW_Joy.xml',PATCH); write('About/About.xml',ABOUT); return n
if __name__=='__main__':
    print(defs())
    if 'defs' not in sys.argv: print('텍스처',render(textures(),TEX,[(f'WW/Terrain/{k}',W.floor(k)) for k in W.FLOORS]))
