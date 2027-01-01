"""확인용 시트. 사용: python3 ww_sheets.py <바닐라 PNG 폴더들이 있는 dec 폴더>. 바닐라 그림은 대조용으로만 읽고 모드에는 넣지 않는다."""
import base64,os,re,sys
from concurrent.futures import ThreadPoolExecutor
import ww_art as W, creature_art as C, build_wizard as BW, build_forest as F
D=sys.argv[1]; OUT=os.path.join(BW.ROOT,'시안'); TEX=BW.TEX; BG='#8f8a72'; V=W.VIEW
_c={}
def uri(p):
    if p not in _c: _c[p]='data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
    return _c[p]
def img(p,x,y,w,h=None,ex=''): return f'<image href="{uri(p)}" x="{x}" y="{y}" width="{w}" height="{h or w}" preserveAspectRatio="none" {ex}/>'
def van(n,x,y,w,h=None,ex=''):
    for b in ('b2','b3','b4','b5'):
        p=f'{D}/{b}/van/{n}.png'
        if os.path.exists(p): return img(p,x,y,w,h,ex)
    raise SystemExit('없음 '+n)
our=lambda n,x,y,w,h=None,ex='':img(f'{TEX}/WW/{n}.png',x,y,w,h,ex)
T=lambda x,y,s,z=13,b=0,a='start',c='#1d1a15':f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{700 if b else 400}" text-anchor="{a}" fill="{c}" font-family="Apple SD Gothic Neo,sans-serif">{s}</text>'
def save(n,w,h,s): F.shoot(BW.svg(w,h,f'<rect width="100%" height="100%" fill="{BG}"/>'+s),w,h,f'{OUT}/{n}.png'); return n
SKIN='<filter id="sk"><feColorMatrix values=".90 0 0 0 0 0 .70 0 0 0 0 0 .54 0 0 0 0 0 1 0"/></filter>'; HAIR='#4a3626'
def pawn(app,v='S',x=0,y=0,body='Male',k=1,beard=False):
    """바닐라 몸과 머리 위에 우리 옷을 게임과 같은 순서로 겹친다. 층 순서: 속옷, 중간, 겉옷, 허리."""
    q=V[v]; s=van(f'Naked_{body}_{q}',0,0,128,ex='filter="url(#sk)"'); hx=4 if v=='E' else 0; hy=-29
    s+=''.join(our(f'Apparel/{a}_{body}_{q}',0,0,128) for a in app if a not in W.HATS); s+=van(f'Male_Average_Normal_{q}',hx,hy,128,ex='filter="url(#sk)"')
    hat=[a for a in app if a in W.HATS]
    if not hat: s+=C.M(f'M{41+hx} {58+hy}Q{40+hx} {36+hy} {64+hx} {36+hy}Q{88+hx} {36+hy} {87+hx} {58+hy}Q{80+hx} {48+hy} {64+hx} {49+hy}Q{48+hx} {48+hy} {41+hx} {58+hy}Z' if v!='N' else C.el(64+hx,62+hy,24,25),HAIR,sh=False)
    s+=''.join(our(f'Apparel/{a}_{q}',hx,hy,128) for a in hat)
    return f'<g transform="translate({x} {y}) scale({k})">{s}</g>'
XML=open(BW.MOD+'/Defs/WW_Buildings.xml',encoding='utf-8').read()+open(BW.MOD+'/Defs/WW_Floors.xml',encoding='utf-8').read()+open(BW.MOD+'/Defs/WW_Apparel.xml',encoding='utf-8').read()
KO=dict(re.findall(r'<defName>WW_(\S+?)</defName>\s*<label>(.*?)</label>',XML)) or {}
for b in re.split(r'<(?:ThingDef|TerrainDef) ParentName',XML)[1:]:
    n=re.search(r'<defName>WW_(.*?)</defName>',b); l=re.search(r'<label>(.*?)</label>',b); KO[n[1]]=l[1]
