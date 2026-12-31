"""마법숲 모드 만들기: python3 tools/build_forest.py -> MagicForest/"""
import os,sys,struct,zlib,subprocess,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import forest_art as A
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOD=os.path.join(ROOT,'MagicForest'); TEX=os.path.join(MOD,'Textures')
CH='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def shoot(svg,W,H,out):
    t=tempfile.mkdtemp(); f=os.path.join(t,'a.html'); open(f,'w').write(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:transparent}}svg{{display:block}}</style>{svg}')
    for n in range(4):   # 여러 개를 동시에 띄우면 가끔 죽으므로 다시 시도한다
        try: subprocess.run([CH,'--headless','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1','--default-background-color=00000000',f'--window-size={W},{H}',f'--screenshot={out}','file://'+f],check=True,capture_output=True,timeout=25); return
        except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
            if n==3: raise
def read(f):
    b=open(f,'rb').read(); i=8; z=b''
    while i<len(b):
        n,=struct.unpack('>I',b[i:i+4]); t=b[i+4:i+8]; d=b[i+8:i+8+n]; i+=12+n
        if t==b'IHDR': w,h,bd,ct=struct.unpack('>IIBB',d[:10])
        if t==b'IDAT': z+=d
    assert bd==8 and ct in(2,6); c=4 if ct==6 else 3; r=zlib.decompress(z); st=w*c; rows=[]; pv=bytearray(st)
    for y in range(h):
        o=y*(st+1); ft=r[o]; L=bytearray(r[o+1:o+1+st])
        if ft==1:
            for x in range(c,st): L[x]=(L[x]+L[x-c])&255
        elif ft==2:
            for x in range(st): L[x]=(L[x]+pv[x])&255
        elif ft==3:
            for x in range(st): L[x]=(L[x]+(((L[x-c] if x>=c else 0)+pv[x])>>1))&255
        elif ft==4:
            for x in range(st):
                a=L[x-c] if x>=c else 0; u=pv[x]; q=pv[x-c] if x>=c else 0; p=a+u-q; pa,pb,pc=abs(p-a),abs(p-u),abs(p-q); L[x]=(L[x]+(a if pa<=pb and pa<=pc else u if pb<=pc else q))&255
        rows.append(L); pv=L
    return w,h,c,rows
def crop(img,x,y,w,h,out):
    _,_,c,rows=img; raw=b''.join(b'\0'+bytes(rows[j][x*c:(x+w)*c]) for j in range(y,y+h)); ck=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0))+ck(b'IDAT',zlib.compress(raw,9))+ck(b'IEND',b''))
