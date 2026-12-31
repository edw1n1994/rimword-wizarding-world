"""신비한 동물 81종 도감 HTML 한 파일. 그림은 WizardingWorld의 텍스처, 설명은 참고 1장과 11장에서 읽는다.
만들기: python3 tools/build_bestiary.py"""
import os,re,base64,html
import creature_art as C
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); A=R+'/WizardingWorld/Textures/WW/Animal/'
E=html.escape
def img(folder,n,d): return 'data:image/png;base64,'+base64.b64encode(open(f'{A}{folder}/{n}_{d}.png','rb').read()).decode()
def rows(t,k): return [[c.strip() for c in l.strip().strip('|').split('|')] for l in t.splitlines() if l.startswith('|') and l.count('|')==k+1][2:]
doc=open(R+'/docs/참고/11_생물_81종_등급.md',encoding='utf-8').read()
sec={m[1]:m[2] for m in re.finditer(r'^## 11\.(\d+) .*?\n(.*?)(?=^## |\Z)',doc,re.M|re.S)}
info={}
for s,g in(('2','X'),('3','XX'),('4','XXX'),('5','XXXX'),('6','XXXXX'),('7','XX~XXXX')):
    for ko,en,_,ds in rows(sec[s],4): info[ko]=(en,g,ds)
other={r[0]:re.sub(r'\(.*','',r[2]) for r in rows(sec['8'],4)}
breed={'AntipodeanOpaleye':'진주빛 비늘과 눈동자 없는 무지갯빛 눈을 가졌다. 용 가운데 공격성이 낮은 편이다.','ChineseFireball':'붉은 비늘에 얼굴 둘레로 금빛 가시가 났고, 버섯 모양의 불꽃을 뿜는다.','WelshGreen':'초록 비늘이 풀밭에 잘 섞인다. 사람을 피하는 온순한 품종이다.','HebrideanBlack':'거친 검은 비늘과 보랏빛 눈을 가졌고, 꼬리 끝이 화살촉처럼 생겼다.','HungarianHorntail':'검은 비늘에 청동빛 뿔과 꼬리 가시가 있다. 가장 위험한 품종으로 꼽힌다.','NorwegianRidgeback':'등을 따라 검은 돌기가 솟았고 이빨에 독이 있다.','PeruvianVipertooth':'구릿빛의 가장 작은 용이다. 빠르게 날고 이빨에 독이 있다.','RomanianLonghorn':'짙은 초록 비늘과 긴 금빛 뿔을 가졌고, 먹이를 뿔로 찌른 뒤 불로 굽는다.','SwedishShortSnout':'은청색 비늘을 가졌고, 매우 뜨거운 푸른 불꽃을 뿜는다.','UkrainianIronbelly':'금속 같은 회색 비늘을 가진 가장 큰 품종이다. 느리지만 무게가 무기다.'}
assert len(C.L)==81 and all(k in info for _,k,*_ in C.L),[k for _,k,*_ in C.L if k not in info]
DIR=(('south','앞'),('east','옆'),('north','뒤'))
def plate(folder,n,ko): return '<button class="plate" type="button" aria-label="'+E(ko)+' 그림 돌리기">'+''.join(f'<img class="{d}" src="{img(folder,n,d)}" width="128" height="128" alt="{E(ko)} {t}모습">' for d,t in DIR)+'</button>'
def card(i,n,ko,look):
    en,g,ds=info[ko]; lv=len(g) if '~' not in g else 4; fn=('Dragon','HungarianHorntail') if n=='Dragon' else (n,n)
    note=f'<p class="note">자료에 따라 {other[ko]} 등급으로도 적혀 있다.</p>' if ko in other else '<p class="note">품종에 따라 등급이 다르다.</p>' if '~' in g else ''
    return f'<li class="card" data-i="{i}" data-g="{g}" data-l="{lv}" data-n="{E(ko)}" data-q="{E((ko+" "+en+" "+look+" "+ds).lower())}">{plate(*fn,ko)}<div class="txt"><div class="top"><span class="no">{i}</span><span class="g">{g}</span></div><h3>{E(ko)}</h3><p class="en" lang="en">{E(en)}</p><p class="look">{E(look)}</p><p>{E(ds)}</p>{note}</div></li>'
