"""마법숲 40x20칸 장면과 에셋 시트. 실제 모드 텍스처(PNG)로 합성한다."""
import os,sys,random,re
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); OUT=os.path.join(ROOT,'시안'); sys.path[:0]=[OUT,HERE]
import hut_art as H, build_forest as B
TX='file://'+os.path.join(ROOT,'MagicForest/Textures/').replace(' ','%20'); T=64
im=lambda p,x,y,w,h:f'<image href="{TX}{p}.png" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
def pat(n): return f'<pattern id="t{n}" width="512" height="512" patternUnits="userSpaceOnUse">{im("Terrain/Surfaces/WW_"+n,0,0,512,512)}</pattern>'
def scene():
    R=random.Random(77); W,Hh=40*T,20*T
    H.tree=lambda *a:''; H.fern=H.mush=H.rock=H.rune_circle=lambda *a:''
    _,_,s=H.build_map()
    # 기존 풀밭 바탕과 룬석 원으로 가는 길을 걷어 내고 마법숲 지형을 깐다
    i=s.index('<path d="M1056 1000'); s=s[i:]
    s=s.replace('M1040 1080Q700 1130 520 980Q360 860 350 700','').replace(f'<circle cx="{5.3*T}" cy="{9.5*T}" r="170" fill="url(#g)" opacity="0.25"/>','')
    g=f'<rect width="{W}" height="{Hh}" fill="url(#tForestMould)"/>'
    import forest_art as A
    def area(n,x,y,a,b): return f'<path d="{A.blob(R,x*T,y*T,a*T,b*T,13,1.18)}" fill="url(#t{n})" filter="url(#soft)"/>'
    for n,x,y,a,b in (('DeepMoss',5,6,6,4.4),('DeepMoss',33,3,7,3),('DeepMoss',22,18.6,8,2),('LeafLitter',10,1.6,8,2.2),('LeafLitter',5,16,6,3.3),('LeafLitter',30,13,5,4),('DeepMoss',37.5,11,3,4),('BlackMire',36.6,18.4,5.2,3.4),('BlackMire',3.2,10.6,2.4,1.5)): g+=area(n,x,y,a,b)
    s=g+s; it=[]
    def tree(x,y,n,v,k): it.append((y,f'<ellipse cx="{x*T}" cy="{y*T-4}" rx="{k*20}" ry="{k*5}" fill="#000" opacity=".25"/>'+im(f'Things/Plant/{n}/{n}{"ABC"[v]}',(x-k/2)*T,(y-k*.95)*T,k*T,k*T)))
    def ok(x,y,d,L):
        if 9.8<x<30 and 3<y<18.1: return False
        if 28.5<x<37.2 and 3.2<y<15.4: return False
        if 28.3<x<33 and 10<y<17.4: return False
        if 18<x<20.6 and 15<y<18.6: return False
        if x>32.4 and y>15.8: return False
        if 13.4<x<18 and y>16: return False
        if 7.6<x<10.6 and 10.4<y<14.6: return False
        return all((x-a)**2+((y-b)*1.3)**2>d for a,b in L)
    def oh(x,y,e): return any(a-e<x<c+e and b-e*.6<y<d2+e*.6 for a,b,c,d2 in ((10.8,3.8,29.2,16.4),(29.8,3.9,36.2,11.2),(29.4,11.8,31.8,14.6),(8.6,11,10.4,14)))
    big=[(5.4,9.4,'HollowElder',1,2.9)]; pts=[(5.4,9.4),(3,12.8),(8,8.2),(8,15.6)]
    for x,y,n,v,k in big: tree(x,y,n,v,k)
    for n,w,h,x,y,v in (('MossyLog',3,1,1.4,12,0),('MossyBoulder',2,2,7,7,1),('TwistedRoot',2,1,7,15,0),('MossyLog',3,1,31.6,14.6,1),('TwistedRoot',2,1,37.4,8,1),('MossyBoulder',2,2,37.7,12.2,0),('TwistedRoot',2,1,20.6,17.2,2)):
        it.append((y+h,im(f'Things/Natural/{n}/{n}{"ABC"[v]}',x*T,y*T,w*T,h*T))); pts.append((x+w/2,y+h/2))
    names=(['Moonshade']*8+['Stiltroot']*7+['Silverbark']*5+['HollowElder'])
    for _ in range(6000):
        x,y=R.uniform(-.3,40.3),R.uniform(1.4,21.2)
        if ok(x,y,3.1,pts): pts.append((x,y)); n=R.choice(names); tree(x,y,n,R.randint(0,2),R.uniform(2.0,2.55))
    glows=''
    def put(n,k,x,y): it.append((y,im(f'Things/Plant/{n}/{n}{"ABC"[R.randint(0,2)]}',(x-k/2)*T,(y-k)*T,k*T,k*T)))
    for n,c,lo,hi in (('MistGrass',210,.45,.75),('MossHump',42,.6,.9),('SilverFern',62,.8,1.15),('Thornbush',16,.95,1.25)):
        for _ in range(c):
            x,y=R.uniform(0,40),R.uniform(.7,20)
            if not oh(x,y,.35) and not (x>33 and y>16.3) and not (13.6<x<18 and y>15): put(n,R.uniform(lo,hi),x,y)
    for cx,cy in ((4,8.2),(7.2,10.4),(31,2.6),(24,1.9),(2.4,17),(12.6,18.7),(26,18.6),(38.6,6)):
        for _ in range(R.randint(5,8)): put('Starbell',R.uniform(.5,.65),cx+R.gauss(0,.8),cy+R.gauss(0,.45))
    for x,y in ((4.1,9.9),(6.7,9.8),(2.3,13.2),(8.7,9),(9.3,2.8),(20.8,2.7),(33.4,15.9),(38.8,14.8),(19.3,18.9),(8.9,17.6),(28.6,17.6)):
        put('Glowcap',R.uniform(.95,1.25),x,y); glows+=f'<circle cx="{x*T}" cy="{(y-.5)*T}" r="125" fill="url(#gb)" opacity=".28"/>'
    s+=''.join(a for _,a in sorted(it,key=lambda q:q[0]))+f'<rect width="{W}" height="{Hh}" fill="#16222c" fill-opacity=".10"/>'+glows
    return W,Hh,s
