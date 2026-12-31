"""주문 33종과 거기에 딸린 정의(특성, 연구, 펜시브, 마법서, 구역, 파수병), 지팡이 2종. 수치 원본은 spell_data.py다.
만들기: python3 tools/build_spells.py   (코드는 WizardingWorld/Source/Magic)"""
import os,xml.etree.ElementTree as ET
from build_wizard import el,write
import spell_data as SD
NS='WizardingWorld.'
def D(tag,parent=None,**k):
    e=ET.Element(tag,{'ParentName':parent} if parent else {}); [e.append(el(a,b)) for a,b in k.items()]; return e
g=lambda t,sz=None,sh=None:{'texPath':t,'graphicClass':'Graphic_Single',**({'shaderType':sh} if sh else {}),**({'drawSize':sz} if sz else {})}
num=lambda v:f'{v:g}'
def flash(n,sc):
    return [D('FleckDef','FleckBase',defName=f'WW_Fleck_{n}_Impact',altitudeLayer='MoteOverhead',solidTime=.04,fadeOutTime=.12,growthRate=1.5,graphicData=g(f'WW/Mote/{n}_Impact',None,'MoteGlow')),
        D('EffecterDef',defName='WW_Effecter_'+n,children=[el('li',dict(subEffecterClass='SubEffecter_SprayerTriggered',fleckDef=f'WW_Fleck_{n}_Impact',burstCount='1~1',scale=sc))])]
def cap(c,setmax=None,offset=None): return el('li',dict(capacity=c,**({'setMax':setmax} if setmax is not None else {}),**({'offset':offset} if offset is not None else {})))
def hediff(n,ko,ds,col,stages,comps=(),bad=True,time=True,mx=3):
    c=[('HediffCompProperties_Disappears',{'disappearsAfterTicks':'600~600','showRemainingTime':'true'})]+list(comps)
    return D('HediffDef',defName='WW_Hediff_'+n,label=ko,description=ds,hediffClass='HediffWithComps',defaultLabelColor=col,initialSeverity=1,maxSeverity=mx,isBad='true' if bad else 'false',comps=c,stages=[el('li',x) for x in stages])
