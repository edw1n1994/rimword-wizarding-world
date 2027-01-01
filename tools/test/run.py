"""모드 빌드와 검사. 사용: python tools/test/run.py [build|defs|logic]  (생략하면 모두)
실패가 있으면 종료 코드가 1이다. 중간 파일은 임시 폴더의 ww_test에만 만든다."""
import os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); P=os.path.dirname(os.path.dirname(H)); sys.path.insert(0,os.path.dirname(H)); import ww_env as E
O=os.path.join(tempfile.gettempdir(),'ww_test').replace('\\','/'); MOD=P+'/WizardingWorld'
ENV=dict(os.environ,DOTNET_CLI_UI_LANGUAGE='en',DOTNET_CLI_TELEMETRY_OPTOUT='1')
if os.path.dirname(E.DOTNET): ENV['DOTNET_ROOT']=os.path.dirname(E.DOTNET)
def sh(*a):
    r=subprocess.run([E.DOTNET,*a],env=ENV,stdout=subprocess.PIPE,stderr=subprocess.STDOUT); return r.returncode,r.stdout.decode('utf-8','replace')
def build(proj,name,out=None):
    c,t=sh('build',proj,'-c','Release','-nologo','-v','q',f'-p:BaseIntermediateOutputPath={O}/obj_{name}/',f'-p:GameDir={E.BIN}',f'-p:HarmonyDll={E.HARMONY}',*(['-o',out] if out else []))
    L=sorted({l.strip() for l in t.splitlines() if re.search('error|warning CS|Elapsed',l)}); return c,'\n'.join(L[:40])+'\n'
def mod(): return build(MOD+'/Source/Magic/WizardingWorld.csproj','mod')
def then(proj,name,out,*args):
    c,t=build(proj,name,out)
    if c: return c,t
    c,u=sh(*args); return c,t+u
def defs(): return then(H+'/defs/api.csproj','defs',O+'/defs',O+'/defs/api.dll',E.BIN,MOD,E.CORE)
def logic():
    g=O+'/logic'
    for d in('game/Data/Core','game/Mods','game/app','save/Config'): os.makedirs(f'{g}/{d}',exist_ok=True)
    shutil.copytree(E.GAME+'/Data/Core/About',g+'/game/Data/Core/About',dirs_exist_ok=True); shutil.copy(H+'/logic/ModsConfig.xml',g+'/save/Config/')
    return then(H+'/logic/logic.csproj','logic',O+'/logicbin',O+'/logicbin/logic.dll',E.BIN,MOD+'/Defs/WW_Spells.xml',E.HARMONY,g)
def main(w):
    for n,p in(('게임',E.BIN+'/Assembly-CSharp.dll'),('Harmony 1.7',E.HARMONY)):
        if not os.path.exists(p): print(n,'없음:',p); return 1
    bad=False
    def show(n,r):
        nonlocal bad; bad|=r[0]!=0; print(f'== {n}'+(' 실패' if r[0] else '')); print(r[1].rstrip(),flush=True)
    if w in('all','build'):
        show('build',mod())
        if bad: return 1   # 옛 DLL로 검사하지 않는다
    with ThreadPoolExecutor() as ex:   # 서로 독립이므로 동시에 돌린다
        for n,j in [(n,ex.submit(f)) for n,f in(('defs',defs),('logic',logic)) if w in('all',n)]: show(n,j.result())
    return int(bad)
if __name__=='__main__':
    sys.stdout.reconfigure(errors='replace'); w=sys.argv[1] if len(sys.argv)>1 else 'all'
    sys.exit(main(w) if w in('all','build','defs','logic') else __doc__)
