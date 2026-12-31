"""신비한 동물 정의 생성: 바닐라 Core 동물을 복제하고 사용자가 정한 기준으로 수치를 바꾼다. DLC 정의는 참조하지 않는다.
만들기: python3 tools/build_animals.py   (Defs/WW_Animals.xml, 재료 아이콘, docs/사용/11_생물.md)"""
import copy,glob,os,re,sys,xml.etree.ElementTree as ET
sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import creature_art as C, build_wizard as W
CORE=W.CORE; DEFS=os.path.join(W.MOD,'Defs'); X=ET.SubElement
def load():
    d={}
    for f in glob.glob(CORE+'/ThingDefs_Races/*.xml')+glob.glob(CORE+'/PawnKindDefs*/**/*.xml',recursive=True):
        for x in ET.parse(f).getroot():
            if isinstance(x.tag,str) and x.findtext('defName'): d[x.tag,x.findtext('defName')]=x
    return d
V=load()
def put(p,k,v,first=False):
    o=p.find(k)
    if v is None:
        if o is not None: p.remove(o)
        return
    if o is None: o=X(p,k)
    for c in list(o): o.remove(c)
    if isinstance(v,(list,tuple)):
        o.text=None
        for i in v: X(o,'li').text=str(i)
    elif isinstance(v,dict):
        o.text=None
        for a,b in v.items(): X(o,a).text=str(b)
    else: o.text=str(v)
def tool(label,caps,pw,cd,grp=None,ch=None,stun=None,always=False):
    t=ET.Element('li'); X(t,'label').text=label; put(t,'capacities',caps.split('+')); X(t,'power').text=f'{pw:g}'; X(t,'cooldownTime').text=f'{cd:g}'
    if grp: X(t,'linkedBodyPartsGroup').text=grp
    if always: X(t,'ensureLinkedBodyPartsGroupAlwaysUsable').text='true'
    if ch: X(t,'chanceFactor').text=str(ch)
    if stun: e=X(X(X(t,'surpriseAttack'),'extraMeleeDamages'),'li'); X(e,'def').text='Stun'; X(e,'amount').text=str(stun)
    return t