def sheet():
    W,Hh=1600,1290; tx=lambda x,y,t,z=18,c='#e6dfcb',a='middle',w=700:f'<text x="{x}" y="{y}" font-family="Apple SD Gothic Neo,sans-serif" font-size="{z}" font-weight="{w}" text-anchor="{a}" fill="{c}">{t}</text>'
    s=f'<rect width="{W}" height="{Hh}" fill="#4b4a3e"/>'; card=lambda x,y,w,h:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#5a594b"/>'
    s+=tx(40,46,'나무',26,a='start')
    for i,(n,l) in enumerate((('Moonshade','달그늘나무'),('Silverbark','은껍질나무'),('Stiltroot','뿌리걸음나무'),('HollowElder','속빈 고목'))):
        x=40+i*383; s+=card(x,62,371,240)+''.join(im(f'Things/Plant/{n}/{n}{"ABC"[v]}',x+4+v*121,86,122,122) for v in range(3))+tx(x+185,272,l,20)
    s+=tx(40,346,'식물',26,a='start')
    for i,(n,l) in enumerate((('Glowcap','푸른갓버섯'),('SilverFern','은고사리'),('Starbell','별초롱꽃'),('Thornbush','엉킴가시'),('MossHump','이끼더미'),('MistGrass','안개풀'))):
        x=40+i*255.5; s+=card(x,362,243,190)+''.join(im(f'Things/Plant/{n}/{n}{"ABC"[v]}',x+3+v*79,392,79,79) for v in range(3))+tx(x+121,524,l,20)
    s+=tx(40,596,'지형 오브젝트',26,a='start')
    for x,w,n,l,a,b in ((40,560,'MossyLog','쓰러진 이끼통나무 (3x1칸)',3,1),(612,460,'MossyBoulder','이끼바위 (2x2칸)',2,2),(1084,476,'TwistedRoot','뒤틀린 뿌리 (2x1칸)',2,1)):
        k=min((w-20)/(2*a*64),150/(b*64)); s+=card(x,612,w,230)+''.join(im(f'Things/Natural/{n}/{n}{"AB"[v]}',x+w/2+(v-1)*a*64*k,705-b*32*k,a*64*k,b*64*k) for v in range(2))+tx(x+w/2,818,l,20)
    s+=tx(40,886,'지형',26,a='start')
    for i,(n,l) in enumerate((('ForestMould','깊은 부엽토'),('DeepMoss','짙은 이끼땅'),('LeafLitter','낙엽 덮인 흙'),('BlackMire','검은 진흙'))):
        x=40+i*383; s+=card(x,902,371,350)+f'<rect x="{x+12}" y="914" width="347" height="282" fill="url(#t{n})"/>'+tx(x+185,1230,l,20)
    return W,Hh,s
def save(n,W,Hh,s):
    d=''.join(pat(k) for k in ('ForestMould','DeepMoss','LeafLitter','BlackMire'))
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}"><defs><style>{H.CSS}</style>{d}<filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence baseFrequency=".035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="34"/><feGaussianBlur stdDeviation="5"/></filter><radialGradient id="g"><stop offset="0" stop-color="#f0b45c"/><stop offset="1" stop-color="#f0b45c" stop-opacity="0"/></radialGradient><radialGradient id="gb"><stop offset="0" stop-color="#7fc4c0"/><stop offset="1" stop-color="#7fc4c0" stop-opacity="0"/></radialGradient></defs>{s}</svg>'
    B.shoot(svg,W,Hh,os.path.join(OUT,n+'.png'))
if __name__=='__main__': save('마법숲_맵',*scene()); save('마법숲_에셋',*sheet())
