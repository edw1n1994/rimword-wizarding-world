"""마법 탭과 명령 단추의 예상 화면, 주문 아이콘 시트. 만들기: python3 tools/spell_ui_sheet.py"""
import os,build_forest as F,spell_art as A,spell_data as D
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../시안'); esc=lambda s:s.replace('&','&amp;').replace('<','&lt;')
T=lambda x,y,s,z=13,c='#ddd',a='start':f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}" font-family="Apple SD Gothic Neo">{esc(s)}</text>'
B=lambda x,y,w,h,f,st='#6a6f72',o=1:f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{st}" opacity="{o}"/>'
I=lambda n,x,y,k,o=1:f'<svg x="{x}" y="{y}" width="{k}" height="{k}" viewBox="0 0 128 128" opacity="{o}">{A.icon(n)}</svg>'
def bar(x,y,w,h,p,c,s): return B(x,y,w,h,'#1e1e21')+f'<rect x="{x+1}" y="{y+1}" width="{(w-2)*p}" height="{h-2}" fill="{c}"/>'+T(x+w/2,y+h/2+4,s,11,'#eee','middle')
LVL=6; SK=2*LVL-1; need=lambda l:0 if l<=1 else 2*l-1
def tier(s): return max([i for i,l in enumerate(s['levels']) if LVL>=l],default=-1)
def sec(v): return f'{v/1000:g}일' if v>=1000 else f'{v*24/1000:.1f}시간' if v>=125 else f'{v:g}초'
SL=['Stupefy','Protego','Diffindo','Episkey','Lumos']
def tab(x,y):
    s=B(x,y,560,560,'#2a2b2c','#8a8f92')+T(x+16,y+38,f'마법 {SK}  (레벨 {LVL})',20,'#fff')+bar(x+246,y+20,135,22,.72,'#426b9e','마력 90 / 125')+bar(x+388,y+20,135,22,.33,'#8c783d','경험치 4,600 / 14,000')
    s+=T(x+16,y+74,'숏컷 (5 / 5)  누르면 빠진다')
    for i,n in enumerate(SL): s+=B(x+16+i*72,y+80,64,64,'#1d1e1f')+I(n,x+19+i*72,y+83,58)
    cy=y+154
    s+=f'<svg x="{x+16}" y="{cy}" width="528" height="390" viewBox="0 0 528 390">'; cy=0
    for cat,L in(('전투',['Impedimenta','Diffindo','Silencio','Incarcerous']),('방어',['Stupefy','Protego'])):
        s+=T(4,cy+20,cat+' 마법  (소집 상태에서만 사용)'); cy+=28
        for n in L:
            q=D.S[n]; i=tier(q); ok=i>=0; t=q['tiers'][max(i,0)]; o=1 if ok else .4
            s+=B(0,cy,510,52,'#353637','none')+I(n,4,cy+4,44,o)+f'<g opacity="{o}">'+T(56,cy+18,q['ko']+(f'  {i+1}단계' if ok else ''))+T(56,cy+39,f'마력 {t["mana"]:g}   대기 {sec(t["cooldown"])}   '+((f'다음 강화: 마법 {need(q["levels"][i+1])}' if i<2 else '강화 완료') if ok else f'마법 {need(q["levels"][0])} 필요' if n!='Incarcerous' else '연구 필요: 심화 마법학'),11,'#bbb')+'</g>'
            if ok: s+=B(414,cy+10,90,30,'#4b3f33','#9b8565')+T(459,cy+30,'빼기' if n in SL else '숏컷에 놓기',12,'#eee','middle')
            cy+=56
    return s+B(516,0,10,390,'#1e1e1e','none')+B(516,0,10,96,'#6d6d6d','none')+'</svg>'
def gizmos(x,y,drafted):
    s=T(x,y-14,'소집 상태: 숏컷의 주문 5개가 모두 나온다' if drafted else '소집 해제 상태: 전투와 방어 마법은 사라진다',15,'#fff')
    s+=B(x,y,140,75,'#2a2b2c','#8a8f92')+T(x+6,y+18,f'마법 {SK}  (레벨 {LVL})',11)+bar(x+6,y+25,128,22,.72,'#426b9e','마력 90 / 125')+bar(x+6,y+50,128,18,.33,'#8c783d','경험치 4,600 / 14,000'); x+=146
    s+=B(x,y,75,75,'#3a3f42' if not drafted else '#59503c','#9aa0a3')+T(x+37,y+34,'소집' if not drafted else '소집됨',14,'#fff','middle'); x+=80
    for n in SL:
        q=D.S[n]
        if q['combat'] and not drafted: continue
        s+=B(x,y,75,75,'#33434a','#9aa0a3')+I(n,x+7,y+4,61)+T(x+70,y+15,f'{q["tiers"][tier(q)]["mana"]:g}',11,'#fff','end')+f'<rect x="{x}" y="{y+59}" width="75" height="16" fill="#000" opacity=".6"/>'+T(x+37,y+71,q['ko'],11,'#fff','middle'); x+=80
    return s
W,H=1260,650
s=B(0,0,W,H,'#4b4f3e','none')+T(24,34,'마법 탭 예상 화면 (게임 화면을 찍은 것이 아니라 코드의 배치대로 그린 그림)',15,'#fff')+tab(24,54)+gizmos(620,120,True)+gizmos(620,270,False)
s+=T(620,420,'단추 오른쪽 위의 숫자는 마력 소모다.',14)+T(620,446,'저항하는 상대를 겨누면 커서 옆에 성공률이 나온다.',14)
F.shoot(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{s}</svg>',W,H,OUT+'/마법_사용화면.png')
rows=[]; y=50; s=T(20,30,'주문 아이콘 33종',18,'#fff')
for cat in('전투','방어','보조','공간','일상','어둠','고대'):
    L=[k for k,v in D.S.items() if v['cat']==cat]; s+=T(20,y+58,cat,16,'#fff')
    for i,k in enumerate(L): s+=B(90+i*140,y,92,92,'#262523','#555')+I(k,93+i*140,y+3,86)+T(136+i*140,y+109,D.S[k]['ko'],12,'#ddd','middle')+T(136+i*140,y+124,'마법 '+' / '.join(str(need(l)) for l in D.S[k]['levels']),10,'#aaa','middle')
    y+=136
F.shoot(f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="{y+6}"><rect width="1080" height="{y+6}" fill="#3b3a36"/>{s}</svg>',1080,y+6,OUT+'/마법_아이콘.png')