# ------------------------------------------------------------- 1. 건축과 가구
def sheet_build():
    s=T(20,34,'건축과 가구 에셋 (문서 3장 전체)',22,1); y=60; s+=T(20,y,'벽 10종: 이어 붙인 모습',15,1); y+=12
    for i,n in enumerate(W.WALLS):
        x=20+i%5*312; yy=y+i//5*170; cells=[(a,b) for a in range(4) for b in range(2) if b==0 or a in(0,3)]; q=''
        for a,b in cells:
            m=(1 if (a,b-1) in cells else 0)|(2 if (a+1,b) in cells else 0)|(4 if (a,b+1) in cells else 0)|(8 if (a-1,b) in cells else 0); q+=f'<svg x="{a*64}" y="{b*64}" width="64.3" height="64.3" viewBox="10 10 60 60">{W.wall_cell(n,m)}</svg>'
        s+=f'<g transform="translate({x} {yy})">{q}</g>'+T(x,yy+146,KO['Wall_'+n])
    y+=360; s+=T(20,y,'문 6종, 바닥 6종',15,1); y+=12
    for i,k in enumerate(W.DOORS): s+=our(f'Door/{k}_Icon',20+i*112,y,96)+T(20+i*112,y+100,KO['Door_'+k],12)
    for i,k in enumerate(W.FLOORS):
        x=700+i*146; s+=f'<svg x="{x}" y="{y}" width="128" height="128" viewBox="0 0 128 128">{img(f"{TEX}/WW/Terrain/{k}.png",0,0,1024)}'+(f'<rect width="128" height="128" fill="#7e3530" style="mix-blend-mode:multiply"/>' if k=='HouseCarpet' else '<rect width="128" height="128" fill="#969288" style="mix-blend-mode:multiply"/>' if k=='WornFlag' else '')+'</svg>'+T(x,y+146,KO.get('Floor_'+k,'기숙사 양탄자 (4색)'),12)
    y+=180; s+=T(20,y,'가구, 작업대, 시설 44종: 남쪽을 본 모습과 동쪽을 본 모습',15,1); y+=6; x=20; row=0
    for n,(w,d,f,rot) in W.B.items():
        k=.8; q=BW.pad(n); g='';ww=0
        for v in ('SE' if rot else 'S'):
            a,b=W.dims(v,w,d); g+=our(f'Building/{n}'+('_'+V[v] if rot else ''),x+ww,y,(a+2*q)*k,(b+2*q)*k); ww+=(a+2*q)*k; hh=(b+2*q)*k; row_=hh
        ww=max(ww,104); H_=max((W.dims(v,w,d)[1]+2*q)*k for v in ('SE' if rot else 'S'))
        if x+ww>1580: g='';x=20;y+=row+22;row=0;w0=0
        if not g:
            for v in ('SE' if rot else 'S'): a,b=W.dims(v,w,d); g+=our(f'Building/{n}'+('_'+V[v] if rot else ''),x+w0,y,(a+2*q)*k,(b+2*q)*k); w0+=(a+2*q)*k
        s+=g+T(x+10,y+H_+4,KO[n],12); x+=ww+6; row=max(row,H_)
    return save('위저딩월드_건축_가구',1600,int(y+row+30),s)
# ------------------------------------------------------------- 2. 의복과 인물
def sheet_cloth():
    s=SKIN+T(20,34,'의복 에셋 (문서 4장 전체, 바닐라 몸과 머리에 입힌 모습)',22,1); L=[a for a in list(W.W)+list(W.HATS)]
    for i,n in enumerate(L):
        x=20+i%5*316; y=52+i//5*138; s+=''.join(pawn([n] if n not in W.HATS else [n,'DruidTunic' if n=='FeatherHood' else 'SchoolRobe_Gryffindor'],v,x+j*82-12,y+20,k=.8) for j,v in enumerate('SEN'))+T(x+236,y+60,'')+T(x+4,y+130,KO['Apparel_'+n],12)+our(f'Apparel/{n}',x+244,y+42,54)
    y=52+(len(L)+4)//5*138+26; s+=T(20,y,'체형 5종: 학생 로브, 이끼 망토',15,1)
    for i,b in enumerate(W.TYPES): s+=pawn(['SchoolRobe_Ravenclaw','HouseScarf_Ravenclaw'],'S',20+i*120,y+30,b)+pawn(['DruidTunic','MossCloak'],'S',700+i*120,y+30,b)
    return save('위저딩월드_의복',1600,y+170,s)
