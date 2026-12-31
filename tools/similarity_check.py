"""에셋 점검: 변형끼리의 실루엣 겹침(IoU), 이미지 경계에서 잘린 그림, 지형 명도 10~90백분위와 이음매."""
import os,sys,glob
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import build_forest as B
def sil(p): w,h,c,r=B.read(p); return w,h,{(x,y) for y in range(h) for x in range(w) if r[y][x*c+3]>=128}
def thing(d):
    fs=sorted(glob.glob(d+'/*.png')); a=[sil(f) for f in fs]; iou=[len(a[i][2]&a[j][2])/len(a[i][2]|a[j][2]) for i,j in ((0,1),(0,2),(1,2))]
    cut=[os.path.basename(f)[-5] for f,(w,h,s) in zip(fs,a) if any(x in(0,w-1) or y==0 for x,y in s)]
    return f'{os.path.basename(d):14}'+' '.join(f'{v*100:5.1f}%' for v in iou)+(f'  경계에서 잘림: {",".join(cut)}' if cut else '')
def terr(p):
    w,h,c,r=B.read(p); L=sorted((max(q)+min(q))/5.1 for y in range(0,h,3) for x in range(0,w,3) for q in (r[y][x*c:x*c+3],)); n=len(L); d=lambda a,b:sum(abs(i-j) for i,j in zip(a,b))/len(a)
    return f'{os.path.basename(p):22} 명도 {L[n//10]:.0f}~{L[n*9//10]:.0f} 중앙 {L[n//2]:.0f}  이음매 차이 {d(r[0],r[h-1]):.1f} (안쪽 이웃 줄 {d(r[500],r[501]):.1f})'
if __name__=='__main__':
    T=B.TEX
    with ProcessPoolExecutor(6) as ex:
        a=ex.map(thing,sorted(glob.glob(T+'/Things/*/*'))); b=ex.map(terr,sorted(glob.glob(T+'/Terrain/Surfaces/*.png'))+sys.argv[1:]); print(*a,*b,sep='\n')
