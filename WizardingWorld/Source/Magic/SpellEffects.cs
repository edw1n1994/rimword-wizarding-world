using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using RimWorld;
using RimWorld.Planet;
using UnityEngine;
using Verse;
using Verse.Sound;

namespace WizardingWorld
{
    public class CompProperties_Spell : CompProperties_AbilityEffect
    {
        public SpellEffect effect;
        public ThingDef projectile;
        public HediffDef hediff;
        public DamageDef damage;
        public ThingDef thing;              // 구역이나 보호막으로 놓을 물건
        public List<ThingDef> thingByTier;  // 단계마다 다른 물건을 놓을 때
        public GameConditionDef condition;
        public PawnKindDef pawnKind;
        public CompProperties_Spell() { compClass = typeof(CompAbilityEffect_Spell); }
    }

    public class CompAbilityEffect_Spell : CompAbilityEffect
    {
        static readonly FieldInfo HoldOpen = typeof(Building_Door).GetField("holdOpenInt", BindingFlags.Instance | BindingFlags.NonPublic);
        public new CompProperties_Spell Props => (CompProperties_Spell)props;
        Ability_Spell Spell => (Ability_Spell)parent;
        Pawn Caster => parent.pawn;

        // 숏컷에 놓지 않은 주문은 단추를 숨긴다
        public override bool ShouldHideGizmo
        {
            get { CompMagic m = Spell.Magic; return m != null && Caster.IsColonistPlayerControlled && !m.slots.Contains(parent.def); }
        }

        public override void DrawEffectPreview(LocalTargetInfo target)
        {
            float r = Spell.Tier.radius;
            if (r > 0f && target.IsValid) GenDraw.DrawRadiusRing(target.Cell, r, new Color(0.62f, 0.8f, 1f));
        }

        public override string ExtraLabelMouseAttachment(LocalTargetInfo target) =>
            Spell.Ext.opposed && target.Pawn != null ? "성공률 " + Spell.ChanceOn(target.Pawn).ToStringPercent() : null;

        public override bool AICanTargetNow(LocalTargetInfo target) => target.Pawn != null && Valid(target);

        public override bool Valid(LocalTargetInfo target, bool throwMessages = false)
        {
            string why = Refuse(target);
            if (why == null) return base.Valid(target, throwMessages);
            if (throwMessages) Messages.Message(parent.def.LabelCap + ": " + why, Caster, MessageTypeDefOf.RejectInput, false);
            return false;
        }

        string Refuse(LocalTargetInfo t)
        {
            Pawn p = t.Pawn; Map map = Caster.Map; SpellTier tier = Spell.Tier;
            switch (Props.effect)
            {
                case SpellEffect.Disarm:
                    return p?.equipment?.Primary == null ? "대상이 무기를 들고 있지 않습니다." : CanDisarm(p.equipment.Primary) ? null : "지팡이와 근접무기만 떨어뜨릴 수 있습니다.";
                case SpellEffect.HealMinor:
                    return p != null && Injuries(p).Any(i => i.Severity <= tier.extra) ? null : "치료할 수 있는 가벼운 부상이 없습니다.";
                case SpellEffect.HealMajor:
                    return p != null && Injuries(p).Any() ? null : "치료할 상처가 없습니다.";
                case SpellEffect.Obliviate:
                    return p != null && p.RaceProps.Humanlike && p.Faction != Faction.OfPlayer | BadMemories(p).Any() ? null : "지울 나쁜 기억이 없습니다.";
                case SpellEffect.Sleep:
                    return p != null && p.RaceProps.IsFlesh ? null : "잠들 수 없는 대상입니다.";
                case SpellEffect.Imperio:
                    if (p == null || !p.RaceProps.Humanlike || p.Faction == Faction.OfPlayer) return "정착민이 아닌 사람에게만 쓸 수 있습니다.";
                    return p.Downed || p.IsPrisoner || PawnUtility.IsFactionLeader(p) || p.IsQuestLodger() ? "이 대상은 조종할 수 없습니다." : null;
                case SpellEffect.Kill:
                    return p != null && p.RaceProps.IsFlesh ? null : "살아 있는 대상에게만 쓸 수 있습니다.";
                case SpellEffect.Teleport:
                    return t.Cell.InBounds(map) && t.Cell.Standable(map) && !t.Cell.Fogged(map) ? null : "그곳으로는 이동할 수 없습니다.";
                case SpellEffect.Identify:
                    return t.Thing?.TryGetComp<CompUnidentified>()?.identified == false ? null : "감정할 물건이 아닙니다.";
                case SpellEffect.Repair:
                    if (t.Thing == null || !t.Thing.def.useHitPoints || t.Thing is Pawn || t.Thing is Plant) return "수리할 수 있는 물건이 아닙니다.";
                    if (t.Thing.HitPoints >= t.Thing.MaxHitPoints) return "고칠 곳이 없습니다.";
                    return t.Thing.TryGetQuality(out QualityCategory q) && (int)q > (int)tier.extra ? "지금 단계로는 품질이 너무 높아 고칠 수 없습니다." : null;
                case SpellEffect.OpenDoor:
                    return t.Thing is Building_Door d && !d.Open ? null : "닫힌 문에만 쓸 수 있습니다.";
                default: return null;
            }
        }