def head(p,cd=2): return tool('머리','Blunt',p,cd,'HeadAttackTool',.2,None,True)
def paws(p,cd=2,st=None,g='Paw'): return [tool(f'{k} 발톱','Scratch',p,cd,f'Front{s}{g}',None,st) for k,s in (('왼쪽','Left'),('오른쪽','Right'))]
def hoof(p,cd=2,cap='Blunt+Poke'): return [tool(f'{k} 앞발',cap,p,cd,f'Front{s}Leg') for k,s in (('왼쪽','Left'),('오른쪽','Right'))]
bite=lambda p,cd=2.6,ch=.7,cap='Bite',g='Teeth',st=None: tool('독니' if cap=='ToxicBite' else '이빨',cap,p,cd,g,ch,st)
claw=lambda a,b,c=4,st=None: [tool('발톱','Scratch',a,1.5,'Feet',None,st),tool('부리','Bite',b,2,'Beak',None,st),head(c)]
R=lambda x:float(f'{x:.3g}')
T,TS,B,CB,TU,TR,TRS,A,D,ED,MF='TemperateForest TemperateSwamp BorealForest ColdBog Tundra TropicalRainforest TropicalSwamp AridShrubland Desert ExtremeDesert WW_Biome_MagicForest'.split()
BIO={T:'온대림',TS:'온대 늪',B:'한대림',CB:'냉대 늪',TU:'툰드라',TR:'열대 우림',TRS:'열대 늪',A:'건조 관목지',D:'사막',ED:'극한 사막',MF:'마법숲'}
# 이름, 한국어, 등급, 복제할 바닐라, 기준 설명, 전투력, 몸집, 체력, 속도, 날카로움/둔기/열 방어, 야생성, 훈련, 공격, 그림 크기, 출현, 기타
L=[]
def a(n,ko,g,base,ref,cp,bs,hp,sp,arm,wild,tr,tools,draw,bio,desc,**k): L.append(dict(n=n,ko=ko,g=g,base=base,ref=ref,cp=cp,bs=bs,hp=hp,sp=sp,arm=arm,wild=wild,tr=tr,tools=tools,draw=draw,bio=bio,desc=desc,**k))
BIRD=dict(meat='Cassowary',leather='Leather_Bird')
a('Augurey','어거레이','XX','Goose','거위',35,.6,.4,2.3,0,.6,'None',claw(3,5.6,2),1.35,{T:.2,TS:.3,B:.1,MF:.4},'마르고 어두운 녹흑색 새. 비가 오기 전에 낮고 떨리는 소리로 운다.',mv=90,egg=4,food='OmnivoreAnimal',**BIRD)
a('Diricawl','디리콜','XX','Turkey','칠면조',50,.6,.6,3.6,0,.45,'None',claw(5,6,4,14),1.4,{TR:.3,TRS:.3,T:.1,MF:.2},'날지 못하는 통통한 새. 깃털이 복슬복슬하다.',mv=100,egg=2,**BIRD)
a('Puffskein','퍼프스킨','XX','YorkshireTerrier','요크셔테리어',30,.32,.4,3.1,0,.1,'None',paws(3.6)+[bite(4.8,2),head(2)],.9,{T:.3,B:.2,MF:.5},'온순한 둥근 털뭉치. 긴 혀로 음식 찌꺼기를 찾아 먹는다.',mv=100,leather='WW_PuffskeinFur')
a('Crup','크럽','XXX','LabradorRetriever','허스키와 리트리버의 중간',72,.8,1.0,5.0,0,.2,'Advanced',paws(9)+[bite(14.2),head(5.5)],1.65,{T:.07,B:.07,A:.07,MF:.1},'꼬리가 둘로 갈라진 개. 마법사에게 충성스럽다.',mv=250)
a('Hodag','호다그','XXX','Husky','허스키의 약 1.15배',90,1.0,1.2,5.0,0,.35,'Advanced',paws(11.2)+[bite(16.3),head(7)],1.9,{T:.07,B:.07,TS:.07},'개구리 같은 머리에 뿔이 나고 등에 가시가 선 짐승.',mv=320,leather='Leather_Plain',animalType=None,nuzzle=None)
a('Jarvey','자베이','XXX','Alphabeaver','알파비버',40,.45,.7,3.7,0,.75,'Advanced',paws(7.2)+[bite(8.5,2),head(3)],1.3,{T:.2,TS:.1,MF:.2},'덩치 큰 족제비를 닮은 동물. 짧고 무례한 말을 쏟아 낸다.',mv=250,untrain=['Basic','Combat','Help','Work'],food='OmnivoreAnimal, OvivoreAnimal',hunger=.25,group='1~2')
a('Kneazle','니즐','XXX','Cat','고양이의 약 1.15배',40,.37,.48,4.6,0,.3,'None',paws(6.9,1.5,14)+[bite(8,2,st=14),head(3.5)],1.15,{T:.1,B:.05,MF:.2},'귀가 크고 꼬리가 사자 같은 영리한 고양이형 동물.',mv=150)
a('Nogtail','노그테일','XXX','Pig','돼지',45,1.7,.7,3.9,0,.3,'None',[bite(7.3,2),head(6)],1.55,{T:.15,TS:.15},'다리가 긴 돼지 모양의 동물. 돼지우리에 숨어들곤 한다.',mv=200,meat='Pig')
a('Streeler','스트릴러','XXX','Tortoise','용암달팽이',55,.9,.8,.85,(.55,.25,.65),.25,'None',[tool('이빨','Bite',9,4,'Mouth',.7),head(6,4)],2.0,{TR:.15,TRS:.2},'껍데기 색이 계속 바뀌는 거대 달팽이. 몸에 독이 있다.',mv=180,body='WW_Body_Snail',temp=(0,70),food='VegetarianRoughAnimal',hunger=.2,life=22,group='1~2',leather=0,prod=('WW_StreelerVenom',5),race=dict(roamMtbDays=7,gestationPeriodDays=6.66))
LIZ=dict(body='QuadrupedAnimalWithClawsTailAndJowl',hunger=.2,life=12,food='CarnivoreAnimal',leather='Leather_Lizard',mv=175)
liz=lambda: paws(8,2,g='Claws')+[bite(12,cap='ToxicBite'),head(5)]
a('Dugbog','더그보그','XXX','Iguana','왕도마뱀',60,.6,1.0,3.6,0,.5,'None',liz(),2.0,{TS:.5,TRS:.5,CB:.2},'늪에서 떠다니는 통나무처럼 보이는 동물. 지나가는 짐승의 발목을 문다.',egg=6,temp=(0,60),race=dict(predator='true',maxPreyBodySize=.8),**LIZ)
a('Salamander','살라맨더','XXX','Iguana','왕도마뱀',60,.6,1.0,3.6,0,.5,'None',liz(),1.7,{A:.5,D:.5},'불꽃 곁을 좋아하는 도마뱀. 피는 치료 재료로 쓰인다.',egg=6,temp=(0,60),prod=('WW_SalamanderBlood',5),race=dict(predator='true',maxPreyBodySize=.8),**LIZ)
a('Hippocampus','히포캄푸스','XXX','Rhinoceros','코뿔소',270,3.0,3.5,5.0,0,.9,'Intermediate',hoof(19,2,'Blunt')+[bite(19),head(15)],3.0,{T:.2,TS:.2,B:.2,CB:.2,TR:.2,TRS:.2,A:.2},'앞쪽은 말이고 뒤쪽은 물고기인 바다 동물.',mv=900,body='QuadrupedAnimalWithHooves',meat='Horse',leather='Leather_Plain',group='1~2',sea=True,race=dict(waterSeeker='true',waterCellCost=1))
grif=lambda k: paws(R(21*k),1.7,14)+[tool('부리','Bite',R(28*k),2,'Teeth',None,19),head(R(17*k))]
a('Hippogriff','히포그리프','XXX','Horse','그리핀의 80%',400,3.2,5.6,5.8,(.48,.32,.24),.85,'Advanced',grif(.8),3.6,{T:.03,B:.05,MF:.1},'독수리의 앞몸과 말의 뒷몸을 가진 자존심 강한 동물.',mv=3000,body='QuadrupedAnimalWithPaws',meat='Horse',leather='Leather_Plain',temp=(-25,50),food='OmnivoreAnimal',hunger=1.2,life=60,group='1~2',race=dict(roamMtbDays=None,manhunterOnDamageChance=1,manhunterOnTameFailChance=.5),noarr=1)
a('Erumpent','에럼펀트','XXXX','Elephant','코끼리의 약 1.2배',320,4.4,4.3,4.8,(.2,.2,0),.85,'Advanced',[tool('뿔','Scratch+Stab',30,2.6,'HornAttackTool')]+hoof(20,2,'Blunt')+[head(17)],4.3,{A:.05,TR:.05},'코뿔소를 닮은 거대한 짐승. 큰 뿔 하나가 솟아 있다.',mv=1200,body='QuadrupedAnimalWithHoovesAndHorn',meat='Rhinoceros',leather='Leather_Rhinoceros',horn='WW_ErumpentHorn',group='1~2')
a('Reem','리엠','XXXX','Cow','소',75,2.4,1.5,3.2,0,.5,'None',[bite(8.8),head(7)]+hoof(8),2.8,{A:.05,T:.02},'금빛 가죽을 가진 희귀한 소.',mv=600,group='1~3',meat='Cow')
a('Griffin','그리핀','XXXX','Horse','Medieval Overhaul 그리폰',500,4.0,7.0,5.8,(.6,.4,.3),.9,'Advanced',grif(1),4.4,{T:.01,B:.02,A:.02},'독수리의 앞몸과 사자의 뒷몸을 가진 사나운 짐승. 보물을 지키는 데 쓰인다.',mv=4500,body='QuadrupedAnimalWithPaws',leather='Leather_Panthera',meat=None,temp=(-15,50),food='CarnivoreAnimal, OvivoreAnimal',hunger=1.75,life=220,group='1',noarr=1,race=dict(roamMtbDays=None,predator='true',maxPreyBodySize=6,meatLabel=None,herdAnimal='false',manhunterOnDamageChance=1,manhunterOnTameFailChance=.8),stat=dict(CaravanRidingSpeedFactor=1.8))
big=dict(meat='Cassowary',leather='Leather_Bird',temp=(-30,60),noarr=1)
a('Thunderbird','천둥새','XXXX','Turkey','독수리의 약 1.33배',55,.8,.8,3.6,0,.9,'Intermediate',claw(6.7,8,5.3,14),2.1,{A:.02,D:.03},'폭풍을 몰고 다닌다는 북아메리카의 큰 새.',mv=1500,food='CarnivoreAnimal',hunger=.3,life=60,egg=30,feather='WW_Core_ThunderbirdFeather',race=dict(roamMtbDays=None),**big)
a('Phoenix','불사조','XXXX','Turkey','독수리의 약 1.33배',55,.8,.8,3.6,0,.95,'Intermediate',claw(6.7,8,5.3,14),1.9,{D:.01,A:.01,MF:.02},'재에서 다시 태어난다는 온순한 붉은 새.',mv=2500,food='VegetarianRoughAnimal',hunger=.3,life=500,feather='WW_Core_PhoenixFeather',race=dict(roamMtbDays=None,disableMating='true'),**big)
a('Unicorn','유니콘','XXXX','Horse','말의 약 1.1배',115,2.5,2.0,6.3,0,.75,'None',[tool('뿔','Scratch+Stab',14,2,'HornAttackTool')]+hoof(8)+[bite(5,2,.5),head(11,2.9)],2.25,{T:.03,B:.03,MF:.15},'새하얀 털에 뿔 하나가 난 빠른 말.',mv=1800,body='QuadrupedAnimalWithHoovesAndHorn',meat='Horse',horn='WW_UnicornHorn',group='1~2',stat=dict(CaravanRidingSpeedFactor=1.7))
a('Tebo','테보','XXXX','WildBoar','멧돼지(방어 추가)',65,.85,.7,4.6,(.35,.25,.1),.6,'None',[tool('엄니','Scratch+Stab',9.7,2,'TuskAttackTool'),bite(8.5,2,.6),head(5)],2.5,{TR:.1,TRS:.05,A:.1},'가죽이 질긴 잿빛 혹멧돼지.',mv=350,group='2~4')
# XXXXX: 트럼보 기준 배율 k. 전투력 500k, 체력 8k, 공격 (0.7+0.3k)배
BEAST={}
def x5(n,ko,k,bs,sp,mk,draw,desc,cnt='1~1',w=1,tex=None,heat=.3,grp=None,**kw):
    p=lambda v:R(v*(.7+.3*k)); ar=(round(min(.9,.6+(k-1)*.25),2),round(min(.7,.4+(k-1)*.2),2),heat)
    if k<1: ar=(.4,.25,.1)
    a(n,ko,'XXXXX','Thrumbo',f'트럼보의 {k:g}배',int(500*k),bs,R(8*k),sp,ar,.99,'None',mk(p),draw,{},desc,mv=int(4000*k),temp=(-40,60),food='CarnivoreAnimal, OvivoreAnimal',noarr=1,rare=True,tex=tex,stat=dict(CaravanRidingSpeedFactor=None),**kw)
    e=BEAST.setdefault(grp or n,dict(kinds=[],cnt=cnt,w=w)); e['kinds'].append('WW_Animal_'+n)
