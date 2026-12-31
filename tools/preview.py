import sys,os,subprocess; sys.path.insert(0,os.path.dirname(__file__)); import forest_art as A
W,H=1500,1300; s=f'<rect width="{W}" height="{H}" fill="#55584a"/>'
g=lambda x,y,k,a:f'<g transform="translate({x} {y}) scale({k})">{a}</g>'
for j,f in enumerate(A.TREES.values()):
    for v in range(3): s+=g(10+(j*3+v)%6*248,10+(j*3+v)//6*250,1.9,f(v))
for j,f in enumerate(A.SMALL.values()):
    for v in range(2): s+=g(10+(j*2+v)*123,520,1.8,f(v))
x=10
for f,w,h in A.OBJ.values(): s+=g(x,660,1.7,f(0)); x+=w*64*1.7+60
for j,k in enumerate(list(A.TERR.values())+['world']): s+=f'<svg x="{10+j*297}" y="920" width="290" height="360" viewBox="256 256 290 360"><g>{A.terrain(k)}</g>'+f'<g transform="translate(512 0)">{A.terrain(k)}</g><g transform="translate(0 512)">{A.terrain(k)}</g><g transform="translate(512 512)">{A.terrain(k)}</g></svg>'
o=sys.argv[1]; open(o+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{s}</svg>')
subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--hide-scrollbars',f'--window-size={W},{H}',f'--screenshot={o}.png','file://'+o+'.svg'],check=True,capture_output=True)
