"""모드 정의(XML)의 비율, 밀도, 크기로 식물을 칸마다 배치한 게임 예상 화면(낮/밤)."""
import os,sys,random,math,xml.etree.ElementTree as ET
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import forest_scene as F
H,T=F.H,64; M=os.path.join(F.ROOT,'MagicForest/Defs/')
bio=ET.parse(M+'BiomeDefs/Biome_MagicForest.xml').find('BiomeDef'); dens=float(bio.findtext('plantDensity'))
PD={}
for d in ET.parse(M+'ThingDefs/Plants_MagicForest.xml').getroot():
    p=d.find('plant'); a,b=map(float,p.findtext('visualSizeRange').split('~'))
    PD[d.findtext('defName')]=dict(tex=d.findtext('graphicData/texPath'),lo=a,hi=b,mesh=int(p.findtext('maxMeshCount') or 1),tree=d.get('ParentName')=='TreeBase',fmin=float(p.findtext('fertilityMin') or .7))
wt={e.tag:float(e.text) for e in bio.find('wildPlants') if e.tag in PD}
rng=[(l.findtext('terrain'),float(l.findtext('min')),float(l.findtext('max'))) for l in bio.find('terrainsByFertility')]
def noise(seed,s):
    R=random.Random(seed); g={}
    def v(i,j): return g.setdefault((i,j),R.random())
    def f(x,y):
        x/=s;y/=s;i,j=math.floor(x),math.floor(y);u,w=x-i,y-j;u=u*u*(3-2*u);w=w*w*(3-2*w)
        return (v(i,j)*(1-u)+v(i+1,j)*u)*(1-w)+(v(i,j+1)*(1-u)+v(i+1,j+1)*u)*w
    for i in range(-1,14):
        for j in range(-1,14): v(i,j)
    return f