cat=lambda p: paws(p(23))+[bite(p(28)),head(p(17))]
drg=lambda cap: lambda p: paws(p(23),2,g='Claws')+[bite(p(28),cap=cap),tool('꼬리','Blunt',p(19),2),head(p(17))]
SN=dict(body='Snake',snd='Cobra',des='Cobra',leather='Leather_Lizard'); LI=dict(body='QuadrupedAnimalWithPawsAndTail',snd='Cougar',des='Cougar',leather='Leather_Panthera')
x5('Nundu','눈두',1.8,4,6.0,cat,4.4,'소리 없이 움직이는 거대한 표범. 숨결이 병을 옮긴다고 전해진다.',w=.5,**LI)
DR=dict(HungarianHorntail=(1.7,4.5,5.5,5.6,'검은 비늘에 청동빛 뿔과 꼬리 가시가 있다. 가장 위험한 품종으로 꼽힌다.'),UkrainianIronbelly=(1.65,5,4.6,6.2,'금속 같은 회색 비늘을 가진 가장 큰 품종. 느리지만 무겁다.'),RomanianLonghorn=(1.6,4.5,5.5,5.5,'짙은 초록 비늘과 긴 금빛 뿔을 가졌다.'),NorwegianRidgeback=(1.55,4.4,5.5,5.4,'등을 따라 검은 돌기가 솟았고 이빨에 독이 있다.'),PeruvianVipertooth=(1.5,3.6,6.3,4.6,'구릿빛의 가장 작은 품종. 빠르고 이빨에 독이 있다.'),ChineseFireball=(1.5,4.4,5.5,5.4,'붉은 비늘에 얼굴 둘레로 금빛 가시가 났다.'),HebrideanBlack=(1.5,4.4,5.5,5.4,'거친 검은 비늘과 보랏빛 눈을 가졌다.'),SwedishShortSnout=(1.4,4.2,5.7,5.2,'은청색 비늘을 가졌다.'),WelshGreen=(1.3,4.2,5.5,5.2,'초록 비늘이 풀밭에 잘 섞이는 온순한 품종.'),AntipodeanOpaleye=(1.3,4.2,5.5,5.2,'진주빛 비늘과 무지갯빛 눈을 가졌다. 공격성이 낮은 편이다.'))
for n,(k,bs,sp,dw,ds) in DR.items(): x5('Dragon_'+n,C.DR[n][0],k,bs,sp,drg('ToxicBite' if n in('NorwegianRidgeback','PeruvianVipertooth') else 'Bite'),dw,ds,w=1,tex=f'WW/Animal/Dragon/{n}',heat=.9,grp='Dragon',body='QuadrupedAnimalWithClawsTailAndJowl',snd='Warg',des='Thrumbo',leather='Leather_Lizard')
x5('Basilisk','바실리스크',1.45,4,5.0,lambda p:[bite(p(32),2.2,1,'ToxicBite','Mouth'),tool('꼬리','Blunt',p(21),2),head(p(17))],5.0,'거대한 뱀. 독니에 물리면 치명적이다.',w=.7,**SN)
x5('Manticore','만티코어',1.3,3.5,5.6,lambda p:paws(p(21))+[bite(p(24)),tool('꼬리 독침','ToxicBite',p(28),2.6),head(p(15))],4.0,'사람 얼굴과 사자 몸, 전갈 꼬리를 가진 괴물.',w=.8,**LI)
x5('Chimaera','키메라',1.15,3,5.5,lambda p:paws(p(21))+[bite(p(26)),tool('뿔','Scratch+Stab',p(23),2,'HeadAttackTool'),head(p(15))],3.8,'사자 머리와 염소 몸, 용 꼬리를 가진 피에 굶주린 괴물.',w=.8,**{**LI,'leather':'Leather_Heavy'})
x5('HornedSerpent','뿔뱀',1.0,3.5,5.0,lambda p:[bite(p(28),2.4,1,'Bite','Mouth'),tool('뿔','Scratch+Stab',p(23),2,'HeadAttackTool'),tool('꼬리','Blunt',p(19),2),head(p(17))],4.8,'이마에 보석이 박힌 뿔 달린 큰 뱀.',**SN)
x5('Acromantula','아크로맨투라',.5,2.5,5.2,lambda p:[bite(p(24),2.2,1,'ToxicBite','Mouth'),tool('왼쪽 앞다리','Scratch',p(18),2),tool('오른쪽 앞다리','Scratch',p(18),2),head(p(12))],3.4,'사람 말을 하는 여덟 눈의 거대 거미. 무리를 이룬다.',cnt='2~4',body='BeetleLike',snd='BigInsect',des='Megaspider',leather=0)

