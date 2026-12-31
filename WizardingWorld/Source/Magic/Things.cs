using System.Collections.Generic;
using System.Linq;
using RimWorld;
using UnityEngine;
using Verse;
using Verse.AI.Group;

namespace WizardingWorld
{
    public enum FieldKind { Heat, Grow, Light }
    public class FieldExt : DefModExtension { public FieldKind kind; public float minTemp = -273f; public float maxTemp = 1000f; public bool scaleToRadius; }

    /// <summary>바닥에 잠시 남는 주문 구역: 감속, 온도, 성장, 빛.</summary>
    public class SpellField : ThingWithComps
    {
        public Pawn owner; float power, radius; int endTick; FieldExt ext;
        FieldExt Ext => ext ?? (ext = def.GetModExtension<FieldExt>());
        public void Setup(Pawn o, float p, float r, float seconds) { owner = o; power = p; radius = r; endTick = Find.TickManager.TicksGame + seconds.SecondsToTicks(); }

        public override void SpawnSetup(Map map, bool respawningAfterLoad)
        {
            CompGlower g = GetComp<CompGlower>(); if (g != null && radius > 0f) g.GlowRadius = radius;
            base.SpawnSetup(map, respawningAfterLoad);
        }

        protected override void Tick()
        {
            base.Tick();
            int now = Find.TickManager.TicksGame;
            if (now >= endTick) { Destroy(); return; }
            switch (Ext.kind)
            {
                case FieldKind.Light:
                    if (owner == null || owner.Dead || owner.MapHeld != Map) { Destroy(); return; }
                    if (this.IsHashIntervalTick(10) && owner.PositionHeld != Position)
                    {
                        CompGlower g = GetComp<CompGlower>(); Map.glowGrid.DeRegisterGlower(g); Position = owner.PositionHeld; Map.glowGrid.RegisterGlower(g);
                    }
                    break;
                case FieldKind.Heat:
                    if (this.IsHashIntervalTick(60)) { float t = AmbientTemperature; if (power > 0f ? t < Ext.maxTemp : t > Ext.minTemp) GenTemperature.PushHeat(this, power); }
                    break;
                case FieldKind.Grow:
                    if (this.IsHashIntervalTick(250))
                        foreach (Plant p in GenRadial.RadialDistinctThingsAround(Position, Map, radius, true).OfType<Plant>().ToList())
                            if (p.sown && p.Position.Roofed(Map) && p.LifeStage == PlantLifeStage.Growing && GenLocalDate.DayPercent(p) >= 0.25f && GenLocalDate.DayPercent(p) <= 0.8f)
                                p.Growth = Mathf.Min(1f, p.Growth + p.GrowthRate * power * 250f / (60000f * p.def.plant.growDays));
                    break;
            }
        }

        protected override void DrawAt(Vector3 drawLoc, bool flip = false)
        {
            if (Ext.kind == FieldKind.Light) return;
            if (!Ext.scaleToRadius) { base.DrawAt(drawLoc, flip); return; }
            Matrix4x4 m = default; m.SetTRS(drawLoc, Quaternion.identity, new Vector3(radius * 2f, 1f, radius * 2f));
            Graphics.DrawMesh(MeshPool.plane10, m, Graphic.MatSingle, 0);
        }

        public override string GetInspectString() => "남은 시간: " + (endTick - Find.TickManager.TicksGame).ToStringTicksToPeriod();
        public override void ExposeData()
        {
            base.ExposeData(); Scribe_References.Look(ref owner, "owner"); Scribe_Values.Look(ref power, "power"); Scribe_Values.Look(ref radius, "radius"); Scribe_Values.Look(ref endTick, "endTick");
        }
    }

