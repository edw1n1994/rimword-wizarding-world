"""지팡이와 주문 이펙트 그림(독자 디자인). 투사체는 바닐라처럼 위쪽이 앞이다. 만들기: python3 tools/spell_art.py"""
import math
from creature_art import limb,M
import build_wizard as BW
import spell_data as SD
from creature_art import mul
def mix(c,k): return '#'+''.join(f'{int(int(c[i:i+2],16)*(1-k)+255*k):02x}' for i in(1,3,5))
SP={'Stupefy':('#ff3a26','#b3201a','#ffe3cf'),'Crucio':('#c43fc8','#5e1d6e','#ffd2f4'),'Wand':('#8fb8d8','#4d6f8c','#f1f8fc')}   # 빛, 짙은 색, 심
for k,v in SD.S.items(): SP.setdefault(k,(v['c'],mul(v['c'],.55),mix(v['c'],.82)))
BOLT=[k for k,v in SD.S.items() if v['bolt']]
def glow(i,c,a=.9): return f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{a}"/><stop offset=".45" stop-color="{c}" stop-opacity="{a*.4}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
def line(q,c,w,o=1): return '<path d="M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in q)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def wand(c="#7a5536",b="#b3a06a",h="#9d7650"):
    return M([limb([(13,34),(23,33),(40,32),(57,31)],7.5,3.2),limb([(12,34),(22,33.4)],10,8.5)],c,inner=line([(21,28),(21,38)],b,2.6)+line([(26,31.6),(54,30.4)],h,1.2),w=2.6,sh=False)
def soft(n,x,y,q,a=.5): return glow('g'+n,SP[n][0],a)+f'<circle cx="{x}" cy="{y}" r="{q}" fill="url(#g{n})"/>'
# 기준: 모양 하나, 색 두 가지, 옅은 번짐 하나. 잔가지, 별빛, 고리, 파편은 쓰지 않는다
def bolt(n):
    c,d,k=SP[n]
    if n=='Crucio': z=[(32,18),(23,42),(41,58),(24,78),(33,108)]; return soft(n,32,34,28)+line(z,c,9)+line(z[:4],k,3)     # 꺾인 번개 한 줄
    if n in('Diffindo','Sectumsempra'): return soft(n,32,40,26)+f'<path d="M8 46Q32 4 56 46Q32 26 8 46Z" fill="{c}"/><path d="M18 38Q32 16 46 38Q32 27 18 38Z" fill="{k}"/>'   # 초승달 칼날
    if n=='Wand': return soft(n,32,30,24)+f'<path d="M32 14C41 16 40 32 32 58C24 32 23 16 32 14Z" fill="{c}"/><path d="M32 18C36 20 35 28 32 40C29 28 28 20 32 18Z" fill="{k}"/>'
    return soft(n,32,34,28)+f'<path d="M32 14C44 17 42 44 32 112C22 44 20 17 32 14Z" fill="{c}"/><path d="M32 20C38 22 37 40 32 70C27 40 26 22 32 20Z" fill="{k}"/>'   # 곧은 빛 한 줄