        public override void Apply(LocalTargetInfo target, LocalTargetInfo dest)
        {
            base.Apply(target, dest);
            if (Props.projectile != null && Caster.Spawned)
            {
                Projectile_Spell s = (Projectile_Spell)GenSpawn.Spawn(Props.projectile, Caster.Position, Caster.Map);
                s.spell = parent.def;
                s.Launch(Caster, Caster.DrawPos, target, target, ProjectileHitFlags.IntendedTarget);
                return;
            }
            Resolve(target.Thing, target.Cell, Caster.Map);
        }

        void Xp(bool ok) => Spell.Magic?.GainXp(Spell.Tier.mana * Rules.XpPerMana * (ok ? 1f : 0.5f));
        static void Say(Thing t, string s) { if (t != null && t.Spawned) MoteMaker.ThrowText(t.DrawPos, t.Map, s); }

        /// <summary>주문이 닿은 순간 성공을 판정하고 효과를 준다. 투사체 주문은 명중했을 때 불린다.</summary>
        public void Resolve(Thing hit, IntVec3 cell, Map map)
        {
            Pawn victim = hit as Pawn; SpellExt x = Spell.Ext; bool place = Props.effect == SpellEffect.Explosion;
            if (map == null || Props.projectile != null && hit == null && !place) { Xp(false); return; }
            bool hostileCast = x.opposed && victim != null && victim != Caster && Props.effect != SpellEffect.Obliviate;
            if (hostileCast && !x.unblockable && victim.TryGetComp<CompMagic>() is CompMagic vm && vm.BlockSpell(Spell.Tier.mana)) { Say(victim, "막음"); Xp(false); return; }
            bool ally = Props.effect == SpellEffect.Sleep && victim != null && victim.Faction == Caster.Faction && !victim.InMentalState;
            bool ok = ally || Rand.Chance(Spell.ChanceOn(victim));
            if (hostileCast && !ally) Offend(victim);
            if (!ok) { Say(hostileCast ? victim : Caster, hostileCast ? "저항함" : "주문 실패"); Xp(false); return; }
            Do(hit, victim, cell, map, Spell.Tier);
            Xp(true);
        }

        void Offend(Pawn v)
        {
            Faction f = v.HomeFaction;
            if (Caster.Faction == Faction.OfPlayer && f != null && f != Faction.OfPlayer && !f.HostileTo(Faction.OfPlayer) && !v.IsPrisoner)
                Faction.OfPlayer.TryAffectGoodwillWith(f, -15, true, true, HistoryEventDefOf.UsedHarmfulAbility);
        }

