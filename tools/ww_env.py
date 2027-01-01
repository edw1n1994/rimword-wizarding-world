"""운영체제마다 다른 위치와 Chrome 실행을 한곳에 모은다. 환경 변수 RIMWORLD_DIR, HARMONY_DLL, CHROME, DOTNET으로 바꿀 수 있다."""
import os,pathlib,re,shutil,subprocess,sys,tempfile
WIN=sys.platform=='win32'
def first(L): return next((p for p in L if p and os.path.exists(p)),L[-1])
def steam_libraries():
    """Windows의 Steam 라이브러리 폴더들. 게임이 다른 드라이브에 있을 수 있다."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam') as k: root=winreg.QueryValueEx(k,'SteamPath')[0]
    except OSError: root='C:/Program Files (x86)/Steam'
    try: L=re.findall(r'"path"\s+"([^"]+)"',open(root+'/steamapps/libraryfolders.vdf',encoding='utf-8').read())
    except OSError: L=[]
    return [p.replace('\\\\','/') for p in L]+[root]
if WIN:
    GAME=os.environ.get('RIMWORLD_DIR') or first([p+'/steamapps/common/RimWorld' for p in steam_libraries()]); BIN=GAME
    CHROME=os.environ.get('CHROME') or first([os.environ.get(v,'')+'/Google/Chrome/Application/chrome.exe' for v in('LOCALAPPDATA','ProgramFiles(x86)','ProgramFiles')])
else:
    GAME=os.environ.get('RIMWORLD_DIR') or os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/RimWorld'); BIN=GAME+'/RimWorld.app/Contents/MacOS'
    CHROME=os.environ.get('CHROME') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CORE=GAME+'/Data/Core/Defs'
HARMONY=os.environ.get('HARMONY_DLL') or os.path.normpath(GAME+'/../../workshop/content/294100/2009463077/1.7/Assemblies/0Harmony.dll')
DOTNET=os.environ.get('DOTNET') or first([os.path.expanduser('~/.dotnet/dotnet'+('.exe' if WIN else '')),shutil.which('dotnet') or 'dotnet'])
def url(p): return pathlib.Path(os.path.abspath(p)).as_uri()
def chrome(*args,**kw):
    """화면 없는 Chrome. Windows에서는 열려 있는 Chrome과 섞이지 않게 임시 프로필을 쓴다."""
    t=tempfile.mkdtemp() if WIN else None
    try: return subprocess.run([CHROME,'--headless','--disable-gpu',*([f'--user-data-dir={t}','--no-first-run'] if t else []),*args],**kw)
    finally:
        if t: shutil.rmtree(t,ignore_errors=True)