    /// <summary>임페리오: 1분 동안 우리 편으로 두었다가 원래 세력과 신분으로 되돌린다.</summary>
    public class HediffComp_Imperio : HediffComp
    {
        Faction faction; PawnKindDef kind;
        public static void Take(Pawn v, HediffDef def, float seconds)
        {
            Faction f = v.Faction; PawnKindDef k = v.kindDef;
            if (v.InMentalState) v.MentalState.RecoverFromState();
            v.SetFaction(Faction.OfPlayer);
            HediffComp_Imperio c = CompAbilityEffect_Spell.AddTimed(v, def, 1f, seconds).TryGetComp<HediffComp_Imperio>();
            c.faction = f; c.kind = k;
        }
        public override void CompPostPostRemoved()
        {
            Pawn p = Pawn; if (p.Dead || p.Destroyed || p.Faction != Faction.OfPlayer || faction == Faction.OfPlayer) return;
            p.SetFaction(faction); if (kind != null) p.ChangeKind(kind);
            if (p.Spawned && !p.Downed && faction != null && faction.HostileTo(Faction.OfPlayer)) LordMaker.MakeNewLord(faction, new LordJob_AssaultColony(faction), p.Map, new[] { p });
        }
        public override void CompExposeData() { Scribe_References.Look(ref faction, "faction"); Scribe_Defs.Look(ref kind, "kind"); }
    }
    public class HediffCompProperties_Imperio : HediffCompProperties { public HediffCompProperties_Imperio() { compClass = typeof(HediffComp_Imperio); } }

    /// <summary>페룰라: 뼈처럼 단단한 부위의 상처를 추가로 회복시킨다. 심각도가 하루 회복량이다.</summary>
    public class HediffComp_Ferula : HediffComp
    {
        public static bool Bone(Hediff_Injury i) => i.Part != null && !i.IsPermanent() && i.Part.def.IsSolid(i.Part, i.pawn.health.hediffSet.hediffs);
        public override void CompPostTickInterval(ref float severityAdjustment, int delta)
        {
            if (!Pawn.IsHashIntervalTick(600, delta)) return;
            Hediff_Injury i = Pawn.health.hediffSet.hediffs.OfType<Hediff_Injury>().Where(Bone).OrderByDescending(q => q.Severity).FirstOrDefault();
            i?.Heal(parent.Severity / 100f);
        }
    }
    public class HediffCompProperties_Ferula : HediffCompProperties { public HediffCompProperties_Ferula() { compClass = typeof(HediffComp_Ferula); } }

    public class CompProperties_Sentinel : CompProperties { public CompProperties_Sentinel() { compClass = typeof(CompSentinel); } }
    /// <summary>피에르토툼 로코모토르로 깨운 파수병. 정한 자리를 지키고, 시간이 지나면 멈춘다.</summary>
    public class CompSentinel : ThingComp
    {
        int endTick = -1; Pawn master;
        Pawn Me => (Pawn)parent;
        public static void Summon(Pawn caster, PawnKindDef kind, int count, IntVec3 at, Map map, float seconds)
        {
            foreach (Pawn old in Of(caster, map)) old.Destroy();
            List<Pawn> made = new List<Pawn>();
            for (int i = 0; i < count; i++)
            {
                Pawn p = PawnGenerator.GeneratePawn(kind, caster.Faction);
                if (!CellFinder.TryFindRandomCellNear(at, map, 3, c => c.Standable(map) && !c.Fogged(map) && c.GetFirstPawn(map) == null, out IntVec3 cell)) cell = at;
                GenSpawn.Spawn(p, cell, map); CompSentinel s = p.TryGetComp<CompSentinel>(); s.master = caster; s.endTick = Find.TickManager.TicksGame + seconds.SecondsToTicks(); made.Add(p);
            }
            Guard(made, at, map);
        }
        static List<Pawn> Of(Pawn caster, Map map) => map.mapPawns.AllPawnsSpawned.Where(p => p.TryGetComp<CompSentinel>()?.master == caster && caster != null).ToList();
        static void Guard(List<Pawn> L, IntVec3 at, Map map)
        {
            if (L.Count == 0) return;
            foreach (Pawn p in L) p.GetLord()?.Notify_PawnLost(p, PawnLostCondition.ForcedToJoinOtherLord);
            LordMaker.MakeNewLord(L[0].Faction, new LordJob_DefendPoint(at, 3f, 14f, false, false), map, L);
        }
        public override void CompTickInterval(int delta)
        {
            if (endTick < 0 || !parent.IsHashIntervalTick(60, delta) || Find.TickManager.TicksGame < endTick) return;
            if (parent.Spawned) FleckMaker.ThrowDustPuff(parent.DrawPos, parent.Map, 2f);
            parent.Destroy();
        }
        public override IEnumerable<Gizmo> CompGetGizmosExtra()
        {
            if (parent.Faction != Faction.OfPlayer || !parent.Spawned) yield break;
            yield return new Command_Action
            {
                defaultLabel = "지킬 곳 지정", defaultDesc = "같은 마법사가 깨운 파수병 전부를 고른 자리로 보낸다.", icon = parent.def.uiIcon,
                action = () => Find.Targeter.BeginTargeting(new TargetingParameters { canTargetLocations = true, canTargetPawns = false, canTargetBuildings = false }, t => { if (t.Cell.Standable(parent.Map)) Guard(master == null ? new List<Pawn> { Me } : Of(master, parent.Map), t.Cell, parent.Map); })
            };
        }
        public override string CompInspectStringExtra() => endTick < 0 ? null : "멈추기까지: " + Mathf.Max(0, endTick - Find.TickManager.TicksGame).ToStringTicksToPeriod();
        public override void PostExposeData() { Scribe_Values.Look(ref endTick, "wwEnd", -1); Scribe_References.Look(ref master, "wwMaster"); }
    }