        void Do(Thing hit, Pawn v, IntVec3 cell, Map map, SpellTier t)
        {
            switch (Props.effect)
            {
                case SpellEffect.Hediff:
                    if (t.power > 0f && Props.damage != null) Hurt(v, Props.damage, t.power);
                    if (!v.Dead) AddTimed(v, Props.hediff, t.extra > 0f ? t.extra : 1f, t.duration);
                    break;
                case SpellEffect.Damage:
                    for (int i = 0; i < Mathf.Max(1, Mathf.RoundToInt(t.extra)) && !hit.Destroyed; i++) Hurt(hit, Props.damage, t.power);
                    break;
                case SpellEffect.Explosion:
                    GenExplosion.DoExplosion(cell, map, t.radius, Props.damage, Caster, Mathf.RoundToInt(t.power));
                    break;
                case SpellEffect.Stun: v.stances.stunner.StunFor(t.duration.SecondsToTicks(), Caster); break;
                case SpellEffect.Disarm:
                    if (v.equipment?.Primary != null && CanDisarm(v.equipment.Primary)) v.equipment.TryDropEquipment(v.equipment.Primary, out _, v.Position, v.Faction != Faction.OfPlayer);
                    break;
                case SpellEffect.Shield: Spell.Magic?.RaiseShield(t.power, t.duration); break;
                case SpellEffect.Field:
                {
                    SpellField f = (SpellField)ThingMaker.MakeThing(Props.thing);
                    f.Setup(Caster, t.power, t.radius, t.duration); GenSpawn.Spawn(f, cell, map); break;
                }
                case SpellEffect.Interceptor:
                {
                    Thing b = GenSpawn.Spawn(ThingMaker.MakeThing(Props.thingByTier[Mathf.Min(Spell.TierIndex, Props.thingByTier.Count - 1)]), cell, map);
                    b.SetFaction(Caster.Faction); break;
                }
                case SpellEffect.HealMinor: Heal(v, t.power, t.extra); break;
                case SpellEffect.HealMajor:
                    foreach (Hediff h in v.health.hediffSet.hediffs.Where(h => h.Bleeding && h.TendableNow()).ToList()) h.Tended(t.extra, t.extra);
                    Heal(v, t.power, float.MaxValue); break;
                case SpellEffect.PartyHediff:
                    foreach (Pawn p in map.mapPawns.FreeColonistsSpawned.Where(p => CompMagic.Of(p) != null).ToList()) { AddTimed(p, Props.hediff, t.power, t.duration); CompMagic.Of(p).Sync(); }
                    break;
                case SpellEffect.Obliviate: Obliviate(v, t); break;
                case SpellEffect.Sleep:
                    if (v.InMentalState) v.MentalState.RecoverFromState();
                    AddTimed(v, Props.hediff, 1f, t.duration); break;
                case SpellEffect.Light:
                {
                    foreach (SpellField old in map.listerThings.ThingsOfDef(Props.thing).OfType<SpellField>().Where(o => o.owner == Caster).ToList()) old.Destroy();
                    SpellField f = (SpellField)ThingMaker.MakeThing(Props.thing);
                    f.Setup(Caster, 0f, t.radius, t.duration); GenSpawn.Spawn(f, Caster.Position, map); break;
                }
                case SpellEffect.Teleport:
                    FleckMaker.Static(Caster.DrawPos, map, FleckDefOf.PsycastSkipFlashEntry);
                    Caster.Position = cell; Caster.Notify_Teleported();
                    FleckMaker.Static(cell, map, FleckDefOf.PsycastSkipInnerExit);
                    SoundDefOf.Psycast_Skip_Entry.PlayOneShot(new TargetInfo(cell, map)); break;
                case SpellEffect.Identify: hit.TryGetComp<CompUnidentified>()?.Identify(Caster); break;
                case SpellEffect.Imperio: HediffComp_Imperio.Take(v, Props.hediff, t.duration); break;
                case SpellEffect.Kill:
                    if (Rand.Chance(t.extra)) v.Kill(new DamageInfo(Props.damage, 999f, 999f, -1f, Caster));
                    else { Hurt(v, Props.damage, t.power); Say(v, "즉사는 면함"); }
                    break;
                case SpellEffect.Repair: hit.HitPoints = Mathf.Min(hit.MaxHitPoints, hit.HitPoints + Mathf.CeilToInt(hit.MaxHitPoints * t.power)); break;
                case SpellEffect.Weather:
                    map.gameConditionManager.GetActiveCondition(Props.condition)?.End();
                    map.gameConditionManager.RegisterCondition(GameConditionMaker.MakeCondition(Props.condition, t.duration.SecondsToTicks())); break;
                case SpellEffect.CleanFilth:
                    foreach (IntVec3 c in GenRadial.RadialCellsAround(cell, t.radius, true)) if (c.InBounds(map) && !c.Fogged(map)) FilthMaker.RemoveAllFilth(c, map);
                    break;
                case SpellEffect.GrowPlants:
                    foreach (Plant p in GenRadial.RadialDistinctThingsAround(cell, map, t.radius, true).OfType<Plant>().Where(p => p.sown).ToList())
                    { p.Growth = Mathf.Min(1f, p.Growth + t.power); map.mapDrawer.MapMeshDirty(p.Position, MapMeshFlagDefOf.Things); }
                    break;
                case SpellEffect.OpenDoor:
                {
                    Building_Door d = (Building_Door)hit; d.SetForbidden(false, false); d.StartManualOpenBy(Caster);
                    HoldOpen?.SetValue(d, true); map.reachability.ClearCache(); break;
                }
                case SpellEffect.Sentinels: CompSentinel.Summon(Caster, Props.pawnKind, Mathf.RoundToInt(t.power), cell, map, t.duration); break;
            }
        }