PEOPLE=[('허름한 마법사',['DruidTunic','MossCloak','PointedHat']),('견습생',['SchoolUniform','SchoolRobe_Gryffindor','HouseScarf_Gryffindor']),('약초꾼',['DruidTunic','FeatherHood','BoneBelt'])]
def sheet_people():
    s=SKIN+T(20,34,'인물 3종과 종족 4종',22,1)
    for i,(n,a) in enumerate(PEOPLE): s+=''.join(pawn(a,v,20+i*420+j*132,70,k=1.05) for j,v in enumerate('SEN'))+T(30+i*420,212,n,15,1)
    s+=T(20,252,'종족: 위는 옷을 입은 모습, 아래는 맨몸 (크기 비율은 문서 1장의 몸집을 줄여 반영)',14)
    x=20
    for n,(k,z,_,_) in C.RACES.items():
        zz=z*.95; ww=128*zz
        for j,v in enumerate('SEN'):
            for r_,cl in enumerate((True,False)): s+=f'<g transform="translate({x+j*ww*.72:.0f} {270+r_*260+ (245-ww):.0f}) scale({zz})">{C.race(n,v,cl)}</g>'
        s+=T(x+10,800,k,15,1); x+=ww*.72*3+30
    return save('위저딩월드_인물_종족',1320,820,s)
# ------------------------------------------------------------- 3. 생물
def sheet_beasts():
    s=T(20,34,'신비한 동물 81종 (개정판 수록 종, 각각 남·동·북 방향)',22,1); cw=316; ch=150
    for i,(n,k,z,d,f) in enumerate(C.L):
        x=20+i%5*cw; y=50+i//5*ch; nm='Dragon/HungarianHorntail' if n=='Dragon' else f'{n}/{n}'
        s+=''.join(our(f'Animal/{nm}_{V[v]}',x+j*98,y,104) for j,v in enumerate('SEN'))+T(x+4,y+120,f'{i+1}. {k}',14,1)+T(x+4,y+136,d,11)
    y=50+17*ch+20; s+=T(20,y,'16번 용의 10개 품종',16,1)
    for i,(n,(k,f)) in enumerate(C.DR.items()): x=20+i%5*cw; yy=y+8+i//5*132; s+=''.join(our(f'Animal/Dragon/{n}_{V[v]}',x+j*98,yy,104) for j,v in enumerate('SEN'))+T(x+4,yy+120,k,13)
    return save('위저딩월드_생물_81종',1600,y+285,s)
# ------------------------------------------------------------- 4. 바닐라 대조
def sheet_compare():
    s=SKIN+T(20,34,'같은 종류끼리 바닐라와 대조 (위: 바닐라 원본, 아래: 새 에셋)',22,1); wc='filter="url(#wd)"'
    s+='<filter id="wd"><feColorMatrix values=".52 0 0 0 0 0 .39 0 0 0 0 0 .27 0 0 0 0 0 1 0"/></filter>'
    R=[('침대',('Bed_south',wc),'Building/Bed_FourPoster_south',(96,96),(96,115)),('의자',('DiningChair_south',wc),'Building/Chair_HighBack_south',(70,70),(110,110)),('안락의자',('Armchair_south',''),'Building/Chair_Chintz_south',(130,130),(92,92)),('책장',('Bookcase_south',wc),'Building/Shelf_Chained_south',(150,100),(150,100)),('재봉대',('TableTailorHand_south',wc),'Building/Bench_Robes_south',(186,80),(212,106)),('문',('DoorSimple_Mover',wc),'Door/OakIron',(80,80),(80,80)),('나무 바닥',('WoodFloor',wc),'Terrain/Parquet',None,None),('돌 바닥',('Flagstone',''),'Terrain/WornFlag',None,None)]
    x=20
    for n,(v,ex),o,a,b in R:
        if a: W_=max(a[0],b[0]); s+=van(v,x+(W_-a[0])/2,70+(130-a[1])/2,*a,ex=ex)+our(o,x+(W_-b[0])/2,220+(130-b[1])/2,*b)
        else:
            W_=128
            for yy,p in ((70,van(v,0,0,1024,ex=ex)),(220,our(o,0,0,1024))): s+=f'<svg x="{x}" y="{yy}" width="128" height="128" viewBox="0 0 128 128">{p}</svg>'
        s+=T(x,372,n,13,1); x+=W_+34
    y=400; s+=T(20,y,'옷',15,1)
    for i,(n,v,o) in enumerate((('겉옷: 더스터, 학생 로브','Duster','SchoolRobe_Slytherin'),('겉옷: 파카, 두꺼운 가죽 재킷','Parka','HideJacket'),('속옷: 티셔츠, 드루이드 덧옷','ShirtBasic','DruidTunic'))):
        for j,d in enumerate('SEN'):
            q=V[d]; b=lambda yy,c:van(f'Naked_Male_{q}',20+i*430+j*130,yy,128,ex='filter="url(#sk)"')+c; s+=b(y+10,van(f'{v}_Male_{q}',20+i*430+j*130,y+10,128,ex=wc if v!='ShirtBasic' else ''))+b(y+130,our(f'Apparel/{o}_Male_{q}',20+i*430+j*130,y+130,128))
        s+=T(30+i*430,y+268,n,13,1)
    y+=300; s+=T(20,y,'동물',15,1)
    for i,(n,v,o) in enumerate((('곰 / 에럼펀트','Bear','Erumpent'),('말 / 유니콘','Horse1','Unicorn'),('닭 / 디리콜','Chicken','Diricawl'),('코브라 / 바실리스크','Cobra','Basilisk'),('고양이 / 니즐','Cat','Kneazle'),('거북 / 불게','Tortoise','FireCrab'))):
        for j,d in enumerate('SE'): s+=van(f'{v}_{V[d]}',20+i*262+j*122,y+10,122)+our(f'Animal/{o}/{o}_{V[d]}',20+i*262+j*122,y+136,122)
        s+=T(26+i*262,y+276,n,13,1)
    return save('위저딩월드_바닐라대조',1600,y+295,s)