# ---------------------------------------------------------------- 아이콘: 그림 하나, 굵은 윤곽, 색 두 가지
O='#17130f'
def pt(d,f,w=5,o=O): return f'<path d="{d}" fill="{f}" stroke="{o}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def ln(d,c,w=8): return f'<path d="{d}" fill="none" stroke="{O}" stroke-width="{w+8}" stroke-linecap="round" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def ci(x,y,r,f,w=5): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{O}" stroke-width="{w}"/>'
SKIN='#d9b48f'; MAN='M64 30a13 13 0 1 1 .1 0ZM40 104Q40 60 64 60Q88 60 88 104Z'
def man(c,x=0,y=0,k=1): return f'<g transform="translate({64+x} {64+y}) scale({k}) translate(-64 -64)">'+pt('M38 108Q36 60 64 60Q92 60 90 108Z',c)+ci(64,42,17,SKIN)+'</g>'
def flame(a,b,x=0,y=0,k=1): return f'<g transform="translate({64+x} {64+y}) scale({k}) translate(-64 -64)">'+pt('M64 14Q72 38 90 54Q104 78 88 98Q64 118 40 98Q24 78 42 56Q46 66 54 66Q50 36 64 14Z',a)+f'<path d="M64 62Q80 80 74 96Q64 104 54 96Q48 80 64 62Z" fill="{b}"/></g>'
def shield(a,b): return pt('M64 14L104 28Q106 82 64 114Q22 82 24 28Z',a)+f'<path d="M64 26L94 36Q94 76 64 101Z" fill="{b}"/>'
def cloud(c,y=0): return pt(f'M34 {76+y}Q14 {76+y} 16 {58+y}Q20 {42+y} 38 {46+y}Q44 {24+y} 66 {26+y}Q86 {28+y} 90 {46+y}Q112 {44+y} 112 {62+y}Q110 {76+y} 92 {76+y}Z',c)
def leaf(c,d,x,y,a): return f'<g transform="translate({x} {y}) rotate({a})">'+pt('M0 0Q-22 -18 0 -50Q22 -18 0 0Z',c)+f'<path d="M0 -4L0 -36" stroke="{d}" stroke-width="4"/></g>'
def star(x,y,r,c,w=5): return pt('M'+'L'.join(f'{x+q*math.sin(i*math.pi/4):.1f} {y-q*math.cos(i*math.pi/4):.1f}' for i in range(8) for q in [r if i%2==0 else r*.36])+'Z',c,w)
def drop(x,y,c): return pt(f'M{x} {y}Q{x+12} {y+18} {x} {y+24}Q{x-12} {y+18} {x} {y}Z',c,4)
G={
 'Impedimenta':lambda a,d,k:man('#6d6a66')+ln('M22 78Q64 98 106 78',a,7)+ln('M26 98Q64 118 102 98',a,7),
 'Diffindo':lambda a,d,k:pt('M20 104Q30 36 108 18Q66 52 58 80Q44 84 20 104Z',a)+f'<path d="M34 90Q46 48 88 30Q58 54 50 76Z" fill="{k}"/>',
 'Incendio':lambda a,d,k:flame(a,'#f7d774'),
 'Silencio':lambda a,d,k:pt('M24 34Q64 14 104 34Q114 66 92 82L72 86L58 108L54 86Q22 86 18 62Q18 44 24 34Z',k)+ln('M34 34L92 82','#b0483c',9),
 'Confringo':lambda a,d,k:pt('M'+'L'.join(f'{64+r*math.sin(i*math.pi/9):.1f} {64-r*math.cos(i*math.pi/9):.1f}' for i in range(18) for r in [52 if i%2==0 else 30])+'Z',a)+ci(64,64,17,'#f7d774',0),
 'Incarcerous':lambda a,d,k:man('#6d6a66')+ln('M36 72L92 82',a,8)+ln('M34 92L94 100',a,8),
 'Stupefy':lambda a,d,k:man('#6d6a66',0,8,.92)+star(30,30,17,a,4)+star(98,30,17,a,4),
 'Expelliarmus':lambda a,d,k:ln('M30 100L78 52','#8a6240',9)+star(92,36,26,a),
 'Protego':lambda a,d,k:shield(a,k),
 'ProtegoTotalum':lambda a,d,k:pt('M14 96Q14 26 64 26Q114 26 114 96Z',a)+f'<path d="M28 88Q30 42 62 40Q40 54 40 88Z" fill="{k}"/>'+pt('M44 96L44 72L64 56L84 72L84 96Z','#9c8a6e'),
 'Episkey':lambda a,d,k:pt('M50 22H78V50H106V78H78V106H50V78H22V50H50Z',a)+f'<path d="M57 30H64V57H30V64" fill="none" stroke="{k}" stroke-width="5"/>',
 'Ferula':lambda a,d,k:pt('M30 40a12 12 0 1 1 14 -14L98 80a12 12 0 1 1 -6 18a12 12 0 1 1 -16 -4L24 48Z','#efe9da')+ln('M46 74L74 46',a,10)+ln('M60 88L88 60',a,10),
 'VulneraSanentur':lambda a,d,k:pt('M64 108Q14 74 20 44Q30 20 54 28Q62 32 64 42Q66 32 74 28Q98 20 108 44Q114 74 64 108Z',a)+ln('M44 62H84',k,5)+ln('M52 52V72M64 52V72M76 52V72',k,3),
 'MagicusExtremos':lambda a,d,k:man('#5b6b86',-24,16,.66)+man('#5b6b86',24,16,.66)+pt('M64 10L92 42H76V66H52V42H36Z',a),
 'Obliviate':lambda a,d,k:pt('M34 104V84Q18 70 22 46Q30 16 66 18Q102 22 102 54Q104 62 112 72L102 78V92H84V104Z',SKIN)+ln('M50 50Q62 34 74 48Q84 62 66 68Q54 70 58 58',a,6),
 'Somnium':lambda a,d,k:pt('M80 18Q40 30 44 70Q52 104 96 98Q72 118 44 106Q14 88 20 54Q32 18 80 18Z',a)+ln('M74 44H98L76 70H100',k,6),
 'Lumos':lambda a,d,k:ln('M26 108L64 66','#8a6240',9)+star(80,48,38,a)+ci(80,48,9,'#ffffff',0),
 'Glacius':lambda a,d,k:pt('M64 10L94 44L84 112H44L34 44Z',a)+f'<path d="M64 20L54 48L62 104H50L42 46Z" fill="{k}"/>',
 'BluebellFlames':lambda a,d,k:flame(a,k),
 'Apparition':lambda a,d,k:ln('M100 58Q96 24 62 24Q26 28 26 64Q30 98 62 98Q88 94 86 68Q80 50 62 52Q48 58 54 72',a,9),
 'CheckingCharm':lambda a,d,k:ln('M82 82L106 108','#8a6240',10)+ci(54,54,34,'#cfe0e6',6)+star(54,54,20,a,0),
 'Reparo':lambda a,d,k:pt('M26 34H102L92 104H36Z',a)+ln('M60 34L70 56L56 76L66 104',k,4),
 'Meteolojinx':lambda a,d,k:cloud('#8e979c',-8)+drop(38,78,a)+drop(64,86,a)+drop(90,78,a),
 'Scourgify':lambda a,d,k:ci(50,72,30,a)+ci(88,48,20,a)+ci(84,92,14,a)+f'<path d="M34 66Q38 54 48 52" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>',
 'Nebulus':lambda a,d,k:ln('M22 40H86',a,10)+ln('M40 64H108',a,10)+ln('M22 88H82',a,10),
 'Celescere':lambda a,d,k:pt('M16 104V56Q64 -8 112 56V104Z','#cfe0dc')+leaf(a,d,54,100,-28)+leaf(a,d,74,100,28),
 'Herbivicus':lambda a,d,k:ln('M64 112V50',d,6)+leaf(a,d,62,96,-58)+leaf(a,d,66,82,58)+leaf(a,d,64,60,0),
 'Alohomora':lambda a,d,k:ln('M44 58V40Q46 18 66 20Q86 22 86 36','#9aa0a3',8)+pt('M28 58H100V110H28Z',a)+ci(64,78,8,O,0)+f'<path d="M60 78H68V98H60Z" fill="{O}"/>',
 'Imperio':lambda a,d,k:man('#6d6a66',0,16,.84)+ln('M30 12L46 74M98 12L82 74M64 8V32',a,4),
 'Sectumsempra':lambda a,d,k:ln('M26 88L66 20',a,9)+ln('M44 104L86 28',a,9)+ln('M66 110L104 46',a,9),
 'Crucio':lambda a,d,k:man('#6d6a66',0,10,.9)+ln('M94 10L72 42L90 54L66 92',a,7),
 'AvadaKedavra':lambda a,d,k:pt('M64 14Q108 16 106 62Q104 78 90 84V106H38V84Q24 78 22 62Q20 16 64 14Z',a)+f'<ellipse cx="46" cy="60" rx="12" ry="14" fill="{O}"/><ellipse cx="82" cy="60" rx="12" ry="14" fill="{O}"/><path d="M64 72L58 84H70Z" fill="{O}"/>',
 'PiertotumLocomotor':lambda a,d,k:pt('M42 22Q64 8 86 22V50H42Z',a)+f'<path d="M52 34H76V41H52Z" fill="{O}"/>'+pt('M28 110V68Q30 50 64 50Q98 50 100 68V110Z',a)+ln('M64 60V104',d,5)}
