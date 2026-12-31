using System; using System.IO; using System.Linq; using System.Xml; using System.Runtime.Loader; using System.Reflection; using WizardingWorld;
static class P { static int bad;
 static void Ck(string n,bool ok){ Console.WriteLine((ok?"OK  ":"FAIL ")+n); if(!ok)bad++; }
 static void Main(string[] a){
  AssemblyLoadContext.Default.Resolving+=(c,n)=>{ var f=n.Name=="0Harmony"?Environment.GetEnvironmentVariable("HOME")+"/Library/Application Support/Steam/steamapps/workshop/content/294100/2009463077/1.7/Assemblies/0Harmony.dll":Path.Combine(a[0],n.Name+".dll"); return File.Exists(f)?c.LoadFromAssemblyPath(f):null; };
  FI(typeof(Verse.Prefs),"data").SetValue(null,U<Verse.PrefsData>()); FI(typeof(Verse.UnityData),"dataPath").SetValue(null,"/tmp/ww_test/logic/game/app"); FI(typeof(Verse.UnityData),"persistentDataPath").SetValue(null,"/tmp/ww_test/logic/save"); FI(typeof(Verse.GenFilePaths),"saveDataPath").SetValue(null,"/tmp/ww_test/logic/save"); int fc=0; if(a.Length>2) AppDomain.CurrentDomain.FirstChanceException+=(o,e)=>{ if(fc++<8) Console.WriteLine("FC "+e.Exception.GetType().Name+": "+e.Exception.Message.Split((char)10)[0]+" @ "+string.Join(" < ",Environment.StackTrace.Split((char)10).Where(q=>q.Contains("Verse")||q.Contains("System.IO")).Take(8).Select(q=>q.Trim()))); };
  Logic(); Beasts(); try{ All(a[1]); Xml(a[1]); }catch(Exception e){ Console.WriteLine("XML 시험 불가: "+e.GetBaseException().GetType().Name+" "+string.Join("\n",e.ToString().Split((char)10).Where(q=>q.Contains(" at ")||q.Contains("--->")).TakeLast(9))); }
  Console.WriteLine("실패 "+bad); }
 static void Prime(){ var mod=U<Verse.ModContentPack>(); mod.assemblies=new Verse.ModAssemblyHandler(mod); Set(mod,"rootDirInt",new DirectoryInfo("/tmp")); Set(mod,"assetBundles",U<Verse.ModAssetBundlesHandler>()); Fill(mod.assetBundles); mod.assemblies.loadedAssemblies.Add(typeof(CompMagic).Assembly); Verse.LoadedModManager.RunningModsListForReading.Add(mod); foreach(var ty in typeof(CompMagic).Assembly.GetTypes()) foreach(var ns in new[]{null,"Verse","RimWorld"}) Verse.GenTypes.GetTypeInAnyAssembly(ty.FullName,ns); Verse.LoadedModManager.RunningModsListForReading.Clear(); }
 static void All(string spells){ Prime(); int n=0; var m=typeof(Verse.DirectXmlToObject).GetMethods().First(q=>q.Name=="ObjectFromXml"&&q.IsGenericMethod);
  foreach(var f in new[]{spells,spells.Replace("WW_Spells","WW_Magic"),spells.Replace("WW_Spells","WW_Animals")}){ var d=new XmlDocument(); d.Load(f); foreach(XmlNode x in d.DocumentElement.ChildNodes){ ((XmlElement)x).RemoveAttribute("ParentName"); var t=Verse.GenTypes.GetTypeInAnyAssembly(x.Name,null); m.MakeGenericMethod(t).Invoke(null,new object[]{x,false}); n++; } }
  var L=Verse.Log.Messages.Where(q=>q.type!=Verse.LogMessageType.Message).Select(q=>q.text.Split((char)10)[0]).Distinct().ToList(); Ck("게임 해석기로 정의 "+n+"개 읽기, 오류 "+L.Count,L.Count==0); foreach(var l in L.Take(12)) Console.WriteLine("   "+l.Substring(0,Math.Min(260,l.Length))); }
 static void Beasts(){ var r1=new Verse.IntRange(1,1); var r2=new Verse.IntRange(2,4);
  Ck("희귀 생물: 점수가 낮아도 1마리, 높아도 1마리", Enumerable.Range(0,60).All(i=>IncidentWorker_RareBeast.CountFor(i*200f,725,r1)==1));
  var c=Enumerable.Range(0,3000).Select(i=>IncidentWorker_RareBeast.CountFor(i*2f,250,r2)).ToList(); Ck("아크로맨투라 2~4마리", c.Min()==2&&c.Max()==4);
  var land=U<Verse.ThingDef>(); var sea=U<Verse.ThingDef>(); sea.modExtensions=new System.Collections.Generic.List<Verse.DefModExtension>{new SeaAnimal()};
  var kl=U<Verse.PawnKindDef>(); kl.race=land; var ks=U<Verse.PawnKindDef>(); ks.race=sea; bool a1=false,b1=false; Patch_SeaEntry.Postfix(kl,ref a1); Patch_SeaEntry.Postfix(ks,ref b1); Ck("바다 동물만 바다에서 들어옴",!a1&&b1);
  Ck("바꿀 바닐라 함수가 있음", HarmonyLib.AccessTools.Method(typeof(RimWorld.WildAnimalSpawner),"CommonalityOfAnimalNow")!=null&&HarmonyLib.AccessTools.Field(typeof(RimWorld.WildAnimalSpawner),"map")!=null&&HarmonyLib.AccessTools.Method(typeof(RimWorld.BiomeDef),"ShouldSpawnAnimalOnCoast")!=null); }
 static void Logic(){
  int[] t={3,6,9}; Ck("단계 경계", Rules.TierIndex(t,2)==-1&&Rules.TierIndex(t,3)==0&&Rules.TierIndex(t,5)==0&&Rules.TierIndex(t,6)==1&&Rules.TierIndex(t,10)==2);
  Ck("0단계 주문은 4레벨에 3단계", Rules.TierIndex(new[]{1,2,4},4)==2&&Rules.TierIndex(new[]{1,2,4},3)==1);
  Ck("기술 0~20 → 레벨", string.Join(",",Enumerable.Range(0,21).Select(Rules.LevelOfSkill))=="1,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10"); Ck("SkillFor는 그 레벨의 최저 기술", Enumerable.Range(1,10).All(l=>Rules.LevelOfSkill(Rules.SkillFor(l))==l&&(l==1||Rules.LevelOfSkill(Rules.SkillFor(l)-1)==l-1)));
  Ck("최대 마력 100~145", Rules.MaxMana(1)==100&&Rules.MaxMana(10)==145);
  Ck("같은 레벨은 기본 성공률", Math.Abs(Rules.Chance(.8f,5,5)-.8f)<1e-5); Ck("5레벨 위면 +15%p", Math.Abs(Rules.Chance(.6f,8,3)-.75f)<1e-5); Ck("5레벨 아래면 -15%p", Math.Abs(Rules.Chance(.6f,3,8)-.45f)<1e-5);
  Ck("상한 98%, 하한 5%", Rules.Chance(.95f,10,0)==.98f&&Rules.Chance(.1f,1,10)==.05f); Ck("상대 없으면 100%까지", Rules.Chance(1f,10,null)==1f); }
 