slow=lambda k,m,f:dict(minSeverity=k,label=f'{k}단계',capMods=[cap('Moving',offset=-m)],statFactors=dict(MeleeCooldownFactor=f,RangedCooldownFactor=f,AimingDelayFactor=f))
def support():
    o=[D('DamageDef',defName='WW_Damage_Curse',label='저주',workerClass='DamageWorker_AddInjury',externalViolence='true',deathMessage='{0}이(가) 저주로 죽었습니다.',hediff='Bruise',defaultDamage=10,harmsHealth='true',makesBlood='false'),
       hediff('Impedimenta','임페디멘타','몸이 물속에 잠긴 듯 느려진다.','(0.37, 0.66, 0.79)',[slow(1,.3,1.3),slow(2,.45,1.5),slow(3,.6,1.8)]),
       hediff('Silencio','사일렌시오','목소리가 나오지 않아 주문을 외울 수 없다.','(0.5, 0.56, 0.71)',[dict(capMods=[cap('Talking',setmax=0)])]),
       hediff('Incarcerous','인카르세러스','밧줄에 온몸이 묶여 움직일 수 없다.','(0.69, 0.54, 0.33)',[dict(capMods=[cap('Moving',setmax=0),cap('Manipulation',setmax=0)])]),
       hediff('Somnium','Somnium','마법으로 깊이 잠들었다.','(0.54, 0.5, 0.77)',[dict(capMods=[cap('Consciousness',setmax=.1)])]),
       hediff('Crucio','크루시오의 고통','고문 저주가 일으키는 극심한 고통.','(0.77, 0.35, 0.78)',[dict(minSeverity=k,label=f'{k}단계',painOffset=v) for k,v in((1,.5),(2,.7),(3,.9))]),
       hediff('Ferula','페룰라','부목과 붕대가 뼈를 빠르게 붙인다.','(0.89, 0.84, 0.71)',[{}],[(NS+'HediffCompProperties_Ferula',{})],bad=False,mx=100),
       hediff('MagicusExtremos','Magicus Extremos','마법 레벨이 잠시 올랐다.','(0.88, 0.72, 0.29)',[dict(minSeverity=k,label=f'+{k}') for k in(1,2,3)],bad=False),
       hediff('Imperio','임페리오','다른 사람의 뜻대로 움직이고 있다.','(0.79, 0.71, 0.29)',[{}],[(NS+'HediffCompProperties_Imperio',{})])]
    F=lambda n,ko,ds,ext,gd=None,alt='Floor',comps=None:D('ThingDef','EtherealThingBase',defName='WW_Field_'+n,label=ko,description=ds,thingClass=NS+'SpellField',tickerType='Normal',altitudeLayer=alt,selectable='true',drawerType='RealtimeOnly',**({'graphicData':gd} if gd else {}),**({'comps':comps} if comps else {}),modExtensions=[(NS+'FieldExt',ext)])
    lit=lambda r,c:[('CompProperties_Glower',{'glowRadius':r,'glowColor':c})]
    o+=[F('Grow','Celescere 구역','온실 작물이 빨리 자라는 구역.',dict(kind='Grow',scaleToRadius='true'),g('WW/Field/Grow',None,'Transparent'),'FloorCoverings'),
        F('Ice','마법 얼음','주변을 차갑게 하는 얼음. 녹지 않는다.',dict(kind='Heat',minTemp=-20),g('WW/Field/Ice','(1,1)'),'Building'),
        F('Flame','푸른 불꽃','주변을 덥히는 불꽃. 번지지 않는다.',dict(kind='Heat',maxTemp=28),g('WW/Field/Flame','(1,1)'),'Building',lit(6,'(110,150,225,0)')),
        F('Light','루모스의 빛','시전자를 따라다니는 빛.',dict(kind='Light'),comps=lit(6,'(244,236,192,0)'))]
    t=SD.S['ProtegoTotalum']['tiers']
    for i,q in enumerate(t,1):
        o.append(D('ThingDef','BuildingBase',defName=f'WW_ProtegoTotalum_{i}',label='프로테고 토탈룸',description='밖에서 날아오는 투사체를 막는 보호 구역.',thingClass='Building',altitudeLayer='Building',passability='Standable',useHitPoints='false',tickerType='Normal',drawerType='RealtimeOnly',selectable='true',rotatable='false',destroyable='true',graphicData=g('WW/Field/Dome','(1,1)'),
            building=dict(isInert='true',deconstructible='false',claimable='false'),comps=[('CompProperties_Lifespan',dict(lifespanTicks=int(q['duration']*60))),
              ('CompProperties_ProjectileInterceptor',dict(radius=num(q['radius']),interceptGroundProjectiles='true',interceptAirProjectiles='true',hitPoints=int(q['power']),rechargeHitPointsIntervalTicks=999999,color='(0.5, 0.69, 0.88)',minAlpha=.2,drawWithNoSelection='true',alwaysShowHitpointsGizmo='true'))]))
    for n,ko,w,ds in(('Rain','마법 소나기','Rain','메텔로징크스가 부른 비가 내린다.'),('Fog','마법 안개','Fog','Nebulus가 부른 안개가 끼었다.')):
        o.append(D('GameConditionDef',defName='WW_Condition_'+n,label=ko,description=ds,conditionClass='GameCondition_ForceWeather',weatherDef=w,endMessage=ko+'이(가) 걷혔습니다.',canBePermanent='false'))
    # 마법 기술. 캐릭터 창의 기술 목록 맨 아래에 나온다. 재능이 없는 사람에게 막는 일은 MagicSkill.cs가 한다
    o.append(D('SkillDef',defName='WW_Skill_Magic',skillLabel='마법',description='주문의 위력과 성공률. 주문을 외우면 오르고, 쓰지 않아도 떨어지지 않는다. 마법 재능이 있어야 배울 수 있다.',neverDisabledBasedOnWorkTypes='true',listOrder=5,
        generalRules=dict(rulesStrings=['subject->'+x for x in('마법','주문','지팡이 다루기','변신술','보호 마법','치유 주문')])))
    # 마법 재능
    o.append(D('TraitDef',defName='WW_Trait_Magical',commonality=1,degreeDatas=[el('li',dict(label='마법 재능',labelFemale='마녀',labelMale='마법사',description='{PAWN_nameDef}은(는) 마법을 쓸 수 있다. 주문을 외우면 마법 기술이 오른다.'))]))
    # 연구
    o.append(D('ResearchTabDef',defName='WW_ResearchTab',label='마법',generalTitle='마법 연구',generalDescription='주문과 마법 가구를 해금하는 연구.'))
    for k,(ko,cost,pre,b,tl,(x,y),ds) in SD.RESEARCH.items():
        o.append(D('ResearchProjectDef',defName='WW_R_'+k,label=ko,description=ds,baseCost=cost,techLevel=tl,tab='WW_ResearchTab',researchViewX=x,researchViewY=y,**({'prerequisites':['WW_R_'+p for p in pre]} if pre else {}),
            **({'requiredResearchBuilding':'WW_Study_SpellDesk'} if b else {}),**({'requiredResearchFacilities':['WW_Study_Pensieve']} if b==2 else {}),
            customUnlockTexts=[s['ko'] for s in SD.S.values() if s['research'] and s['research'][-1]==k]))
    o.append(D('ThingDef','FurnitureBase',defName='WW_Study_Pensieve',label='펜시브',description='기억을 담아 들여다보는 돌 대야. 주문 연구대 가까이에 두면 심화 마법학을 연구할 수 있다.',altitudeLayer='Building',passability='PassThroughOnly',pathCost=42,fillPercent=.4,designationCategory='Production',graphicData=g('WW/Building/Pensieve','(1.3,1.3)'),rotatable='false',size='(1,1)',costList={'BlocksGranite':40,'Silver':60},
        statBases=dict(MaxHitPoints=200,WorkToBuild=4000,Mass=40,Flammability=0,Beauty=8),researchPrerequisites=['WW_R_General'],comps=[('CompProperties_Facility',dict(maxSimultaneous=1,maxDistance=8,statOffsets=dict(ResearchSpeedFactor=.1)))]))
    # 서적으로만 배우는 주문(향후 추가). spell_data.py에서 book=1을 주면 책이 생긴다
    for k,s in SD.S.items():
        if not s['book']: continue
        dk=s['stage']=='d'
        o.append(D('ThingDef','ResourceBase',defName='WW_Book_'+k,label=f'마법서: {s["ko"]}',description=f'{s["ko"]}을(를) 익힐 수 있는 책. 한 번 읽으면 사라진다.',thingClass='ThingWithComps',techLevel='Medieval',thingCategories=['Artifacts'],tradeTags=['ExoticMisc'],stackLimit=1,tradeNeverStack='true',useHitPoints='true',drawGUIOverlay='false',graphicData=g('WW/Item/Book_'+('Dark' if dk else 'Ancient')),
            statBases=dict(MarketValue=1600 if dk else 2000,MaxHitPoints=80,Mass=1,Flammability=1),
            comps=[('CompProperties_Usable',dict(useJob='UseItem',useLabel='읽기',useDuration=600,showUseGizmo='true')),(NS+'CompProperties_LearnSpell',dict(spell='WW_Spell_'+k)),('CompProperties_UseEffectDestroySelf',{}),(NS+'CompProperties_Unidentified',dict(hiddenLabel='미확인 '+('금서' if dk else '고대 마법서')))]))
    # 파수병
    o+=[D('FleshTypeDef',defName='WW_Flesh_Stone',corpseCategory='CorpsesAnimal',damageEffecter='Damage_HitMechanoid',isOrganic='false'),
        D('ThingDef','BasePawn',defName='WW_Sentinel',label='돌 파수병',description='주문으로 깨어난 석상. 정한 자리를 지킨다.',soundImpactDefault='BulletImpact_Metal',tradeability='None',
          statBases=dict(MarketValue=0,Mass=200,MoveSpeed=2.8,Flammability=0,ComfyTemperatureMin=-200,ComfyTemperatureMax=400,MeatAmount=0,LeatherAmount=0,ArmorRating_Blunt=.35,ArmorRating_Sharp=.55,ArmorRating_Heat=1,PsychicSensitivity=0,ToxicResistance=1),
          tools=[el('li',dict(label='돌주먹',capacities=['Blunt'],power=17,cooldownTime=2.4,linkedBodyPartsGroup=x,alwaysTreatAsWeapon='true')) for x in('LeftHand','RightHand')],
          race=dict(body='Lancer',fleshType='WW_Flesh_Stone',intelligence='ToolUser',thinkTreeMain='Mechanoid',needsRest='false',hasGenders='false',foodType='None',baseBodySize=1.6,baseHealthScale=1.4,lifeExpectancy=2500,bloodDef='Filth_RubbleRock',lifeStageAges=[el('li',dict(minAge=0,soundWounded='Pawn_Mech_Scyther_Wounded',soundDeath='Pawn_Mech_Scyther_Death',soundCall='Pawn_Mech_Scyther_Call',**{'def':'MechanoidFullyFormed'}))]),
          comps=[(NS+'CompProperties_Sentinel',{})]),
        D('PawnKindDef',defName='WW_Sentinel',label='돌 파수병',race='WW_Sentinel',combatPower=90,defaultFactionDef='PlayerColony',canStrip='false',lifeStages=[el('li',{'bodyGraphicData':dict(texPath='WW/Animal/Sentinel',graphicClass='Graphic_Multi',drawSize='(1.9,1.9)')})])]
    return o