SND={'Cobra':'Wounded Death Call Angry','Cougar':'Injured Death . Angry','Warg':'Wounded Death Call Angry','BigInsect':'Pain Death Call Angry'}
def strip(x):   # DLC 전용 줄과 다른 동물을 가리키는 줄을 없앤다
    for p in list(x.iter()):
        for c in list(p):
            if isinstance(c.tag,str) and (c.get('MayRequire') or c.tag in('devNote','specialTrainables','canCrossBreedWith','crossAggroWith','willNeverEat','flightStartChanceOnJobStart','canFlyIntoMap','canLeaveMapFlying','leaveMapOnFleeChance','MaxFlightTime','FlightCooldown')): p.remove(c)
def thing(s):
    x=copy.deepcopy(V['ThingDef',s['base']]); strip(x); n='WW_Animal_'+s['n']; r=x.find('race'); st=x.find('statBases')
    for k,v in (('defName',n),('label',s['ko']),('description',s['desc'])): put(x,k,v)
    ar=s['arm'] or (None,)*3
    for k,v in dict(MoveSpeed=s['sp'],MarketValue=s['mv'],Wildness=s['wild'],ArmorRating_Sharp=ar[0],ArmorRating_Blunt=ar[1],ArmorRating_Heat=ar[2],**s.get('stat',{})).items(): put(st,k,v or (0 if k=='Wildness' else None))
    if 'temp' in s: put(st,'ComfyTemperatureMin',s['temp'][0]); put(st,'ComfyTemperatureMax',s['temp'][1])
    for k,v in dict(baseBodySize=s['bs'],baseHealthScale=s['hp'],trainability=s['tr'],untrainableTags=s.get('untrain')).items(): put(r,k,v)
    for k,q in (('body','body'),('foodType','food'),('baseHungerRate','hunger'),('lifeExpectancy','life'),('animalType','animalType'),('nuzzleMtbHours','nuzzle')):
        if q in s: put(r,k,s[q])
    if s['rare']: put(r,'disableMating','true')
    if r.find('gestationPeriodDays') is None: put(r,'gestationPeriodDays',10)
    if 'meat' in s:
        put(r,'useMeatFrom',s['meat'])
        if s['meat']: put(r,'meatLabel',None)
    elif s['base'] not in('Goose',): put(r,'useMeatFrom',None); put(r,'meatLabel',s['ko']+' 고기')
    if 'leather' in s:
        put(r,'leatherDef',s['leather'] or None); put(st,'LeatherAmount',0 if s['leather']==0 else None)
    for k,v in s.get('race',{}).items(): put(r,k,v)
    if s['bio']:
        w=X(r,'wildBiomes')
        for b,c in s['bio'].items():
            e=X(w,b); e.text=str(c)
            if b==MF: e.set('MayRequire',MFID)
    put(x,'tools',[]); t=x.find('tools'); [t.append(q) for q in s['tools']]
    if 'snd' in s:
        ad=r.find('lifeStageAges')[-1]; a4=SND[s['snd']].split()
        for k,v in zip(('soundWounded','soundDeath','soundCall','soundAngry'),a4): put(ad,k,None if v=='.' else f"Pawn_{s['snd']}_{v}")
    put(x,'comps',None); cs=[]
    if s['base']=='Cow': cs+=[c for c in V['ThingDef','Cow'].find('comps') if c.get('Class')=='CompProperties_Milkable']
    if 'egg' in s:
        e=ET.Element('li',Class='CompProperties_EggLayer')
        for k,v in (('eggUnfertilizedDef',f"WW_Egg_{s['n']}_Unfertilized"),('eggFertilizedDef',f"WW_Egg_{s['n']}_Fertilized"),('eggFertilizationCountMax',1),('eggLayIntervalDays',s['egg']),('eggProgressUnfertilizedMax',.5),('eggCountRange',1)): X(e,k).text=str(v)
        cs.append(e)
    if 'feather' in s:
        e=ET.Element('li',Class='CompProperties_Shearable'); [setattr(X(e,k),'text',str(v)) for k,v in (('woolDef',s['feather']),('shearIntervalDays',60),('woolAmount',3))]; cs.append(e)
    if cs: c=X(x,'comps'); [c.append(q) for q in cs]
    pr=s.get('prod') or (s.get('feather') and (s['feather'],3))
    if pr: put(x,'butcherProducts',{pr[0]:pr[1]})
    put(x,'tradeTags',None if s['rare'] else ['AnimalExotic'] if s['g']=='XXXX' or s['n']=='Hippogriff' else ['AnimalUncommon'])
    if s.get('sea'): m=X(x,'modExtensions'); X(m,'li',Class='WizardingWorld.SeaAnimal')
    return x