def build(night):
    R=random.Random(5); W,Hh=40*T,20*T; F.random.seed(1)
    H.tree=lambda *a:''; H.fern=H.mush=H.rock=H.rune_circle=lambda *a:''
    s=H.build_map()[2]; s=s[s.index('<path d="M1056 1000'):]
    s=s.replace('M1040 1080Q700 1130 520 980Q360 860 350 700','').replace(f'<circle cx="{5.3*T}" cy="{9.5*T}" r="170" fill="url(#g)" opacity="0.25"/>','')
    fert=noise(11,6.5); pond=noise(4,8); tr={}
    for x in range(40):
        for y in range(20):
            q=fert(x,y); tr[x,y]=next(n for n,a,b in rng if a<=q<b)
            if pond(x,y)>.88: tr[x,y]='WW_Terrain_BlackMire'
    g=f'<rect width="{W}" height="{Hh}" fill="url(#tLeafLitter)"/>'
    for n in ('ForestMould','DeepMoss','BlackMire'):
        c=[k for k,v in tr.items() if v=='WW_Terrain_'+n]
        if c: g+=f'<mask id="k{n}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{Hh}"><path d="{"".join(f"M{x*T-3} {y*T-3}h70v70h-70Z" for x,y in c)}" fill="#fff" filter="url(#soft)"/></mask><rect width="{W}" height="{Hh}" fill="url(#t{n})" mask="url(#k{n})"/>'
    def path(x,y):
        pts=[(16.5,15.6),(16.4,17),(15.4,20)]+[(16.5+i*1.05,16.7+.45*math.sin(i/12*3)) for i in range(12)]+[(28.4,15.8),(29.6,14.8),(30.4,13),(30.6,11)]
        return any((x+.5-a)**2+(y+.5-b)**2<1 for a,b in pts)
    def free(x,y):
        if 11<=x<=28 and 4<=y<=15 or 30<=x<=35 and 4<=y<=10 or 29<=x<=31 and 11<=y<=14: return False
        if (x>=33 and y>=16) or (x,y) in ((8,12),(9,11),(9,12),(13,16),(14,16),(18,16),(18,17),(29,10)) or path(x,y): return False
        return True
    used=set(); it=[]; lights=[]
    for n,w,h,x,y,v in (('MossyLog',3,1,2,14,0),('MossyBoulder',2,2,6,6,1),('TwistedRoot',2,1,20,1,0),('MossyBoulder',2,2,37,12,2),('MossyLog',3,1,22,18,1),('TwistedRoot',2,1,8,18,2)):
        used|={(x+i,y+j) for i in range(w) for j in range(h)}; it.append((y+h,F.im(f'Things/Natural/{n}/{n}{"ABC"[v]}',x*T,y*T,w*T,h*T)))
    placed=[]; cnt={}
    cells=[(x,y) for x in range(-1,41) for y in range(0,22) if (x,y) not in used and free(x,y)]; R.shuffle(cells)
    for x,y in cells:
        if R.random()>dens: continue
        w={}
        for n,b in wt.items():
            near=sum(1 for a,c,m in placed if m==n and (a-x)**2+(c-y)**2<16); w[n]=b*(1+.10*near)
        n=R.choices(list(w),list(w.values()))[0]; d=PD[n]; placed.append((x,y,n)); cnt[n]=cnt.get(n,0)+1
        gr=min(1,R.uniform(.3,1.4)); k=d['lo']+(d['hi']-d['lo'])*gr if not d['tree'] else d['lo']*(.55+.45*gr)+(d['hi']-d['lo'])*gr; b=d['tex'].split('/')[-1]
        m=max(1,round(d['mesh']*gr)); sd=math.ceil(math.sqrt(d['mesh'])); sl=[(i,j) for i in range(sd) for j in range(sd)]; R.shuffle(sl)
        for i,j in sl[:m]:
            px=x+(i+.5)/sd+R.uniform(-.2,.2); py=y+(j+1)/sd+R.uniform(-.2,.06) if m>1 or sd>1 else y+1
            t=F.im(f'{d["tex"]}/{b}{R.choice("ABC")}',(px-k/2)*T,(py-k*.96)*T,k*T,k*T)
            if d['tree']: t=f'<ellipse cx="{px*T:.0f}" cy="{py*T-6:.0f}" rx="{k*17:.0f}" ry="{k*5:.0f}" fill="#000" opacity=".25"/>'+t
            it.append((py,t))
        if n.endswith('Glowcap'): lights.append(((x+.5)*T,(y+.5)*T,3*T))
    s=g+s+''.join(a for _,a in sorted(it,key=lambda q:q[0]))
    names=((18.1,8.6,'마법사'),(19.75,14.0,'견습생'),(29.5,12.4,'약초꾼'))
    if night:
        warm=((16.5,6.6,7.5),(19.1,6.8,3.5),(16.8,9.6,4),(14.7,14.6,5),(25.9,5.8,6))
        m=''.join(f'<circle cx="{x*T}" cy="{y*T}" r="{r*T}" fill="url(#hole)"/>' for x,y,r in warm)+''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#hole)" opacity=".75"/>' for x,y,r in lights)
        s+=f'<defs><radialGradient id="hole"><stop offset="0" stop-color="#000"/><stop offset=".45" stop-color="#000" stop-opacity=".7"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient><mask id="nm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{Hh}"><rect width="{W}" height="{Hh}" fill="#fff"/>{m}</mask></defs><rect width="{W}" height="{Hh}" fill="#0c1424" fill-opacity=".74" mask="url(#nm)"/>'
        s+=''.join(f'<circle cx="{x}" cy="{y}" r="{r*.8}" fill="url(#gb)" opacity=".3"/>' for x,y,r in lights)
    for x,y,n in names: s+=f'<rect x="{x*T-36}" y="{y*T+6}" width="72" height="22" fill="#000" fill-opacity=".45"/><text x="{x*T}" y="{y*T+22}" font-family="Apple SD Gothic Neo,sans-serif" font-size="16" text-anchor="middle" fill="#eee">{n}</text>'
    print('night' if night else 'day',cnt); return W,Hh,s
F.save('예상화면_낮',*build(False)); F.save('예상화면_밤',*build(True))