TP={'pawn':dict(canTargetPawns=1,canTargetSelf=0),'ally':dict(canTargetPawns=1,canTargetSelf=1,canTargetMechs=0),'self':dict(canTargetPawns=0,canTargetSelf=1),'cell':dict(canTargetPawns=0,canTargetSelf=0,canTargetLocations=1),
    'item':dict(canTargetPawns=0,canTargetItems=1,canTargetBuildings=1,mapObjectTargetsMustBeAutoAttackable=0),'door':dict(canTargetPawns=0,canTargetBuildings=1,onlyTargetDoors=1,mapObjectTargetsMustBeAutoAttackable=0)}
EFF={'Impedimenta':dict(hediff='WW_Hediff_Impedimenta'),'Diffindo':dict(damage='Cut'),'Incendio':dict(damage='Burn'),'Silencio':dict(hediff='WW_Hediff_Silencio'),'Confringo':dict(damage='Bomb'),'Incarcerous':dict(hediff='WW_Hediff_Incarcerous'),
     'ProtegoTotalum':dict(thingByTier=[f'WW_ProtegoTotalum_{i}' for i in(1,2,3)]),'Ferula':dict(hediff='WW_Hediff_Ferula'),'MagicusExtremos':dict(hediff='WW_Hediff_MagicusExtremos'),'Somnium':dict(hediff='WW_Hediff_Somnium'),
     'Lumos':dict(thing='WW_Field_Light'),'Glacius':dict(thing='WW_Field_Ice'),'BluebellFlames':dict(thing='WW_Field_Flame'),'Celescere':dict(thing='WW_Field_Grow'),'Meteolojinx':dict(condition='WW_Condition_Rain'),'Nebulus':dict(condition='WW_Condition_Fog'),
     'Imperio':dict(hediff='WW_Hediff_Imperio'),'Sectumsempra':dict(damage='Cut'),'Crucio':dict(hediff='WW_Hediff_Crucio',damage='WW_Damage_Curse'),'AvadaKedavra':dict(damage='WW_Damage_Curse'),'PiertotumLocomotor':dict(pawnKind='WW_Sentinel')}