def kind(s):
    b=V['PawnKindDef',s['base']]; x=ET.Element('PawnKindDef',ParentName='AnimalKindBase'); n='WW_Animal_'+s['n']
    for k,v in (('defName',n),('label',s['ko']),('labelPlural',s['ko']),('race',n),('combatPower',s['cp']),('ecoSystemWeight',b.findtext('ecoSystemWeight') or '0.5')): X(x,k).text=str(v)
    if s.get('group'): X(x,'wildGroupSize').text=s['group']
    if s.get('noarr'): X(x,'canArriveManhunter').text='false'
    old=b.findall('./lifeStages/li'); av=float(old[-1].findtext('bodyGraphicData/drawSize')); ls=X(x,'lifeStages')
    ds=V['PawnKindDef',s['des']] if 'des' in s else b; dt=ds.findtext('./lifeStages/li/dessicatedBodyGraphicData/texPath')
    for i,o in enumerate(old):
        li=X(ls,'li'); z=R(float(o.findtext('bodyGraphicData/drawSize'))/av*s['draw']); g=X(li,'bodyGraphicData'); X(g,'texPath').text=s.get('tex') or f"WW/Animal/{s['n']}/{s['n']}"; X(g,'drawSize').text=f'{z:g}'
        sh=o.find('bodyGraphicData/shadowData')
        if sh is not None: g.append(copy.deepcopy(sh))
        if dt: d=X(li,'dessicatedBodyGraphicData'); X(d,'texPath').text=dt; X(d,'drawSize').text=f'{z:g}'
        if 'horn' in s and i==len(old)-1: h=X(li,'butcherBodyPart'); [setattr(X(h,k),'text',v) for k,v in (('bodyPartGroup','HornAttackTool'),('thing',s['horn']),('allowFemale','true'))]
    return x