cards=''.join(card(i,n,k,d) for i,(n,k,z,d,f) in enumerate(C.L,1))
drag=''.join(f'<li class="card">{plate("Dragon",n,k)}<div class="txt"><h3>{E(k)}</h3><p>{E(breed.get(n,""))}</p></div></li>' for n,(k,f) in C.DR.items())
MEAN=[('X','따분하고 위험이 없음'),('XX','해가 적고 길들일 수 있음'),('XXX','보통 마법사가 감당할 수 있음'),('XXXX','숙련자가 다뤄야 함'),('XXXXX','사람을 죽이며 길들일 수 없음')]
cnt=lambda g:sum(1 for _,k,*_ in C.L if info[k][1]==g)
filt='<button type="button" data-f="" aria-pressed="true"><b>전체</b><span>81종</span></button>'+''.join(f'<button type="button" data-f="{g}" aria-pressed="false" title="{m}"><b>{g}</b><span>{cnt(g)}종</span></button>' for g,m in MEAN)+f'<button type="button" data-f="XX~XXXX" aria-pressed="false" title="품종에 따라 등급이 다름"><b>XX~XXXX</b><span>{cnt("XX~XXXX")}종</span></button>'
CSS='''
:root{--bg:#e9ebe6;--card:#f8f9f6;--ink:#20251f;--sub:#5b6459;--line:#c9cfc4;--plate:#a3a184;--on:#2f4a3a;--onink:#fff;--g:#7a3b2a;color-scheme:light}
@media(prefers-color-scheme:dark){:root{--bg:#1b1f1c;--card:#262b27;--ink:#e6e9e2;--sub:#a3ab9f;--line:#3b423c;--plate:#7f7e67;--on:#a9c7ae;--onink:#16201a;--g:#e0a58f;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 "Apple SD Gothic Neo","Noto Sans KR","Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
.wrap{max-width:1240px;margin:0 auto;padding:0 20px}header.wrap{padding-top:44px;padding-bottom:20px}h1{font-size:34px;line-height:1.25;margin:0 0 8px;letter-spacing:-.02em}header p{margin:0;color:var(--sub);max-width:62ch}
.bar{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 0}.bar .wrap{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center}
.set{display:flex;flex-wrap:wrap;gap:6px}button,select,input{font:inherit;color:inherit}
.set button{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:5px 11px;min-height:36px;cursor:pointer;font-size:14px}.set button span{margin-left:6px;color:var(--sub)}
.set button[aria-pressed=true]{background:var(--on);border-color:var(--on);color:var(--onink)}.set button[aria-pressed=true] span{color:inherit}
input,select{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:6px 10px;min-height:36px;font-size:15px}input{flex:1 1 180px;min-width:0}
:focus-visible{outline:3px solid var(--g);outline-offset:2px}#count{color:var(--sub);font-size:14px;margin:18px 0 10px}
ul.grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;overflow:hidden;display:flex;flex-direction:column}.card[hidden]{display:none}
.plate{display:block;width:100%;border:0;padding:14px;background:var(--plate);cursor:pointer}.plate:focus-visible{outline-offset:-4px}.plate img{display:none;width:152px;height:152px;margin:0 auto}
[data-dir=south]>.plate .south,[data-dir=east]>.plate .east,[data-dir=north]>.plate .north{display:block}
.txt{padding:14px 16px 16px}.top{display:flex;justify-content:space-between;font-size:14px;font-variant-numeric:tabular-nums}.no{color:var(--sub)}.g{font-weight:700;color:var(--g);letter-spacing:.08em}
h2{font-size:24px;margin:56px 0 4px}h2+p{margin:0 0 16px;color:var(--sub)}h3{font-size:20px;line-height:1.3;margin:2px 0 0}.txt p{margin:8px 0 0;font-size:15px}.txt .en{margin:0;color:var(--sub);font-size:14px}.txt .look{font-weight:600}.txt .note{font-size:13px;color:var(--sub)}
footer{margin:56px 0 40px;padding-top:16px;border-top:1px solid var(--line);color:var(--sub);font-size:14px}footer p{margin:4px 0}
@media(max-width:600px){header.wrap{padding-top:28px}h1{font-size:27px}.bar{position:static}}@media print{.bar{display:none}.card{break-inside:avoid}}
'''
JS='''
const $=s=>[...document.querySelectorAll(s)],list=document.getElementById('list'),q=document.getElementById('q'),cs=$('#list .card');let f='';
const order=['east','south','north'];
function show(){const w=q.value.trim().toLowerCase();let n=0;cs.forEach(c=>{const ok=(!f||c.dataset.g===f)&&c.dataset.q.includes(w);c.hidden=!ok;n+=ok});document.getElementById('dragons').hidden=!!w||!(f===''||f==='XXXXX');document.getElementById('count').textContent=n?n+'종 표시':'조건에 맞는 생물이 없습니다. 검색어를 지우거나 등급을 전체로 바꿔 보세요.'}
$('[data-f]').forEach(b=>b.onclick=()=>{f=b.dataset.f;$('[data-f]').forEach(x=>x.setAttribute('aria-pressed',x===b));show()});
$('[data-d]').forEach(b=>b.onclick=()=>{$('[data-d]').forEach(x=>x.setAttribute('aria-pressed',x===b));$('.card').forEach(c=>c.dataset.dir=b.dataset.d)});
$('.plate').forEach(p=>p.onclick=()=>{const c=p.parentNode;c.dataset.dir=order[(order.indexOf(c.dataset.dir)+1)%3]});
q.oninput=show;
document.getElementById('sort').onchange=e=>{const v=e.target.value,d=c=>c.dataset;cs.sort((a,b)=>v==='n'?d(a).n.localeCompare(d(b).n,'ko'):v==='up'?d(a).l-d(b).l||d(a).i-d(b).i:v==='down'?d(b).l-d(a).l||d(a).i-d(b).i:d(a).i-d(b).i);list.append(...cs)};
'''
page=f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>신비한 동물 81종 도감</title><style>{CSS}</style></head><body>
<header class="wrap"><h1>신비한 동물 81종 도감</h1><p>모드용으로 그린 그림과 마법부 위험 등급, 특징을 모았다. 그림을 누르면 옆, 앞, 뒤로 돌아간다.</p></header>
<div class="bar"><div class="wrap"><div class="set" role="group" aria-label="등급">{filt}</div><div class="set" role="group" aria-label="그림 방향"><button type="button" data-d="south" aria-pressed="false">앞</button><button type="button" data-d="east" aria-pressed="true">옆</button><button type="button" data-d="north" aria-pressed="false">뒤</button></div>
<input id="q" type="search" placeholder="이름이나 특징 검색" aria-label="이름이나 특징 검색"><select id="sort" aria-label="정렬"><option value="i">번호순</option><option value="n">가나다순</option><option value="up">등급 낮은 순</option><option value="down">등급 높은 순</option></select></div></div>
<main class="wrap"><p id="count" aria-live="polite">81종 표시</p><ul class="grid" id="list">{cards}</ul>
<section id="dragons"><h2>용 10품종</h2><p>81종에서는 용을 한 종으로 센다. 등급은 모두 XXXXX이다.</p><ul class="grid">{drag}</ul></section>
<footer>{''.join(f'<p>{g}: {m}</p>' for g,m in MEAN)}<p>등급은 웹 자료로 확인했고 책 원본은 확인하지 않았다. 출처와 근거가 약한 항목은 참고 11장에 있다.</p></footer></main><script>{JS}</script></body></html>'''
page=page.replace('<li class="card"','<li data-dir="east" class="card"')
o=R+'/시안/신비한_동물_도감.html'; open(o,'w',encoding='utf-8').write(page); print(len(page)//1024,'KB',page.count('class="card"'),{g:cnt(g) for g in('X','XX','XXX','XXXX','XXXXX','XX~XXXX')},[n for n in C.DR if n not in breed],other)
