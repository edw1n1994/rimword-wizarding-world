"""WizardingWorld 텍스처 검사: 빈 그림, 테두리에 닿아 잘린 그림, 방향별 누락."""
import glob,os,sys
from concurrent.futures import ProcessPoolExecutor
import build_forest as F
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../WizardingWorld/Textures/WW')
def chk(p):
    p=p.replace(os.sep,'/')
    if '/Terrain/' in p or '/Wall/' in p or '/Door/' in p: return None
    w,h,c,r=F.read(p); a=lambda x,y:r[y][x*c+3]>60; n=sum(a(x,y) for y in range(0,h,4) for x in range(0,w,4))
    if n<4: return p,'빈 그림'
    if any(a(x,0) or a(x,h-1) for x in range(w)) or any(a(0,y) or a(w-1,y) for y in range(h)): return p,'잘림'
if __name__=='__main__':
    L=glob.glob(T+'/**/*.png',recursive=True)
    with ProcessPoolExecutor(8) as ex: B=[b for b in ex.map(chk,L,chunksize=20) if b]
    S=set(L); miss=[p for p in L if p.endswith('_south.png') and any(p.replace('_south',q) not in S for q in('_east','_north'))]
    print(len(L),'장, 문제',len(B),'방향 누락',len(miss)); [print(os.path.relpath(p,T),m) for p,m in B[:40]]