# ------------------------------------------------------------- 5. 방 예상 화면
def room(ox,oy,w,h,wall,floor,things,door,tint='',people=(),wt=''):
    U=64; g=f'<svg x="{ox}" y="{oy}" width="{w*U}" height="{h*U}" viewBox="0 0 {w*U} {h*U}">{img(f"{TEX}/WW/Terrain/{floor}.png",0,0,1024)}'+(f'<rect width="100%" height="100%" fill="{tint}" style="mix-blend-mode:multiply"/>' if tint else '')
    ds={door:1}; cells={(a,b) for a in range(w) for b in range(h) if a in(0,w-1) or b in(0,h-1)}
    wl=''
    for a,b in cells-set(ds): m=sum(k for k,c in ((1,(a,b-1)),(2,(a+1,b)),(4,(a,b+1)),(8,(a-1,b))) if c in cells); wl+=f'<svg x="{a*U-.2}" y="{b*U-.2}" width="{U+.4}" height="{U+.4}" viewBox="10 10 60 60">{W.wall_cell(wall,m)}</svg>'
    g+=f'<g {"filter=%surl(#%s)%s"%(chr(34),wt,chr(34)) if wt else ""}>{wl}</g>'; a,b=door; g+=our('Door/'+things['door']+'_Icon',a*U,b*U,U)
    I=[]
    for n,x,y,v in things['at']:
        ww,d,f,rot=W.B[n]; A,B_=W.dims(v,ww,d); q=BW.pad(n); I.append((y*U+B_,our(f'Building/{n}'+('_'+V[v] if rot else ''),x*U-q,y*U-q,A+2*q,B_+2*q)))
    for n,rug,x,y,rw,rh in things.get('rug',()): g+=f'<svg x="{x*U}" y="{y*U}" width="{rw*U}" height="{rh*U}">{img(f"{TEX}/WW/Terrain/{n}.png",0,0,1024)}<rect width="100%" height="100%" fill="{rug}" style="mix-blend-mode:multiply"/></svg>'
    for ap,x,y,v in people:
        if isinstance(ap,str): z=C.RACES[ap][1]*.75; I.append(((y+1)*U,f'<g transform="translate({(x+.5)*U-64*z} {(y+1)*U-104*z}) scale({z})">{C.race(ap,v)}</g>'))
        else: I.append(((y+1)*U,pawn(ap,v,(x+.5)*U-48,(y+.5)*U-56,k=.75)))
    for n,x,y,z,v in things.get('beast',()): I.append(((y+1)*U,our(f'Animal/{n}/{n}_{V[v]}',(x+.5)*U-U*z/2,(y+1)*U-U*z*.85,U*z)))
    g+=''.join(s for _,s in sorted(I,key=lambda t:t[0])); return g+'</svg>'