def spells():
    o=[]; tf=lambda v:'true' if v else 'false'
    for i,(n,s) in enumerate(SD.S.items()):
        if s['bolt']:
            o+=[D('ThingDef','BaseBullet',defName='WW_Projectile_'+n,label=s['ko'],thingClass=NS+'Projectile_Spell',graphicData=g(f'WW/Projectile/{n}','(0.8,1.6)','MoteGlow'),projectile=dict(damageDef='Stun',damageAmountBase=1,speed=25,landedEffecter='WW_Effecter_'+n)),
                D('ThingDef','MoteBase',defName=f'WW_Mote_{n}_Charge',thingClass='MoteAttached',altitudeLayer='MoteOverhead',mote=dict(fadeInTime=.5,fadeOutTime=.1,solidTime=999999,needsMaintenance='True'),graphicData=g(f'WW/Mote/{n}_Charge','(0.75,0.75)','MoteGlow'))]+flash(n,'0.65~0.75')
        t=s['tiers']; self_=s['to']=='self'; c=s['combat']; atk=c and (s['vs'] or s['bolt'])   # 공격 마법: 폭력 불가 정착민이 쓸 수 없다
        vp=dict(verbClass=NS+'Verb_Spell',range=num(t[0]['range']),warmupTime=num(t[0]['cast']),muzzleFlashScale=5 if s['bolt'] else 0,soundCast='Shot_ChargeBlaster' if s['bolt'] else 'PsychicPulserCast' if 0 else None,ai_IsWeapon='false',requireLineOfSight=tf(s.get('los',1) and not self_),targetable=tf(not self_),violent=tf(atk),
            targetParams={k:tf(v) for k,v in {**dict(canTargetBuildings=0,canTargetLocations=0),**TP[s['to']]}.items()})
        if vp['soundCast'] is None: del vp['soundCast']
        if not s['bolt']: del vp['muzzleFlashScale']
        else: vp.update(aimingChargeMote=f'WW_Mote_{n}_Charge',aimingChargeMoteOffset=.8)
        if s['to']=='cell' and s['bolt']: vp['targetParams'].update(canTargetPawns='true',canTargetBuildings='true')
        ext=dict(category=s['cat'],stage=s['stage'],combat=tf(c),opposed=tf(s['vs']),unblockable=tf(s['unblock']),fromBook=tf(s['book']),**({'powerLabel':s['label']} if s['label'] else {}),
            research=['WW_R_'+r for r in s['research']],tiers=[el('li',{k:num(q[k]) for k in('level','range','cast','cooldown','mana','chance','power','duration','radius','extra') if q[k] or k in('level','range')}) for q in t])
        if not ext['research']: del ext['research']
        a=D('AbilityDef',defName='WW_Spell_'+n,label=s['ko'],description=s['desc'],abilityClass=NS+'Ability_Spell',gizmoClass=NS+'Command_Spell',iconPath='WW/UI/'+n,displayOrder=i,cooldownTicksRange=int(t[0]['cooldown']*60),targetRequired=tf(not self_),
            aiCanUse=tf(c and s['vs'] and s['stage']!='d'),ai_IsOffensive=tf(c and s['vs']),hostile=tf(c and s['vs']),casterMustBeCapableOfViolence=tf(atk),
            displayGizmoWhileUndrafted=tf(not c),disableGizmoWhileUndrafted=tf(c),showOnCharacterCard='false',showPsycastEffects='false',showCastingProgressBar=tf(not c),
            verbProperties=vp,comps=[(NS+'CompProperties_Spell',dict(effect=s['effect'],**({'projectile':'WW_Projectile_'+n} if s['bolt'] else {}),**EFF.get(n,{})))],modExtensions=[(NS+'SpellExt',ext)])
        o.append(a)
    return o