ITEMS=[('WW_Core_PhoenixFeather','불사조 깃털','따뜻한 기운이 도는 붉은 꼬리 깃털. 지팡이 심으로 쓴다.',250,.02,50,'Feather_Phoenix'),('WW_Core_ThunderbirdFeather','천둥새 깃털','만지면 따끔거리는 큰 꼬리 깃털. 지팡이 심으로 쓴다.',180,.03,50,'Feather_Thunderbird'),
('WW_UnicornHorn','유니콘 뿔','나선 무늬가 있는 은백색 뿔. 마법약 재료로 비싸게 팔린다.',500,1.5,10,'Horn_Unicorn'),('WW_ErumpentHorn','에럼펀트 뿔','안에 폭발성 액체가 든 큰 뿔. 조심해서 다뤄야 한다.',400,4,10,'Horn_Erumpent'),
('WW_StreelerVenom','달팽이 독','스트릴러에게서 짜낸 독액.',12,.05,75,'Vial_Streeler'),('WW_SalamanderBlood','살라맨더 피','살라맨더의 붉은 피. 치료 재료로 쓴다.',12,.05,75,'Vial_Salamander')]
def item(n,ko,ds,mv,ms,stk,tex):
    x=ET.Element('ThingDef',ParentName='ResourceBase')
    for k,v in (('defName',n),('label',ko),('description',ds)): X(x,k).text=v
    put(x,'graphicData',dict(texPath='WW/Item/'+tex,graphicClass='Graphic_Single',drawSize=.85)); put(x,'statBases',dict(MarketValue=mv,Mass=ms,MaxHitPoints=60,Flammability=.4,DeteriorationRate=1)); put(x,'thingCategories',['ResourcesRaw']); X(x,'stackLimit').text=str(stk)
    return x