def icon(n): return G[n](*SP[n])
# ---------------------------------------------------------------- 구역, 책, 펜시브, 파수병
def ring(c,k): return f'<circle cx="128" cy="128" r="120" fill="{c}" opacity=".16"/><circle cx="128" cy="128" r="118" fill="none" stroke="{c}" stroke-width="4" opacity=".6"/>'+''.join(f'<path d="{k}" transform="rotate({a} 128 128)" fill="none" stroke="{c}" stroke-width="6" stroke-linecap="round" opacity=".5"/>' for a in range(0,360,60))
def book(c,m): return f'<g transform="scale(.5)">'+pt('M26 24L92 14Q104 14 104 26V96L40 110Q26 110 26 96Z',c)+pt('M34 98L104 86V96L42 110Q32 108 34 98Z','#e2d8bd',4)+m+'</g>'
def pensieve(): return pt('M52 74L44 112H84L76 74Z','#8d8f92')+pt('M12 50Q14 86 64 88Q114 86 116 50Z','#a3a5a8')+f'<ellipse cx="64" cy="48" rx="52" ry="22" fill="#a3a5a8" stroke="{O}" stroke-width="5"/><ellipse cx="64" cy="48" rx="41" ry="15" fill="#b9d3e4"/><path d="M40 50Q52 38 66 48Q78 56 90 46" fill="none" stroke="#eef6fb" stroke-width="4" stroke-linecap="round"/>'
def sentinel(v):
    a,d='#a8a498','#7d796e'; body=pt('M36 104Q30 56 64 54Q98 56 92 104Q64 114 36 104Z',a) if v!='E' else pt('M44 104Q40 56 64 54Q88 56 84 104Q64 112 44 104Z',a)
    head=pt('M44 22Q64 8 84 22V52Q64 62 44 52Z',a) if v!='E' else pt('M46 22Q66 8 84 24V50Q66 60 46 52Z',a)
    slit={'S':f'<path d="M50 32H78V39H50Z" fill="{O}"/>','E':f'<path d="M68 32H84V39H68Z" fill="{O}"/>','N':''}[v]
    arm=pt('M34 66Q22 80 30 98L42 94Z',d,4)+pt('M94 66Q106 80 98 98L86 94Z',d,4) if v!='E' else pt('M58 66Q50 82 58 100L72 98Q74 80 70 66Z',d,4)
    seam=f'<path d="M64 62V104" stroke="{d}" stroke-width="4"/>' if v=='S' else ''
    return (arm+body if v!='E' else body+arm)+seam+head+slit