def rooms():
    s=SKIN+'<filter id="st"><feColorMatrix values=".60 0 0 0 0 0 .58 0 0 0 0 0 .54 0 0 0 0 0 1 0"/></filter>'
    s+=T(20,30,'원시: 떠돌이 마법사의 움막',17,1)+room(20,42,9,8,'RuneLog','Rush',{'door':'Hide','at':[('Bed_Fern',1,1,'S'),('Shelf_Scroll',2.2,1,'S'),('Store_Wicker',4.3,1,'S'),('Bench_OpenCauldron',7,1.2,'S'),('Study_RuneSlab',5.6,1,'S'),('Table_Log',3,3.2,'S'),('Chair_Stump',2,3.8,'S'),('Chair_Stump',6.1,3.8,'S'),('Bench_WandSpot',7,5.8,'S'),('Light_JarFlame',1,5.9,'S'),('Decor_Charm',1,4,'S')],'beast':[('Kneazle',2.4,5.7,1.3,'E')]},(4,7),people=[(PEOPLE[0][1],5,5.4,'S'),(PEOPLE[2][1],7,2.8,'S')])
    s+=T(620,30,'중세 및 마법학교: 교실과 연구실',17,1)+room(620,42,15,8,'Castle','WornFlag',{'door':'OakIron','rug':[('HouseCarpet','#7e3530',5,3,5,4)],'at':[('Heat_Fireplace',6,1,'S'),('Shelf_Chained',1,1,'S'),('Shelf_Chained',3.2,1,'S'),('Decor_Armour',5,1.2,'S'),('Decor_Armour',9,1.2,'S'),('Clock_Longcase',10,1.2,'S'),('Study_Archive',11,1.3,'S'),('Bench_Potions',1,6,'S'),('Bench_Wandmaker',11,6,'S'),('Study_SpellDesk',1,3,'S'),('School_Lectern',7,3.4,'S'),('Chair_HighBack',5.4,5.4,'N'),('Chair_HighBack',8.6,5.4,'N'),('Light_FloatingCandle',5,3,'S'),('Light_FloatingCandle',9,3,'S'),('Column_Ribbed',10.2,4.6,'S')],'beast':[('Phoenix',12.4,4.6,1.2,'S')]},(7,7),tint='#969288',wt='st',people=[(['SchoolRobe_Gryffindor','PointedHat'],7,2.4,'S'),(['SchoolUniform','SchoolRobe_Ravenclaw','HouseScarf_Ravenclaw'],5.4,4.8,'N'),(['SchoolUniform','SchoolRobe_Slytherin','HouseScarf_Slytherin'],8.6,4.8,'N'),('Goblin',12,5,'S')])
    y=590; s+=T(20,y,'현대: 머글 물건을 들인 집',17,1)+room(20,y+12,12,8,'Brick','Parquet',{'door':'Muggle','at':[('Bed_Brass',1,1,'S'),('Decor_Photo',2.2,1,'S'),('Travel_Floo',4,1,'S'),('Clock_Family',6.3,1,'S'),('Bench_MuggleArtefact',8,1.2,'S'),('Chair_Chintz',4,3.6,'E'),('Joy_Wireless',6,3.6,'S'),('Light_Shade',3,3.4,'S'),('Store_Trunk',1,5.8,'S'),('Bed_Healer',10,4,'S'),('Light_Shade',9,5.6,'S')],'beast':[('Puffskein',5.2,5.4,.8,'S'),('Crup',7.2,5.6,1.2,'E')]},(5,7),people=[(['KnitJumper'],4,3.4,'E'),(['MinistrySuit'],8.4,3.6,'S'),('HouseElf',3,5.2,'S')])
    s+=T(810,y,'기숙사 식탁과 결투 연단',17,1)+room(810,y+12,12,8,'Panelled','Chequer',{'door':'Password','at':[('Table_House',1.3,2,'S'),('Chair_HighBack',2,1,'S'),('Chair_HighBack',4,1,'S'),('Light_FloatingCandle',6.5,1.2,'S'),('Bed_FourPoster',10,1,'S'),('Bed_FourPoster',8.7,1,'S'),('School_DuelStage',2,4.6,'S'),('Joy_WizardChess',7.2,2.6,'S'),('Decor_Armour',1,4.4,'S')]},(9,7),people=[(['Robe3'],7.6,3.5,'S'),(['AurorCoat'],2.4,3.6,'S'),('Centaur',9.8,4.6,'S')])
    return save('위저딩월드_예상화면',1600,y+540,s)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex:
        for f in [ex.submit(g) for g in (sheet_build,sheet_cloth,sheet_people,sheet_beasts,sheet_compare,rooms)]: print(f.result())