def fur(): return ET.fromstring('<ThingDef ParentName="WoolBase"><defName>WW_PuffskeinFur</defName><label>퍼프스킨 털</label><description>퍼프스킨의 부드러운 털. 옷감으로 쓴다.</description><statBases><MarketValue>3</MarketValue><StuffPower_Insulation_Cold>26</StuffPower_Insulation_Cold><StuffPower_Insulation_Heat>10</StuffPower_Insulation_Heat></statBases><stuffProps><color>(214,186,140)</color><commonality>0.05</commonality></stuffProps><graphicData><color>(214,186,140)</color></graphicData></ThingDef>')
def egg(s,f):
    x=ET.Element('ThingDef',ParentName='EggFertBase' if f else 'EggUnfertBase'); t='유정란' if f else '무정란'
    for k,v in (('defName',f"WW_Egg_{s['n']}_{'Fertilized' if f else 'Unfertilized'}"),('label',f"{s['ko']} 알({t})"),('description',f"{s['ko']}의 {t}."+(' 따뜻하게 두면 새끼가 나온다.' if f else ' 익혀 먹는 편이 낫다.'))): X(x,k).text=v
    put(x,'statBases',dict(MarketValue=max(9,round(s['mv']*.08)))); 
    if f: h=X(X(x,'comps'),'li',Class='CompProperties_Hatcher'); X(h,'hatcherDaystoHatch').text='6'; X(h,'hatcherPawn').text='WW_Animal_'+s['n']
    return x
SNAIL='''<BodyDef><defName>WW_Body_Snail</defName><label>달팽이</label><corePart><def>TurtleShell</def><height>Middle</height><depth>Outside</depth><parts>'''+''.join(f'<li><def>{d}</def>{f"<customLabel>{l}</customLabel>" if l else ""}<coverage>{c}</coverage><depth>Inside</depth></li>' for d,l,c in (('Stomach','',.04),('Heart','',.03),('Lung','',.025),('Kidney','왼쪽 신장',.03),('Kidney','오른쪽 신장',.03),('Liver','',.05)))+'''<li><def>SnakeHead</def><coverage>0.15</coverage><height>Top</height><groups><li>HeadAttackTool</li></groups><parts><li><def>Brain</def><coverage>0.6</coverage><depth>Inside</depth></li><li><def>Eye</def><customLabel>왼쪽 눈</customLabel><coverage>0.05</coverage></li><li><def>Eye</def><customLabel>오른쪽 눈</customLabel><coverage>0.05</coverage></li><li><def>SnakeMouth</def><coverage>0.1</coverage><groups><li>Mouth</li></groups></li></parts></li></parts></corePart></BodyDef>'''
def incident():
    x=ET.fromstring('<IncidentDef><defName>WW_RareBeastPasses</defName><label>위험한 마법 생물 방문</label><category>Misc</category><targetTags><li>Map_PlayerHome</li></targetTags><workerClass>WizardingWorld.IncidentWorker_RareBeast</workerClass><baseChance>0.7</baseChance><minRefireDays>13</minRefireDays><modExtensions><li Class="WizardingWorld.RareBeasts"><groups /></li></modExtensions></IncidentDef>'); g=x.find('.//groups')
    for e in BEAST.values(): li=X(g,'li'); put(li,'kinds',e['kinds']); X(li,'weight').text=str(e['w']); X(li,'count').text=e['cnt']
    return x