        static bool CanDisarm(Thing e) => e.def.IsMeleeWeapon || e.def.weaponTags != null && e.def.weaponTags.Contains("WW_Wand");
        void Hurt(Thing t, DamageDef d, float amount) => t.TakeDamage(new DamageInfo(d, amount, Props.effect == SpellEffect.Kill ? 1f : d.defaultArmorPenetration, -1f, Caster));

        static IEnumerable<Hediff_Injury> Injuries(Pawn p) => p.health.hediffSet.hediffs.OfType<Hediff_Injury>().Where(i => !i.IsPermanent());
        static void Heal(Pawn p, float pool, float maxSeverity)
        {
            foreach (Hediff_Injury i in Injuries(p).Where(i => i.Severity <= maxSeverity).OrderByDescending(i => i.Severity).ToList())
            {
                if (pool <= 0f) break;
                float a = Mathf.Min(pool, i.Severity); pool -= a; i.Heal(a);
            }
        }

        static IEnumerable<Thought_MemorySocial> BadMemories(Pawn p) =>
            p.needs?.mood?.thoughts.memories.Memories.OfType<Thought_MemorySocial>().Where(m => m.otherPawn?.Faction == Faction.OfPlayer && m.OpinionOffset() < 0f) ?? Enumerable.Empty<Thought_MemorySocial>();

        static void Obliviate(Pawn v, SpellTier t)
        {
            foreach (Thought_MemorySocial m in BadMemories(v).OrderBy(m => m.OpinionOffset()).Take(Mathf.RoundToInt(t.power)).ToList()) v.needs.mood.thoughts.memories.RemoveMemory(m);
            Faction f = v.HomeFaction;
            if (f != null && f != Faction.OfPlayer && !f.def.permanentEnemy) f.TryAffectGoodwillWith(Faction.OfPlayer, Mathf.RoundToInt(t.extra));
        }

        public static Hediff AddTimed(Pawn p, HediffDef def, float severity, float seconds)
        {
            Hediff old = p.health.hediffSet.GetFirstHediffOfDef(def); if (old != null) p.health.RemoveHediff(old);
            Hediff h = HediffMaker.MakeHediff(def, p); h.Severity = severity;
            HediffComp_Disappears c = h.TryGetComp<HediffComp_Disappears>();
            if (c != null) { c.ticksToDisappear = seconds.SecondsToTicks(); c.disappearsAfterTicks = c.ticksToDisappear; }
            p.health.AddHediff(h); return h;
        }
    }

    /// <summary>주문 투사체. 피해는 직접 주지 않고 닿은 대상을 주문에 알린다.</summary>
    public class Projectile_Spell : Projectile
    {
        public AbilityDef spell;
        protected override void Impact(Thing hitThing, bool blockedByShield = false)
        {
            Map map = Map; IntVec3 pos = Position; Pawn caster = launcher as Pawn;
            base.Impact(hitThing, blockedByShield);
            Ability a = caster?.abilities?.GetAbility(spell);
            a?.CompOfType<CompAbilityEffect_Spell>()?.Resolve(blockedByShield ? null : hitThing, pos, blockedByShield ? null : map);
        }
        public override void ExposeData() { base.ExposeData(); Scribe_Defs.Look(ref spell, "spell"); }
    }
}