    public class CompProperties_Unidentified : CompProperties { public string hiddenLabel; public CompProperties_Unidentified() { compClass = typeof(CompUnidentified); } }
    /// <summary>감정 전에는 정체를 감춘다. Checking Charm으로 밝힌다.</summary>
    public class CompUnidentified : ThingComp
    {
        public bool identified;
        public override string TransformLabel(string label) => identified ? label : ((CompProperties_Unidentified)props).hiddenLabel;
        public override string CompInspectStringExtra() => identified ? null : "감정 필요: Checking Charm";
        public void Identify(Pawn by) { identified = true; Messages.Message(by.LabelShortCap + "이(가) " + parent.LabelNoCount + "의 정체를 밝혔습니다.", parent, MessageTypeDefOf.PositiveEvent); }
        public override void PostExposeData() { Scribe_Values.Look(ref identified, "wwIdentified"); }
    }

    public class CompProperties_LearnSpell : CompProperties_UseEffect { public AbilityDef spell; public CompProperties_LearnSpell() { compClass = typeof(CompUseEffect_LearnSpell); } }
    /// <summary>마법서를 읽어 서적 전용 주문을 익힌다.</summary>
    public class CompUseEffect_LearnSpell : CompUseEffect
    {
        AbilityDef Spell => ((CompProperties_LearnSpell)props).spell;
        public override AcceptanceReport CanBeUsedBy(Pawn p)
        {
            CompMagic m = CompMagic.Of(p); if (m == null) return "마법 재능이 없음";
            if (parent.TryGetComp<CompUnidentified>()?.identified == false) return "감정되지 않은 책";
            if (m.fromBooks.Contains(Spell)) return "이미 익힌 주문";
            foreach (ResearchProjectDef r in Spell.GetModExtension<SpellExt>().research) if (!r.IsFinished) return "연구 필요: " + r.label;
            return true;
        }
        public override void DoEffect(Pawn usedBy)
        {
            base.DoEffect(usedBy); CompMagic m = CompMagic.Of(usedBy); if (m == null) return;
            m.fromBooks.Add(Spell); m.Sync();
            string why = m.LockReason(Spell);
            Messages.Message(usedBy.LabelShortCap + "이(가) " + Spell.label + "을(를) 익혔습니다." + (why == null ? "" : " (" + why + ")"), usedBy, MessageTypeDefOf.PositiveEvent);
        }
    }
}