def icons():
    M,limb,el,poly,P,E=C.M,C.limb,C.el,C.poly,C.P,C.E
    fe=lambda c,c2:M(limb([(14,54),(26,38),(42,22),(52,10)],9,5),c,'',2.4,False)+M('M18 47Q14 28 34 16Q46 8 55 8Q55 20 46 32Q36 46 20 48Z',c,P('M16 52L50 13','none',c2,2.2),2.4,False)
    hn=lambda c,w,c2,n:M(f'M{32-w} 52Q{32-w*.7} 26 48 8Q46 34 {32+w} 54Q32 60 {32-w} 52Z',c,''.join(P(f'M{32-w+i*3} {46-i*9}L{34+w-i*1.5} {50-i*9}','none',c2,2) for i in range(n)),2.6,False)
    vi=lambda c:M('M26 10H38V22Q50 28 50 42Q50 56 32 56Q14 56 14 42Q14 28 26 22Z','#aeb8b0',P('M15 40Q32 35 49 40Q50 55 32 55Q14 55 15 40Z',c)+E(24,34,3,6,'#d5dcd4'),2.6,False)+M(poly((25,6),(39,6),(38,14),(26,14)),'#7a5a3a','',2.2,False)
    return [('WW/Item/'+n,64,64,g) for n,g in (('Feather_Phoenix',fe('#b8452c','#d9a441')),('Feather_Thunderbird',fe('#6d7f94','#d8c070')),('Horn_Unicorn',hn('#dcd8ca',7,'#a9a48f',4)),('Horn_Erumpent',hn('#8f8a80',12,'#6b665c',2)),('Vial_Streeler',vi('#7f9a3f')),('Vial_Salamander',vi('#a3352a')))]
MFID=ET.parse(os.path.join(W.ROOT,'MagicForest/About/About.xml')).findtext('packageId')
for s in L: s.setdefault('rare',False)
BIONAME=lambda s:'바다가 있는 지도의 얕은 바다' if s.get('sea') else ', '.join(f'{BIO[b]} {c:g}' for b,c in s['bio'].items())
def doc():
    z=lambda s:'/'.join(f'{x*100:g}' for x in s['arm']) if s['arm'] else '없음'
    f=lambda x:f'{x:g}'
    def atk(s):
        o=[];sn=set()
        for t in s['tools']:
            n=re.sub('^(왼쪽|오른쪽) ','',t.findtext('label'))
            if n=='머리' or n in sn: continue
            sn.add(n); o.append(f"{n} {float(t.findtext('power')):g}{'(독)' if 'ToxicBite' in [c.text for c in t.find('capacities')] else ''}")
        return ', '.join(o)
    H='| 생물 | 기준 | 전투력 | 몸집 | 체력 | 속도 | 방어(날/둔/열, %) | 공격 피해 | 야생성 |\n|---|---|---|---|---|---|---|---|---|\n'
    row=lambda s:f"| {s['ko']} | {s['ref']} | {s['cp']} | {f(s['bs'])} | {f(s['hp'])} | {f(s['sp'])} | {z(s)} | {atk(s)} | {s['wild']*100:g}% |"
    tbl=lambda q:H+'\n'.join(row(s) for s in L if q(s))
    TRN={'None':'불가','Intermediate':'호위, 공격','Advanced':'호위, 공격, 구조, 운반'}
    spc=lambda s:'불가(지능은 높음)' if s.get('untrain') else TRN[s['tr']]
    tot=sum(e['w'] for e in BEAST.values())
    M={'__XX__':tbl(lambda s:s['g']=='XX'),'__XXX__':tbl(lambda s:s['g']=='XXX'),'__XXXX__':tbl(lambda s:s['g']=='XXXX'),'__X5__':tbl(lambda s:s['rare']),
    '__TR__':'| 생물 | 훈련 | 출현 지역과 비중 |\n|---|---|---|\n'+'\n'.join(f"| {s['ko']} | {spc(s)} | {BIONAME(s)} |" for s in L if not s['rare']),
    '__EV__':'| 생물 | 선택 확률 | 마릿수 |\n|---|---|---|\n'+'\n'.join(f"| {'용(10품종 중 하나)' if k=='Dragon' else next(s['ko'] for s in L if s['n']==k)} | {e['w']/tot*100:.0f}% | {e['cnt'].replace('1~1','1')} |" for k,e in sorted(BEAST.items(),key=lambda q:-max(s['cp'] for s in L if 'WW_Animal_'+s['n'] in q[1]['kinds'])))}
    t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'animals_doc.md'),encoding='utf-8').read()
    for a_,b_ in M.items(): t=t.replace(a_,b_)
    open(os.path.join(W.ROOT,'docs/사용/11_생물.md'),'w',encoding='utf-8').write(t)
if __name__=='__main__':
    doc()
    root=ET.Element('Defs'); root.append(ET.fromstring(SNAIL)); [root.append(item(*i)) for i in ITEMS]; root.append(fur())
    for s in L:
        if 'egg' in s: root.append(egg(s,0)); root.append(egg(s,1))
        root.append(thing(s)); root.append(kind(s))
    root.append(incident()); ET.indent(root)
    open(DEFS+'/WW_Animals.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="utf-8"?>\n<!-- tools/build_animals.py 가 만든다. 직접 고치지 않는다 -->\n'+ET.tostring(root,encoding='unicode')+'\n')
    print(len(L),'종',W.render(icons(),W.TEX))
