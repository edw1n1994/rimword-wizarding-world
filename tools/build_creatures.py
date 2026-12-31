"""생물 81종, 용 10품종, 종족 4종의 텍스처를 WizardingWorld 폴더에 만든다. Def는 만들지 않는다(문서 1장 기준)."""
import creature_art as C, build_wizard as W
V={'S':'south','E':'east','N':'north'}
def items():
    L=[(f'WW/Animal/{n}/{n}_{V[v]}',128,128,f(v)) for n,k,z,d,f in C.L if n!='Dragon' for v in 'SEN']+[(f'WW/Animal/Dragon/{n}_{V[v]}',128,128,f(v)) for n,(k,f) in C.DR.items() for v in 'SEN']
    for n in C.RACES:
        for part in ('Body','Cloth','Head'):
            for v in 'SEN': L.append((f'WW/Race/{n}/{n}_{part}_{V[v]}',128,128,C.cent_part(v,part) if n=='Centaur' else C.RACES[n][2][part](v)))
    return L
if __name__=='__main__': print('텍스처',W.render(items(),W.TEX))