def wands():
    o=flash('Wand','0.4~0.45')
    for n,ko,ds,dmg,rng,cd,cost,mass in (('Duelling','결투용 지팡이','균형이 잘 잡힌 결투용 지팡이.',11,23,.9,{'WoodLog':10,'Silver':20},.3),('Cursed','저주 지팡이','어둠의 마법이 배어든 검은 지팡이.',14,24,1.3,{'WoodLog':10,'Silver':40},.3)):
        o+=[D('ThingDef','BaseBullet',defName='WW_Projectile_Wand_'+n,label='지팡이 불꽃',graphicData=g('WW/Projectile/Wand','(0.8,0.8)','MoteGlow'),projectile=dict(damageDef='Blunt',damageAmountBase=dmg,speed=35,landedEffecter='WW_Effecter_Wand')),
            D('ThingDef','BaseWeapon',defName='WW_Wand_'+n,label=ko,description=ds,techLevel='Medieval',graphicData=g('WW/Item/Wand_'+n),soundInteract='Bow_Small',costList=cost,thingCategories=['WeaponsRanged'],weaponClasses=['Ranged','RangedLight'],weaponTags=['WW_Wand']+(['WW_Wand_Common'] if n=='Duelling' else []),
              statBases=dict(WorkToMake=6000,Mass=mass,AccuracyTouch=.85,AccuracyShort=.8,AccuracyMedium=.65,AccuracyLong=.4,RangedWeapon_Cooldown=cd),
              recipeMaker=dict(workSpeedStat='GeneralLaborSpeed',workSkill='Crafting',effectWorking='Smith',soundWorking='Recipe_Smith',recipeUsers=['CraftingSpot'],researchPrerequisite='ComplexFurniture',skillRequirements={'Crafting':4}),
              verbs=[el('li',dict(verbClass='Verb_Shoot',hasStandardCommand='true',defaultProjectile='WW_Projectile_Wand_'+n,warmupTime=.5,range=rng,soundCast='Shot_ChargeBlaster',muzzleFlashScale=4))],
              tools=[el('li',dict(label='손잡이',capacities=['Blunt','Poke'],power=5,cooldownTime=2))])]
    return o
