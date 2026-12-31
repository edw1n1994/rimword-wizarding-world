"""바닐라 원본과 마법숲 에셋의 색감을 같은 종류끼리 비교한다. 사용: color_compare.py <바닐라 PNG 폴더> <출력 PNG>"""
import base64,glob,json,os,re,subprocess,sys,tempfile
V,OUT=sys.argv[1],os.path.abspath(sys.argv[2]); T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../MagicForest/Textures')
PAIRS=[('큰 나무','TreeOakA TreeMapleA TreePoplarA','Moonshade'),('흰 껍질 나무','TreeBirchA','Silverbark'),('침엽·습지 나무','TreePineA TreeCypressA TreeWillowA','Stiltroot'),
('풀','GrassA GrassB','MistGrass'),('덤불','BushA BushB','SilverFern'),('가시덤불','BramblesA BramblesB','Thornbush'),('이끼','MossA MossB','MossHump'),('발광버섯','GlowstoolA GlowstoolB BryoluxA','Glowcap'),
('기본 흙','Soil','WW_LeafLitter'),('비옥한 흙','SoilRich','WW_ForestMould'),('이끼땅','Mossy','WW_DeepMoss'),('진흙·습지','Mud Marsh MarshyTerrain','WW_BlackMire')]
u=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
def ours(n):
    return [f'{T}/Terrain/Surfaces/{n}.png'] if n.startswith('WW_') else sorted(glob.glob(f'{T}/Things/Plant/{n}/*.png'))
data=[(l,[u(f'{V}/{x}.png') for x in v.split()],[u(p) for p in ours(o)],v,o) for l,v,o in PAIRS]
JS='''
const D=__D__,load=s=>new Promise(r=>{const i=new Image;i.onload=()=>r(i);i.src=s});
function hsl(r,g,b){r/=255;g/=255;b/=255;const M=Math.max(r,g,b),m=Math.min(r,g,b),l=(M+m)/2,d=M-m;let h=0;if(d){h=M==r?((g-b)/d+6)%6:M==g?(b-r)/d+2:(r-g)/d+4}return[h*60,d?d/(1-Math.abs(2*l-1)):0,l]}
async function stat(us){const im=await Promise.all(us.map(load)),px=[];for(const i of im){const c=document.createElement('canvas');c.width=c.height=96;const x=c.getContext('2d');x.drawImage(i,0,0,96,96);const d=x.getImageData(0,0,96,96).data;for(let k=0;k<d.length;k+=4)if(d[k+3]>200)px.push([d[k],d[k+1],d[k+2]])}
 const n=px.length,mean=[0,1,2].map(c=>px.reduce((a,p)=>a+p[c],0)/n),L=px.map(p=>hsl(...p)[2]).sort((a,b)=>a-b),b={};
 for(const p of px){const k=p.map(v=>v>>4).join();(b[k]??=[0,0,0,0]);b[k][0]++;for(let c=0;c<3;c++)b[k][c+1]+=p[c]}
 const pal=Object.values(b).sort((a,b)=>b[0]-a[0]).slice(0,6).map(v=>[v[1]/v[0],v[2]/v[0],v[3]/v[0]].map(Math.round));
 const h=hsl(...mean);return{im,mean:mean.map(Math.round),H:Math.round(h[0]),S:Math.round(h[1]*100),L:Math.round(h[2]*100),p10:Math.round(L[n*.1|0]*100),p90:Math.round(L[n*.9|0]*100),pal}}
(async()=>{const out=[];for(const[l,v,o,vn,on]of D){const A=await stat(v),B=await stat(o);out.push([l,vn,on,A,B].map(z=>z.im?{...z,im:0}:z));
 const r=document.createElement('div');r.className='r';r.innerHTML=`<h3>${l}</h3>`;for(const[s,t]of[[A,'바닐라 '+vn],[B,'마법숲 '+on]]){const c=document.createElement('div');c.className='c';s.im.slice(0,3).forEach(i=>{i.className='i';c.append(i)});
 c.insertAdjacentHTML('beforeend',`<div class=t>${t}<br>색상 ${s.H}° 채도 ${s.S} 명도 ${s.L} (${s.p10}~${s.p90})<br>${[s.mean,...s.pal].map((p,k)=>`<i style="background:rgb(${p});${k?'':'width:60px;margin-right:8px'}"></i>`).join('')}</div>`);r.append(c)}document.body.append(r)}
 const p=document.createElement('pre');p.id='J';p.hidden=true;p.textContent=JSON.stringify(out);document.body.append(p)})()'''
html='<meta charset=utf-8><style>body{margin:0;background:#6b5b48;color:#fff;font:15px sans-serif;width:1700px}.r{display:flex;align-items:center;border-bottom:1px solid #0005;height:124px}h3{width:130px;margin:0 10px}.c{width:770px;display:flex;align-items:center;gap:6px}.i{width:112px;height:112px;object-fit:contain}.t{line-height:24px}i{display:inline-block;width:26px;height:26px}</style><body><script>'+JS.replace('__D__',json.dumps(data))+'</script>'
f=tempfile.mktemp('.html'); open(f,'w').write(html); C=['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--virtual-time-budget=8000','--window-size=1700,1500']
subprocess.run(C+[f'--screenshot={OUT}','file://'+f],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL,timeout=50)
d=subprocess.run(C+['--dump-dom','file://'+f],capture_output=True,text=True,timeout=50).stdout
for l,v,o,a,b in json.loads(re.search(r'<pre id="J"[^>]*>(.*?)</pre>',d,re.S)[1]):
    print(l,*(f"| {n}: H{s['H']} S{s['S']} L{s['L']} ({s['p10']}-{s['p90']}) rgb{s['mean']}" for n,s in ((v,a),(o,b))))
os.remove(f)