def charge(n): return soft(n,64,64,56,.8)+f'<circle cx="64" cy="64" r="15" fill="{SP[n][2]}"/>'
def impact(n):
    q=[(64+r*math.cos(i*math.pi/6),64+r*math.sin(i*math.pi/6)) for i in range(12) for r in [50 if i%2 else 25]]; f=lambda k:'M'+'L'.join(f'{64+(x-64)*k:.1f} {64+(y-64)*k:.1f}' for x,y in q)+'Z'
    return f'<path d="{f(1)}" fill="{SP[n][0]}"/><path d="{f(.55)}" fill="{SP[n][2]}"/>'
def textures():
    L=[('WW/Item/Wand_Duelling',64,64,wand()),('WW/Item/Wand_Cursed',64,64,wand('#3d363c','#a9a7a2','#5d545c')),
       ('WW/Item/Book_Dark',64,64,book('#3a2b35',star(62,58,18,'#a9222e',4))),('WW/Item/Book_Ancient',64,64,book('#6b5a3c',star(62,58,18,'#cbb98a',4))),
       ('WW/Building/Pensieve',128,128,pensieve()),('WW/Field/Grow',256,256,ring('#8cc25a','M128 40V22M128 34L118 24M128 34L138 24')),
       ('WW/Field/Ice',64,64,f'<g transform="scale(.5)">{icon("Glacius")}</g>'),('WW/Field/Flame',64,64,f'<g transform="scale(.5)">{icon("BluebellFlames")}</g>'),
       ('WW/Field/Dome',64,64,f'<g transform="scale(.5)">{ci(64,72,30,"#8d8f92")+star(64,72,20,"#7fb0e0",0)}</g>')]
    L+=[(f'WW/Animal/Sentinel_{d}',128,128,sentinel(v)) for v,d in(('S','south'),('E','east'),('N','north'))]
    L+=[(f'WW/UI/{n}',128,128,icon(n)) for n in SD.S]
    for n in BOLT+['Wand']:
        L+=[(f'WW/Projectile/{n}',64,64 if n=='Wand' else 128,bolt(n)),(f'WW/Mote/{n}_Impact',128,128,impact(n))]
        if n!='Wand': L.append((f'WW/Mote/{n}_Charge',128,128,charge(n)))
    return L
if __name__=='__main__': print(BW.render(textures(),BW.TEX))
