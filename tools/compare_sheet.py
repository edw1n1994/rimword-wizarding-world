"""바닐라 원본과 현재 에셋을 전 종류 나란히 놓은 비교표. 사용: compare_sheet.py <출력 PNG> <바닐라 PNG 폴더>..."""
import base64,os,subprocess,sys,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../시안')]; import hut_art as H, build_forest as B
OUT,DIRS=os.path.abspath(sys.argv[1]),sys.argv[2:]
def van(n): return next(p for p in (f'{d}/{n}.png' for d in DIRS) if os.path.exists(p))
def uri(p): return 'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
WOOD='#85613f'; CLOTH='#6b7450'; SKIN='#e0bb95'; STONE='#6b6764'
def pic(p,w=116,h=None,tint=None,pos=''):
    u=uri(p); h=h or w; m=f'background-color:{tint};background-blend-mode:multiply;-webkit-mask:url({u}) center/contain no-repeat;' if tint else ''
    return f'<div style="{pos}width:{w}px;height:{h}px;background-image:url({u});background-position:center;background-size:contain;background-repeat:no-repeat;{m}"></div>'
def ground(p): return f'<div style="width:372px;height:150px;background:url({uri(p)}) 0 0/700px"></div>'
def svg(g,w,h,k=1.15,vb=None): return f'<svg width="{w*64*k:.0f}" height="{h*64*k:.0f}" viewBox="{vb or f"0 -8 {w*64} {h*64+8}"}">{g}</svg>'
def pl(n,s=116): return ''.join(pic(f'{B.TEX}/Things/Plant/{n}/{n}{v}.png',s) for v in 'ABC')
def nat(n,w,h): return ''.join(pic(f'{B.TEX}/Things/Natural/{n}/{n}{v}.png',w,h) for v in 'ABC')
V=lambda *a,s=116,t=None:''.join(pic(van(n),s,tint=t) for n in a)
def colonist(f): return '<div style="position:relative;width:116px;height:150px">'+pic(van(f'Naked_Male_{f}'),116,tint=SKIN,pos='position:absolute;top:34px;')+pic(van(f'Duster_Male_{f}'),116,tint=CLOTH,pos='position:absolute;top:34px;')+pic(van(f'Male_Average_Normal_{f}'),116,tint=SKIN,pos='position:absolute;top:8px;')+'</div>'
pw=lambda k,f:svg(H.pawn(k,f),2,2.5,.95,'0 0 128 160')
S=[('나무',[('참나무',V('TreeOakA','TreeOakB'),'달그늘나무',pl('Moonshade')),('자작나무',V('TreeBirchA'),'은껍질나무',pl('Silverbark')),('소나무, 사이프러스',V('TreePineA','TreeCypressA'),'뿌리걸음나무',pl('Stiltroot')),('버드나무, 티크(고목은 짝 없음)',V('TreeWillowA','TreeTeakA'),'속빈 고목',pl('HollowElder'))]),
('작은 식물',[('풀',V('GrassA','GrassB'),'안개풀',pl('MistGrass')),('덤불',V('BushA','BushB'),'은고사리',pl('SilverFern')),('가시덤불',V('BramblesA','BramblesB'),'엉킴가시',pl('Thornbush')),('이끼',V('MossA','MossB'),'이끼더미',pl('MossHump')),('발광버섯',V('GlowstoolA','GlowstoolB'),'푸른갓버섯',pl('Glowcap')),('장미',V('RoseA'),'별초롱꽃',pl('Starbell'))]),
('지형',[(a,ground(van(v)),b,ground(f'{B.TEX}/Terrain/Surfaces/WW_{o}.png')) for a,v,b,o in (('일반 흙','Soil','낙엽 덮인 흙','LeafLitter'),('비옥한 흙','SoilRich','깊은 부엽토','ForestMould'),('이끼땅','Mossy','짙은 이끼땅','DeepMoss'),('진흙','Mud','검은 진흙','BlackMire'))]),
('자연물',[('바위(석재색 적용)',V('RockLowA','RockLowB','RockLowC',t=STONE),'이끼바위',nat('MossyBoulder',116,116)),('목재',V('WoodLog_a','WoodLog_b','WoodLog_c'),'쓰러진 이끼통나무',nat('MossyLog',122,41)),('짝 없음','<span class="no">비슷한 바닐라 에셋 없음</span>','뒤틀린 뿌리',nat('TwistedRoot',120,60))]),
('오두막 시안',[('침대(목재색 적용)',pic(van('Bed_south'),150,tint=WOOD),'고사리 잠자리',svg(H.fern_bed(),1,2)),('선반(목재색 적용)',pic(van('Shelf_south'),170,120,WOOD),'약병 선반, 두루마리 걸이',svg(H.jar_shelf(),2,1)+svg(H.scroll_rack(),2,1)),('의자, 탁자(목재색 적용)',pic(van('Stool_north'),84,tint=WOOD)+pic(van('Table2x2_north'),140,tint=WOOD),'그루터기 의자, 통나무 상',svg(H.stump(),1,1)+svg(H.table(),3,2,1)),
('정착민과 더스터(부위 합성)',''.join(map(colonist,('south','east','north'))),'허름한 마법사',''.join(pw('wizard',f) for f in ('south','east','north'))),('위와 같음','<span class="no">위 정착민 참고</span>','견습생, 약초꾼',pw('apprentice','south')+pw('apprentice','east')+pw('herbalist','south'))])]
rows=''.join(f'<h2>{t}</h2>'+'<div class="g">'+''.join(f'<div class="p"><div class="c"><div class="a">{x}</div><p>{a}</p></div><div class="c mine"><div class="a">{y}</div><p>{b}</p></div></div>' for a,x,b,y in r)+'</div>' for t,r in S)
html=f'''<!doctype html><meta charset="utf-8"><style>{H.CSS}
body{{margin:0;width:1640px;padding:28px 0 0;background:#242624;color:#eee;font-family:"Apple SD Gothic Neo",sans-serif}}h1,h2,.lead{{margin:0 28px}}h1{{font-size:30px}}.lead{{font-size:17px;color:#c9cabf;margin-top:8px}}h2{{font-size:22px;margin-top:26px;margin-bottom:8px}}
.g{{display:grid;grid-template-columns:1fr 1fr;gap:12px 16px;margin:0 28px}}.p{{display:grid;grid-template-columns:1fr 1fr}}.c{{background:#6a5848;border-top:4px solid #a9a593}}.mine{{background:#645344;border-color:#8fae5c}}.a{{height:158px;display:flex;align-items:center;justify-content:center;gap:4px}}p{{margin:0;padding:6px 0 8px;text-align:center;font-size:16px;background:#0005}}.no{{color:#cfc6b8;font-size:15px}}</style>
<h1>바닐라와 마법숲 에셋 비교표</h1><div class="lead">각 쌍의 왼쪽(회색 띠)이 림월드 원본, 오른쪽(녹색 띠)이 현재 에셋이다. 크기는 보기 좋게 맞춘 것으로 게임 안 비율과 다르다.</div>{rows}<div style="height:28px"></div>'''
f=tempfile.mktemp('.html'); open(f,'w').write(html); n=sum((len(r)+1)//2 for _,r in S); ht=28+75+len(S)*60+n*207-60
subprocess.run([B.CH,'--headless','--disable-gpu','--hide-scrollbars',f'--window-size=1640,{ht}',f'--screenshot={OUT}','file://'+f],check=True,capture_output=True,timeout=50)