PATCH="""<?xml version="1.0" encoding="utf-8"?>
<Patch>
  <!-- 사람에게 마법 부품과 마법 탭을 붙인다. 재능 특성이 없으면 아무것도 보이지 않는다 -->
  <Operation Class="PatchOperationAdd"><xpath>Defs/ThingDef[defName="Human"]/comps</xpath><value><li Class="WizardingWorld.CompProperties_Magic" /></value></Operation>
  <Operation Class="PatchOperationAdd"><xpath>Defs/ThingDef[@Name="BasePawn"]/inspectorTabs</xpath><value><li>WizardingWorld.ITab_Pawn_Magic</li></value></Operation>
  <Operation Class="PatchOperationAdd"><xpath>Defs/ThingDef[defName="WW_Study_SpellDesk"]/comps</xpath><value><li Class="CompProperties_AffectedByFacilities"><linkableFacilities><li>WW_Study_Pensieve</li></linkableFacilities></li></value></Operation>
  <Operation Class="PatchOperationAdd"><xpath>Defs/PawnKindDef[defName="WW_ShabbyWizard" or defName="WW_Apprentice" or defName="WW_Herbalist"]</xpath><value><forcedTraits><WW_Trait_Magical>0</WW_Trait_Magical></forcedTraits><weaponTags><li>WW_Wand_Common</li></weaponTags><weaponMoney>500~500</weaponMoney></value></Operation>
</Patch>
"""
if __name__=='__main__':
    H='<?xml version="1.0" encoding="utf-8"?>\n'
    for f,L in(('WW_Spells',spells()+wands()),('WW_Magic',support())):
        r=ET.Element('Defs'); r.extend(L); ET.indent(r); write(f'Defs/{f}.xml',H+ET.tostring(r,encoding='unicode')+'\n'); print(f,len(r))
    write('Patches/WW_Magic.xml',PATCH)
    for l in('English','Korean'): write(f'Languages/{l}/Keyed/WW_Magic.xml',H+'<LanguageData>\n  <WW_TabMagic>마법</WW_TabMagic>\n</LanguageData>\n')