def textures():
    L=[]
    for n,f in A.TREES.items(): L+=[(f'Things/Plant/{n}/{n}{"ABC"[v]}',256,256,128,128,f(v)) for v in range(3)]
    for n,f in A.SMALL.items(): L+=[(f'Things/Plant/{n}/{n}{"ABC"[v]}',128,128,64,64,f(v)) for v in range(3)]
    for n,(f,w,h) in A.OBJ.items(): L+=[(f'Things/Natural/{n}/{n}{"ABC"[v]}',w*128,h*128,w*64,h*64,f(v)) for v in range(3)]
    x=y=rh=0; pos=[]
    for t in sorted(L,key=lambda t:-t[2]):
        if x+t[1]>1600: x,y,rh=0,y+rh,0
        pos.append((x,y)+t); x+=t[1]; rh=max(rh,t[2])
    W,H=1600,y+rh; s=''.join(f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {a} {b}">{g}</svg>' for x,y,_,w,h,a,b,g in pos)
    f=tempfile.mktemp('.png'); shoot(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">{s}</svg>',W,H,f); im=read(f); assert im[2]==4
    for x,y,p,w,h,*_ in pos: crop(im,x,y,w,h,os.path.join(TEX,p+'.png'))
    for n,k in list(A.TERR.items())+[('World','world')]:
        out=os.path.join(TEX,'World/Biomes/WW_MagicForest.png' if n=='World' else f'Terrain/Surfaces/WW_{n}.png'); shoot(f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 512 512">{A.terrain(k)}</svg>',1024,1024,f); crop(read(f),0,0,1024,1024,out)
    return len(L)+5
def w(p,t):
    p=os.path.join(MOD,p); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write('<?xml version="1.0" encoding="utf-8"?>\n'+t.strip()+'\n')
def tree(dn,tex,lab,desc,grow,yld,size,beauty,extra=''):
    return f'''  <ThingDef ParentName="TreeBase">
    <defName>{dn}</defName>
    <label>{lab}</label>
    <description>{desc}</description>
    <graphicData><texPath>Things/Plant/{tex}</texPath><graphicClass>Graphic_Random</graphicClass></graphicData>
    <statBases><Beauty>{beauty}</Beauty><BeautyOutdoors>{beauty}</BeautyOutdoors></statBases>
    <plant>
      <growDays>{grow}</growDays>
      <harvestWork>1200</harvestWork>
      <harvestYield>{yld}</harvestYield>
      <visualSizeRange>{size}</visualSizeRange>
      <wildClusterWeight>30</wildClusterWeight>{extra}
    </plant>
  </ThingDef>
'''
def small(dn,tex,lab,desc,base,size,order,mesh,beauty,grow,extra='',comps=''):
    return f'''  <ThingDef ParentName="{base}">
    <defName>{dn}</defName>
    <label>{lab}</label>
    <description>{desc}</description>
    <graphicData><texPath>Things/Plant/{tex}</texPath><graphicClass>Graphic_Random</graphicClass></graphicData>
    <statBases><MaxHitPoints>85</MaxHitPoints><Beauty>{beauty}</Beauty><BeautyOutdoors>{beauty}</BeautyOutdoors><Nutrition>0.25</Nutrition></statBases>
    <plant>
      <fertilityMin>0.05</fertilityMin>
      <growDays>{grow}</growDays>
      <maxMeshCount>{mesh}</maxMeshCount>
      <visualSizeRange>{size}</visualSizeRange>
      <wildOrder>{order}</wildOrder>{extra}
    </plant>{comps}
  </ThingDef>
'''
def terr(n,lab,fert,path,prec,desc_extra='',aff='<li>Light</li><li>Medium</li><li>Heavy</li><li>GrowSoil</li><li>Diggable</li>'):
    return f'''  <TerrainDef ParentName="NaturalTerrainBase">
    <defName>WW_Terrain_{n}</defName>
    <label>{lab}</label>
    <texturePath>Terrain/Surfaces/WW_{n}</texturePath>
    <edgeType>FadeRough</edgeType>
    <categoryType>Soil</categoryType>
    <renderPrecedence>{prec}</renderPrecedence>
    <pathCost>{path}</pathCost>
    <statBases><Beauty>-1</Beauty><BeautyOutdoors>1</BeautyOutdoors><Cleanliness>-1</Cleanliness></statBases>
    <affordances>{aff}</affordances>
    <generatedFilth>Filth_Dirt</generatedFilth>
    <fertility>{fert}</fertility>
    <takeFootprints>True</takeFootprints>
    <tags><li>Soil</li></tags>
  </TerrainDef>
'''
def obj(n,lab,desc,sz,hp,fill,stuff,work,beauty,pas,flam):
    a,b=sz; return f'''  <ThingDef>
    <defName>WW_Natural_{n}</defName>
    <label>{lab}</label>
    <description>{desc}</description>
    <thingClass>Building</thingClass>
    <category>Building</category>
    <graphicData><texPath>Things/Natural/{n}</texPath><graphicClass>Graphic_Random</graphicClass><drawSize>({a},{b})</drawSize></graphicData>
    <altitudeLayer>Building</altitudeLayer>
    <passability>{pas}</passability>
    <pathCost>42</pathCost>
    <fillPercent>{fill}</fillPercent>
    <size>({a},{b})</size>
    <rotatable>false</rotatable>
    <selectable>true</selectable>
    <useHitPoints>true</useHitPoints>
    <statBases><MaxHitPoints>{hp}</MaxHitPoints><WorkToBuild>{work}</WorkToBuild><Flammability>{flam}</Flammability><Beauty>{beauty}</Beauty></statBases>
    <costList>{stuff}</costList>
    <building><isInert>true</isInert><claimable>false</claimable><alwaysDeconstructible>true</alwaysDeconstructible><deconstructible>true</deconstructible></building>
  </ThingDef>
'''
def defs():
    w('About/About.xml','''<ModMetaData>
  <name>마법숲 (Magic Forest)</name>
  <author>local</author>
  <packageId>local.magicforest</packageId>
  <supportedVersions><li>1.7</li></supportedVersions>
  <description>월드맵에 새 생물군계 '마법숲'을 추가한다. 전용 나무 4종, 식물 6종, 지형 4종, 지형 오브젝트 3종이 있다. 그림은 모두 새로 그렸다.</description>
</ModMetaData>''')
    glow='\n    <comps><li Class="CompProperties_Glower"><glowRadius>3</glowRadius><glowColor>(92,150,150,0)</glowColor></li></comps>'
    w('Defs/ThingDefs/Plants_MagicForest.xml','<Defs>\n'+
      tree('WW_Plant_Moonshade','Moonshade','달그늘나무','넓은 우산 모양의 짙은 올리브색 나무. 가지 끝에 가느다란 실가지가 늘어져 있다.',28,42,'1.9~2.5',3)+
      tree('WW_Plant_Silverbark','Silverbark','은껍질나무','흰 줄기가 여러 갈래로 자라는 나무. 연한 황록색 잎은 겨울에도 떨어지지 않는다.',18,28,'1.7~2.2',4)+
      tree('WW_Plant_Stiltroot','Stiltroot','뿌리걸음나무','굵은 뿌리로 땅 위에 몸을 들어 올린 나무. 밤마다 조금씩 자리를 옮긴다는 소문이 있다.',32,50,'1.9~2.4',2)+
      tree('WW_Plant_HollowElder','HollowElder','속빈 고목','속이 빈 채 오래 살아남은 나무. 텅 빈 줄기 안에서 희미한 빛이 떠다닌다.',45,34,'2.2~2.7',3)+
      small('WW_Plant_Glowcap','Glowcap','푸른갓버섯','어두운 곳에서 은은하게 빛나는 버섯.','PlantBase','0.8~1.2',2,1,4,6,'\n      <wildClusterRadius>5</wildClusterRadius>\n      <wildClusterWeight>18</wildClusterWeight>',glow)+
      small('WW_Plant_SilverFern','SilverFern','은고사리','잎 뒷면이 은빛인 고사리. 숲 바닥을 덮는다.','PlantBase','0.8~1.2',2,1,2,4)+
      small('WW_Plant_Starbell','Starbell','별초롱꽃','종 모양의 작은 보랏빛 꽃. 무리 지어 핀다.','PlantBase','0.45~0.6',1,9,5,3,'\n      <wildClusterRadius>4</wildClusterRadius>\n      <wildClusterWeight>10</wildClusterWeight>\n      <purpose>Beauty</purpose>')+
      small('WW_Plant_Thornbush','Thornbush','엉킴가시','서로 뒤엉켜 자라는 가시덤불. 지나가기 어렵다.','BushBase','0.9~1.3',2,1,-1,5)+
      small('WW_Plant_MossHump','MossHump','이끼더미','둥글게 부풀어 자란 이끼.','PlantBase','0.5~0.8',1,4,1,4)+
      small('WW_Plant_MistGrass','MistGrass','안개풀','가느다란 녹색 풀.','PlantBase','0.45~0.75',1,4,0,2.5)+'</Defs>')
    w('Defs/TerrainDefs/Terrain_MagicForest.xml','<Defs>\n'+terr('ForestMould','깊은 부엽토',1.2,3,338)+terr('DeepMoss','짙은 이끼땅',1.0,3,316)+terr('LeafLitter','낙엽 덮인 흙',0.9,2,342)+terr('BlackMire','검은 진흙',0.6,14,352,aff='<li>Light</li><li>GrowSoil</li><li>Diggable</li>')+'</Defs>')
    w('Defs/ThingDefs/Natural_MagicForest.xml','<Defs>\n'+
      obj('MossyLog','쓰러진 이끼통나무','오래전에 쓰러져 이끼와 버섯이 덮인 통나무. 해체하면 목재를 얻는다.',(3,1),180,0.45,'<WoodLog>30</WoodLog>',600,2,'PassThroughOnly',0.6)+
      obj('MossyBoulder','이끼바위','이끼가 낀 커다란 바위. 몸을 숨기기 좋다.',(2,2),600,0.75,'<BlocksGranite>20</BlocksGranite>',1800,2,'Impassable',0)+
      obj('TwistedRoot','뒤틀린 뿌리','땅 위로 솟아 엉킨 굵은 뿌리.',(2,1),150,0.35,'<WoodLog>16</WoodLog>',400,1,'PassThroughOnly',0.7)+'</Defs>')
    dis=''.join(f'<li><diseaseInc>Disease_{n}</diseaseInc><commonality>{c}</commonality></li>' for n,c in (('Flu',100),('Plague',80),('GutWorms',50),('MuscleParasites',60),('FibrousMechanites',40),('SensoryMechanites',40),('AnimalFlu',100),('AnimalPlague',80),('OrganDecay',10)))
    pl=dict(WW_Plant_MistGrass=2.6,Plant_TallGrass=.8,WW_Plant_SilverFern=1.5,WW_Plant_MossHump=1.1,WW_Plant_Starbell=.7,WW_Plant_Glowcap=.35,WW_Plant_Thornbush=.5,WW_Plant_Moonshade=1.0,WW_Plant_Silverbark=.65,WW_Plant_Stiltroot=.85,WW_Plant_HollowElder=.12,Plant_Berry=.06,Plant_HealrootWild=.09)
    an=dict(Hare=.8,Squirrel=1,Rat=.6,Deer=.8,Elk=.3,WildBoar=.5,Raccoon=.5,Fox_Red=.12,Wolf_Timber=.14,Bear_Grizzly=.08,Lynx=.08,Warg=.05,Thrumbo=.01)
    tags=lambda d:''.join(f'<{k}>{v}</{k}>' for k,v in d.items())
    th=lambda L:''.join(f'<li><terrain>{t}</terrain><min>{a}</min><max>{b}</max></li>' for t,a,b in L)
    w('Defs/BiomeDefs/Biome_MagicForest.xml',f'''<Defs>
  <BiomeDef>
    <defName>WW_Biome_MagicForest</defName>
    <label>마법숲</label>
    <description>오래된 마법이 스며든 깊은 숲. 구부러진 고목들이 하늘을 가리고, 빛나는 버섯과 이끼가 바닥을 덮는다. 땅은 기름지지만 나무가 빽빽해 이동이 느리다.</description>
    <workerClass>MagicForest.BiomeWorker_MagicForest</workerClass>
    <animalDensity>3.4</animalDensity>
    <plantDensity>0.72</plantDensity>
    <settlementSelectionWeight>0.6</settlementSelectionWeight>
    <movementDifficulty>1.6</movementDifficulty>
    <lakeBeachTerrain>WW_Terrain_BlackMire</lakeBeachTerrain>
    <riverbankTerrain>Riverbank</riverbankTerrain>
    <riverbankSizeRange>6~8</riverbankSizeRange>
    <texture>World/Biomes/WW_MagicForest</texture>
    <forageability>1</forageability>
    <foragedFood>RawBerries</foragedFood>
    <wildPlantRegrowDays>18</wildPlantRegrowDays>
    <soundsAmbient><li>Ambient_NightInsects_Standard</li></soundsAmbient>
    <diseaseMtbDays>48</diseaseMtbDays>
    <diseases>{dis}</diseases>
    <terrainsByFertility>{th([('WW_Terrain_LeafLitter',-999,.45),('WW_Terrain_DeepMoss',.45,.72),('WW_Terrain_ForestMould',.72,999)])}</terrainsByFertility>
    <terrainPatchMakers><li><perlinFrequency>0.018</perlinFrequency><isPond>true</isPond><thresholds>{th([('WW_Terrain_DeepMoss',.66,.76),('WW_Terrain_BlackMire',.76,.92),('WaterShallow',.92,999)])}</thresholds></li></terrainPatchMakers>
    <baseWeatherCommonalities><Clear>10</Clear><Fog>6</Fog><Rain>4</Rain><RainyThunderstorm>1</RainyThunderstorm><FoggyRain>4</FoggyRain><SnowGentle>4</SnowGentle><SnowHard>2</SnowHard></baseWeatherCommonalities>
    <wildPlants>{tags(pl)}</wildPlants>
    <wildAnimals>{tags(an)}</wildAnimals>
  </BiomeDef>
</Defs>''')
    w('Defs/MapGeneration/GenStep_MagicForest.xml','''<Defs>
  <GenStepDef>
    <defName>WW_GenStep_MagicForestObjects</defName>
    <order>890</order>
    <genStep Class="MagicForest.GenStep_ForestObjects">
      <biome>WW_Biome_MagicForest</biome>
      <objects>
        <li><thingDef>WW_Natural_MossyLog</thingDef><countPer10kCells>7</countPer10kCells></li>
        <li><thingDef>WW_Natural_MossyBoulder</thingDef><countPer10kCells>5</countPer10kCells></li>
        <li><thingDef>WW_Natural_TwistedRoot</thingDef><countPer10kCells>10</countPer10kCells></li>
      </objects>
    </genStep>
  </GenStepDef>
</Defs>''')
    w('Patches/MagicForest_MapGen.xml','''<Patch>
  <Operation Class="PatchOperationAdd">
    <xpath>Defs/MapGeneratorDef[@Name="MapCommonBase"]/genSteps</xpath>
    <value><li>WW_GenStep_MagicForestObjects</li></value>
  </Operation>
</Patch>''')
    os.makedirs(os.path.join(MOD,'Source'),exist_ok=True)
    open(os.path.join(MOD,'Source','MagicForest.cs'),'w').write('''using System.Collections.Generic;
using RimWorld;
using RimWorld.Planet;
using Verse;
using Verse.Noise;

namespace MagicForest
{
    /// 온대의 비가 넉넉한 땅 가운데 일부를 덩어리로 묶어 마법숲으로 만든다.
    public class BiomeWorker_MagicForest : BiomeWorker
    {
        private const float Threshold = 0.30f;
        private static Perlin noise;
        private static int noiseSeed;

        public override float GetScore(BiomeDef biome, Tile tile, PlanetTile planetTile)
        {
            if (tile.WaterCovered) return -100f;
            if (tile.temperature < 0f || tile.temperature > 19f || tile.rainfall < 700f || tile.swampiness > 0.5f) return 0f;
            int seed = Gen.HashCombineInt(Find.World.info.Seed, 71934);
            if (noise == null || noiseSeed != seed)
            {
                noise = new Perlin(0.055, 2.0, 0.5, 4, seed, QualityMode.Medium);
                noiseSeed = seed;
            }
            if (noise.GetValue(Find.WorldGrid.GetTileCenter(planetTile)) < Threshold) return 0f;
            return 60f; // 온대림과 아한대림의 점수보다 높다
        }
    }

    public class ForestObject
    {
        public ThingDef thingDef;
        public float countPer10kCells;
    }

    /// 마법숲 지도에만 통나무, 바위, 뿌리를 흩어 놓는다.
    public class GenStep_ForestObjects : GenStep
    {
        public BiomeDef biome;
        public List<ForestObject> objects = new List<ForestObject>();
        public override int SeedPart => 480217733;

        public override void Generate(Map map, GenStepParams parms)
        {
            if (map.Biome != biome) return;
            foreach (ForestObject o in objects)
            {
                int count = GenMath.RoundRandom(map.Area / 10000f * o.countPer10kCells);
                for (int i = 0; i < count; i++)
                {
                    if (CellFinderLoose.TryFindRandomNotEdgeCellWith(6, c => CanPlace(c, map, o.thingDef), map, out IntVec3 cell))
                        GenSpawn.Spawn(o.thingDef, cell, map, WipeMode.Vanish);
                }
            }
        }

        private static bool CanPlace(IntVec3 center, Map map, ThingDef def)
        {
            foreach (IntVec3 c in GenAdj.OccupiedRect(center, Rot4.North, def.size))
            {
                if (!c.InBounds(map) || c.Roofed(map) || c.GetEdifice(map) != null || c.GetFirstItem(map) != null) return false;
                TerrainDef t = c.GetTerrain(map);
                if (t.IsWater || !t.natural || !t.affordances.Contains(TerrainAffordanceDefOf.Light)) return false;
            }
            return true;
        }
    }
}
''')
    open(os.path.join(MOD,'Source','MagicForest.csproj'),'w').write('''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <AssemblyName>MagicForest</AssemblyName>
    <OutputPath>../Assemblies/</OutputPath>
    <AppendTargetFrameworkToOutputPath>false</AppendTargetFrameworkToOutputPath>
    <GenerateDependencyFile>false</GenerateDependencyFile>
    <DebugType>none</DebugType>
    <GameDir Condition="'$(GameDir)'==''">$(HOME)/Library/Application Support/Steam/steamapps/common/RimWorld/RimWorld.app/Contents/MacOS</GameDir>
  </PropertyGroup>
  <ItemGroup>
    <Reference Include="Assembly-CSharp"><HintPath>$(GameDir)/Assembly-CSharp.dll</HintPath><Private>false</Private></Reference>
    <Reference Include="UnityStubs"><HintPath>$(GameDir)/UnityStubs.dll</HintPath><Private>false</Private></Reference>
  </ItemGroup>
</Project>
''')
if __name__=='__main__': defs(); print('textures',textures())