 static object U(Type t)=>System.Runtime.CompilerServices.RuntimeHelpers.GetUninitializedObject(t); static T U<T>()=>(T)U(typeof(T));
 static FieldInfo FI(Type t,string n){ for(;t!=null;t=t.BaseType){var f=t.GetField(n,(BindingFlags)60|BindingFlags.DeclaredOnly); if(f!=null)return f;} return null; }
 static void Set(object o,string n,object v){ var f=FI(o.GetType(),n)??FI(o.GetType(),"<"+n+">k__BackingField"); if(f==null)throw new Exception("필드 없음 "+n); f.SetValue(o,v); }
 static object Get(object o,string n)=>FI(o.GetType(),n).GetValue(o);
 static void Fill(object o){ for(var t=o.GetType();t!=null&&t!=typeof(object);t=t.BaseType) foreach(var f in t.GetFields((BindingFlags)52|BindingFlags.DeclaredOnly)) if(f.GetValue(o)==null&&f.FieldType.IsClass&&f.FieldType.IsGenericType&&f.FieldType.Namespace.StartsWith("System")&&f.FieldType.GetConstructor(Type.EmptyTypes)!=null) f.SetValue(o,Activator.CreateInstance(f.FieldType)); }
 static RimWorld.Faction me;
 static Verse.Pawn Mage(RimWorld.TraitDef td,RimWorld.Faction f,int lv){
  var p=U<Verse.Pawn>(); Fill(p); p.def=new Verse.ThingDef{defName="T"}; Set(p,"factionInt",f); Set(p,"mapIndexOrState",(sbyte)-1);
  var st=U<RimWorld.Pawn_StoryTracker>(); p.story=st; var tr=U<RimWorld.TraitSet>(); Fill(tr); Set(st,"traits",tr); var t=U<RimWorld.Trait>(); t.def=td; tr.allTraits.Add(t);
  p.health=U<Verse.Pawn_HealthTracker>(); var hs=U<Verse.HediffSet>(); Fill(hs); hs.pawn=p; Set(p.health,"hediffSet",hs);
  p.abilities=new RimWorld.Pawn_AbilityTracker(p); var sk=U<RimWorld.Pawn_SkillTracker>(); Fill(sk); Set(sk,"pawn",p); sk.skills.Add(new RimWorld.SkillRecord(p,new RimWorld.SkillDef{defName="Shooting"})); sk.skills.Add(new RimWorld.SkillRecord(p,WW_DefOf.WW_Skill_Magic)); p.skills=sk; foreach(var q in sk.skills) foreach(var k in new[]{"cachedTotallyDisabled","cachedPermanentlyDisabled"}) Set(q,k,Verse.BoolUnknown.False); foreach(var q in sk.skills) Set(q,"aptitudeCached",(int?)0); var c=new CompMagic{parent=p}; Lv(c,lv); Set(p,"comps",new System.Collections.Generic.List<Verse.ThingComp>{c}); c.mana=c.MaxMana; return p; }
 static void Lv(CompMagic c,int lv){ ((Verse.Pawn)c.parent).skills.skills[1].levelInt=Rules.SkillFor(lv); }
 static void World(){ var g=U<Verse.Game>(); Fill(g); Verse.Current.Game=g; g.tickManager=U<Verse.TickManager>(); g.uniqueIDsManager=U<RimWorld.UniqueIDsManager>(); g.researchManager=U<RimWorld.ResearchManager>(); Fill(g.researchManager);
  var w=U<RimWorld.Planet.World>(); var fm=U<RimWorld.FactionManager>(); Fill(fm); w.factionManager=fm; Set(g,"worldInt",w); me=U<RimWorld.Faction>(); me.def=new RimWorld.FactionDef{isPlayer=true}; Set(fm,"ofPlayer",me); }
 static void Play(){
  WW_DefOf.WW_Skill_Magic=new RimWorld.SkillDef{defName="WW_Skill_Magic",skillLabel="마법",neverDisabledBasedOnWorkTypes=true}; World(); var td=new RimWorld.TraitDef{defName="WW_Trait_Magical"}; FI(typeof(WW_DefOf),"WW_Trait_Magical").SetValue(null,td);
  if(WW_DefOf.WW_Skill_Magic==null) throw new Exception("skill"); foreach(var h in new[]{"WW_Hediff_Silencio","WW_Hediff_MagicusExtremos","WW_Hediff_Impedimenta"}) FI(typeof(WW_DefOf),h).SetValue(null,new Verse.HediffDef{defName=h});
  var rs=new System.Collections.Generic.Dictionary<string,Verse.ResearchProjectDef>();
  foreach(var k in new[]{"Basic","Healing","General","Defence","Advanced","Dark"}) rs[k]=new Verse.ResearchProjectDef{defName="WW_R_"+k,label=k,baseCost=100};
  foreach(var d in defs){ Verse.DefDatabase<RimWorld.AbilityDef>.Add(d.Item1); foreach(var r in d.Item2) d.Item1.GetModExtension<SpellExt>().research.Add(rs[r]); }
  var prog=(System.Collections.Generic.Dictionary<Verse.ResearchProjectDef,float>)Get(Verse.Current.Game.researchManager,"progress");
  var p=Mage(td,me,1); var c=CompMagic.Of(p); Ck("재능 있는 사람을 마법사로 인식",c!=null); int N()=>p.abilities.abilities.Count;
  c.Sync(); Ck("연구 전 레벨 1: 원시 주문만 "+N()+"종",N()==2); Ck("배운 주문은 빈 숏컷에 놓임",c.slots.Count==2);
  prog[rs["Basic"]]=100; c.Sync(); Ck("기초 마법학 후 "+N()+"종(치유 제외)",N()==2+7-1-0);
  Ck("숏컷은 5개에서 멈춤",c.slots.Count==5); var extra=p.abilities.abilities.First(a=>!c.slots.Contains(a.def)); Ck("여섯 번째는 거절",!c.ToggleSlot(extra.def)&&c.slots.Count==5);
  var hidden=extra.CompOfType<CompAbilityEffect_Spell>(); c.ToggleSlot(c.slots[0]); Ck("하나 빼면 들어감",c.ToggleSlot(extra.def)&&c.slots.Count==5);
  foreach(var k in rs.Values) prog[k]=100; c.Sync(); Ck("연구를 다 해도 레벨 1이면 0·1단계만 "+N()+"종",N()==2+7);
  Lv(c,10); c.Sync(); int books=defs.Count(d=>d.Item1.GetModExtension<SpellExt>().fromBook); Ck("레벨 10: 서적 주문 "+books+"종을 뺀 "+N()+"종",N()==33&&books==0);
  c.fromBooks.AddRange(CompMagic.AllSpells.Where(d=>d.GetModExtension<SpellExt>().fromBook)); c.Sync(); Ck("서적 전용 없이 33종 전부",N()==33);
  Ability_Spell A(string n)=>(Ability_Spell)p.abilities.abilities.First(a=>a.def.defName=="WW_Spell_"+n);
  var s=A("Stupefy"); Ck("스투페파이 3단계 수치가 적용됨",s.TierIndex==2&&s.verb.WarmupTime==.6f&&s.Tier.range==30); Lv(c,3); Ck("레벨 3이면 1단계 수치",s.TierIndex==0&&s.verb.WarmupTime==.8f); Lv(c,10);
  Ck("지팡이가 없으면 불가: "+s.CanCast.Reason,!s.CanCast.Accepted&&!s.verb.Available());
  p.equipment=new Verse.Pawn_EquipmentTracker(p); var bow=new Verse.ThingWithComps{def=new Verse.ThingDef{defName="Bow",equipmentType=Verse.EquipmentType.Primary,weaponTags=new(){"Bow"}}}; var eq=(Verse.ThingOwner<Verse.ThingWithComps>)Get(p.equipment,"equipment"); var inner=(System.Collections.Generic.List<Verse.ThingWithComps>)Get(eq,"innerList"); inner.Add(bow);
  Ck("다른 무기를 들면 불가",!c.HasWand&&!s.CanCast.Accepted); bow.def.weaponTags[0]="WW_Wand"; Ck("지팡이를 들면 인식",c.HasWand);
  Ck("마력이 있으면 시전 가능",s.CanCast.Accepted); c.mana=5; Ck("마력 부족이면 불가: "+s.CanCast.Reason,!s.CanCast.Accepted); c.mana=145;
  typeof(Ability_Spell).GetMethod("PreActivate",(BindingFlags)52).Invoke(s,new object[]{(Verse.LocalTargetInfo?)null}); Ck("시전하면 마력 20 소모, 대기 "+s.CooldownTicksRemaining/60+"초",c.mana==125&&s.CooldownTicksRemaining==720);
  var foe=Mage(td,null,10); Ck("같은 레벨 상대 85%",Math.Abs(s.ChanceOn(foe)-.85f)<1e-4); Lv(CompMagic.Of(foe),5); Ck("5레벨 낮은 상대는 상한 98%",Math.Abs(s.ChanceOn(foe)-.98f)<1e-4);
  // 소집 여부
  var mp=U<Verse.Map>(); Verse.Current.Game.Maps.Add(mp); Set(p,"mapIndexOrState",(sbyte)0); p.def.race=new Verse.RaceProperties{intelligence=Verse.Intelligence.Humanlike}; Verse.Current.ProgramState=Verse.ProgramState.Playing;
  p.drafter=U<RimWorld.Pawn_DraftController>(); p.drafter.pawn=p; c.mana=145; p.mindState=U<Verse.AI.Pawn_MindState>(); p.mindState.mentalStateHandler=U<Verse.AI.MentalStateHandler>(); p.guest=null;
  Func<Ability_Spell,bool> can=q=>{ return q.CanCast.Accepted; };
  Ck("조작 가능한 정착민으로 인식",p.IsColonistPlayerControlled); var combat=A("Diffindo"); var util=A("Lumos");
  var mi=U<Verse.MapInfo>(); mp.info=mi; mp.pocketTileInfo=U<RimWorld.Planet.Tile>(); Set(mp.pocketTileInfo,"biome",new RimWorld.BiomeDef()); mi.isPocketMap=true; foreach(var q in defs) q.Item1.verbProperties.useableInPocketMaps=true;
  Func<Ability_Spell,bool> gate=q=>!can(q);
  Ck("소집 해제: 전투 막힘, 일상 허용",gate(combat)&&!gate(util)&&!combat.def.displayGizmoWhileUndrafted&&util.def.displayGizmoWhileUndrafted);
  Set(p.drafter,"draftedInt",true); Ck("소집: 전투 허용",p.Drafted&&!gate(combat));
  c.slots.Clear(); c.slots.Add(combat.def); Ck("숏컷에 놓은 주문만 단추 표시",combat.GizmosVisible()&&!util.GizmosVisible());
  Ck("전투 주문 수 "+defs.Count(d=>d.Item1.GetModExtension<SpellExt>().combat)+", 모두 소집 전용",defs.All(d=>d.Item1.GetModExtension<SpellExt>().combat==!d.Item1.displayGizmoWhileUndrafted));
  // 폭력 불가
  Set(p.story,"pawn",p); p.jobs=U<Verse.AI.Pawn_JobTracker>(); Fill(p.jobs); if(Get(p.jobs,"jobQueue")==null) Set(p.jobs,"jobQueue",new Verse.AI.JobQueue()); p.kindDef=new Verse.PawnKindDef{defName="K"}; var qm=U<RimWorld.QuestManager>(); Fill(qm); Set(Verse.Current.Game,"questManager",qm);
  Ck("평범한 마법사에게는 전용 메뉴가 안 나옴",!FloatMenuOptionProvider_EquipWand.Applies(p,bow.def));
  // 번역문이 없는 시험 환경에서는 막힌 이유를 만들다가 예외가 나므로 막힘으로 센다
  bool Dis(RimWorld.Ability a){ try{ return a.GizmoDisabled(out var _); }catch(NullReferenceException e) when(e.StackTrace.Contains("Formatted")){ return true; } }
  Lv(c,10); c.mana=145; c.Sync(); foreach(var a in p.abilities.abilities) a.ResetCooldown(); Ck("폭력 가능하면 33종 모두 안 막힘 (막힘 "+p.abilities.abilities.Count(Dis)+")",!p.abilities.abilities.Any(Dis));
  td.disabledWorkTags=Verse.WorkTags.Violent; Ck("폭력 불가로 인식",p.WorkTagIsDisabled(Verse.WorkTags.Violent)); Ck("폭력 불가 마법사는 지팡이 들기 가능",FloatMenuOptionProvider_EquipWand.Applies(p,bow.def));
  Ck("다른 무기는 여전히 불가",!FloatMenuOptionProvider_EquipWand.Applies(p,new Verse.ThingDef{defName="Gun",weaponTags=new(){"Gun"}}));
  Lv(c,10); c.mana=145; c.Sync(); var off=p.abilities.abilities.Where(a=>a.def.casterMustBeCapableOfViolence).ToList(); Ck("공격 마법 "+off.Count+"종은 막힘",off.Count==12&&off.All(Dis));
  Ck("나머지 21종은 사용 가능",p.abilities.abilities.Count(a=>!Dis(a))==21); foreach(var n in new[]{"Lumos","Episkey","Protego","Reparo"}){ var a=A(n); a.ResetCooldown(); Ck(n+" 사용 가능",!Dis(a)); }
  td.disabledWorkTags=Verse.WorkTags.None;
  Set(p,"mapIndexOrState",(sbyte)-1); Verse.Current.ProgramState=Verse.ProgramState.Entry;
  Lv(c,1); var R=p.skills.skills[1]; var Sh=p.skills.skills[0];
  // 기술 연결
  Verse.DebugSettings.fastLearning=true; c.GainXp(4); Ck("경험치 800은 기술 유지 ("+R.levelInt+", "+R.xpSinceLastLevel+")",R.levelInt==0&&R.xpSinceLastLevel==800); c.GainXp(15); Ck("3800을 얻으면 기술 2, 레벨 1 ("+R.levelInt+", 레벨 "+c.level+")",R.levelInt==2&&c.level==1);
  R.xpSinceLastLevel=0; c.GainXp(15.5f); Ck("3100을 더 얻으면 기술 3, 레벨 2",R.levelInt==3&&c.level==2); Verse.DebugSettings.fastLearning=false;
  float tot=Enumerable.Range(0,19).Sum(q=>RimWorld.SkillRecord.XpRequiredToLevelUpFrom(q)); Ck("기술 19까지 누적 "+tot,tot==235000);
  c.Sync(); Ck("레벨이 내려가면 자격 없는 주문을 거둠 "+N()+"종",p.abilities.abilities.All(a=>c.LockReason(a.def)==null)); Ck("잠김 안내: "+c.LockReason(defs.First(d=>d.Item1.defName=="WW_Spell_AvadaKedavra").Item1),c.LockReason(defs.First(d=>d.Item1.defName=="WW_Spell_AvadaKedavra").Item1)=="마법 11 필요");
  // Harmony를 실제로 적용해 본다
  float card=RimWorld.CharacterCardUtility.BasePawnCardSize.y; System.Runtime.CompilerServices.RuntimeHelpers.RunClassConstructor(typeof(MagicSkill).TypeHandle); Ck("캐릭터 창 높이 "+card+" → "+RimWorld.CharacterCardUtility.BasePawnCardSize.y,RimWorld.CharacterCardUtility.BasePawnCardSize.y==card+27);
  foreach(var q in new[]{R,Sh}) Set(q,"cachedTotallyDisabled",Verse.BoolUnknown.False); foreach(var q in new[]{R,Sh}) Set(q,"cachedPermanentlyDisabled",Verse.BoolUnknown.False);
  R.levelInt=20; Ck("마법사는 마법 기술 사용",!R.TotallyDisabled&&R.Level==20);
  var gt=p.story.traits.allTraits[0]; p.story.traits.allTraits.Clear(); Ck("머글은 마법 기술 막힘, 사격은 그대로",R.TotallyDisabled&&R.PermanentlyDisabled&&R.Level==0&&!Sh.TotallyDisabled); p.story.traits.allTraits.Add(gt);
  R.xpSinceLastLevel=5000; Sh.levelInt=20; Sh.xpSinceLastLevel=5000; for(int q=0;q<100;q++){ R.Interval(); Sh.Interval(); } Ck("기술 20을 100번 갱신: 마법 "+R.xpSinceLastLevel+", 사격 "+Sh.xpSinceLastLevel,R.xpSinceLastLevel==5000&&Sh.xpSinceLastLevel<4000);
  var post=typeof(MagicSkill).Assembly.GetType("WizardingWorld.Patch_OutsiderSkill").GetMethod("Postfix",(BindingFlags)56); int Roll(RimWorld.Faction f,int nat,RimWorld.SkillDef sd=null){ var rq=default(Verse.PawnGenerationRequest); rq.Faction=f; var ar=new object[]{p,sd??WW_DefOf.WW_Skill_Magic,rq,nat}; post.Invoke(null,ar); return (int)ar[3]; }
  var fo=U<RimWorld.Faction>(); fo.def=new RimWorld.FactionDef(); var rolls=Enumerable.Range(0,600).Select(_=>Roll(fo,0)).ToList(); Ck("외부 마법사 기술 "+rolls.Min()+"~"+rolls.Max(),rolls.Min()==1&&rolls.Max()==12); Ck("정착민과 다른 기술은 바닐라 값",Roll(me,3)==3&&Roll(fo,7,Sh.def)==7);
  p.kindDef.skills=new(){U<Verse.SkillRange>()}; Set(p.kindDef.skills[0],"skill",WW_DefOf.WW_Skill_Magic); Ck("인물 종류에 범위가 있으면 그 값",Roll(fo,16)==16); p.story.traits.allTraits.Clear(); Ck("머글로 생성되면 0",Roll(fo,4)==0);
  var pm=typeof(Verse.PawnGenerator).GetMethod("FinalLevelOfSkill",(BindingFlags)56); var pg=U<RimWorld.Page_ConfigureStartingPawns>(); Ck("시작 인물 창 높이 "+pg.InitialSize.y,pg.InitialSize.y==791); Ck("다른 창은 그대로",U<RimWorld.Page_SelectScenario>().InitialSize.y==764); Ck("인물 생성 함수에 연결됨",HarmonyLib.Harmony.GetPatchInfo(pm)?.Postfixes.Count==1); }
 static System.Collections.Generic.List<(RimWorld.AbilityDef,string[])> defs=new();
 static void Xml(string p){ var d=new XmlDocument(); d.Load(p); int n=0; foreach(XmlNode x in d.DocumentElement.ChildNodes) if(x.Name=="AbilityDef"){
   var e=Verse.DirectXmlToObject.ObjectFromXml<RimWorld.AbilityDef>(x,false); if(n==0) Console.WriteLine($"mods {e.modExtensions?.Count} comps {e.comps?.Count} abil {e.abilityClass} msgs {string.Join(" | ",Verse.Log.Messages.Select(q=>q.text).Take(4))}"); var s0=x.SelectNodes("modExtensions/li/research/li").Cast<XmlNode>().Select(q=>q.InnerText.Substring(5)).ToArray(); defs.Add((e,s0)); var s=e.modExtensions.OfType<SpellExt>().Single(); n++;
   if(s.tiers.Count!=3||e.abilityClass!=typeof(Ability_Spell)||e.verbProperties.verbClass!=typeof(Verb_Spell)||!(e.comps.Single() is CompProperties_Spell)||s.combat==e.displayGizmoWhileUndrafted) Ck(e.defName,false); }
  Ck("게임의 XML 해석기로 주문 "+n+"종 읽기", n==33); Play(); } }
