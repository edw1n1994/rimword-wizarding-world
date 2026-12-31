using System.Collections.Generic;
using System.Linq;
using RimWorld;
using UnityEngine;
using Verse;
using Verse.Sound;

namespace WizardingWorld
{
    public class CompProperties_Magic : CompProperties
    {
        public CompProperties_Magic() { compClass = typeof(CompMagic); }
    }

    /// <summary>마법사 한 명의 마력, 숏컷, 프로테고 보호막.</summary>
    public class CompMagic : ThingComp
    {
        public float mana = 100f;
        public List<AbilityDef> slots = new List<AbilityDef>();
        public List<AbilityDef> fromBooks = new List<AbilityDef>();
        float shield; int shieldEnd = -1; bool rolled;

        public Pawn Pawn => (Pawn)parent;
        public bool IsMage => Pawn.story?.traits != null && Pawn.story.traits.HasTrait(WW_DefOf.WW_Trait_Magical);
        public static CompMagic Of(Pawn p) { CompMagic c = p?.TryGetComp<CompMagic>(); return c != null && c.IsMage ? c : null; }
        public static int LevelOf(Pawn p) => Of(p)?.Level ?? 0;
        /// <summary>캐릭터 창에 나오는 마법 기술. 경험치도 여기에 쌓인다.</summary>
        public SkillRecord Skill => Pawn.skills?.GetSkill(WW_DefOf.WW_Skill_Magic);
        public int SkillLevel => Skill?.Level ?? 0;
        public int level => Rules.LevelOfSkill(SkillLevel);
        float Sev(HediffDef d) => Pawn.health?.hediffSet?.GetFirstHediffOfDef(d)?.Severity ?? 0f;
        /// <summary>Magicus Extremos 보너스를 더한 레벨. 상한은 10.</summary>
        public int Level => Mathf.Min(Rules.MaxLevel, level + Mathf.RoundToInt(Sev(WW_DefOf.WW_Hediff_MagicusExtremos)));
        /// <summary>주문을 쓰려면 지팡이를 손에 들고 있어야 한다.</summary>
        public bool HasWand => IsWand(Pawn.equipment?.Primary?.def);
        public static bool IsWand(ThingDef d) => d?.weaponTags?.Contains("WW_Wand") ?? false;
        public float MaxMana => Rules.MaxMana(level);
        public bool Silenced => Pawn.health.hediffSet.HasHediff(WW_DefOf.WW_Hediff_Silencio);
        public bool ShieldUp => shield > 0f && Find.TickManager.TicksGame < shieldEnd;

        public static IEnumerable<AbilityDef> AllSpells => DefDatabase<AbilityDef>.AllDefsListForReading.Where(d => d.HasModExtension<SpellExt>());

        /// <summary>배우지 못한 이유. null이면 쓸 수 있다.</summary>
        public string LockReason(AbilityDef d)
        {
            SpellExt x = d.GetModExtension<SpellExt>();
            if (x.fromBook && !fromBooks.Contains(d)) return "마법서를 읽어야 함";
            if (Pawn.Faction == Faction.OfPlayer)
                foreach (ResearchProjectDef r in x.research) if (!r.IsFinished) return "연구 필요: " + r.label;
            if (Level < x.tiers[0].level) return "마법 " + Rules.SkillFor(x.tiers[0].level) + " 필요";
            return null;
        }

        public void Sync()
        {
            if (!IsMage || Pawn.abilities == null) return;
            foreach (AbilityDef d in AllSpells)
            {
                bool can = LockReason(d) == null;
                Ability a = Pawn.abilities.GetAbility(d);
                if (can && a == null)
                {
                    Pawn.abilities.GainAbility(d);
                    if (Pawn.Faction == Faction.OfPlayer && slots.Count < Rules.MaxSlots && !slots.Contains(d)) slots.Add(d);
                }
                // 레벨 보너스가 끝나 자격을 잃은 주문은 거둔다. 시전 중이면 다음 확인으로 미룬다
                else if (!can && a != null && !a.Casting) Pawn.abilities.RemoveAbility(d);
            }
        }

        public bool ToggleSlot(AbilityDef d)
        {
            if (slots.Remove(d)) return true;
            if (slots.Count >= Rules.MaxSlots) return false;
            slots.Add(d); return true;
        }

        public void Spend(float amount) { mana = Mathf.Max(0f, mana - amount); }

        public void GainXp(float amount)
        {
            int before = level;
            Skill?.Learn(amount);
            if (level <= before) return;
            Sync();
            if (PawnUtility.ShouldSendNotificationAbout(Pawn)) Messages.Message(Pawn.LabelShortCap + "의 마법 레벨이 " + level + "이 되었습니다.", Pawn, MessageTypeDefOf.PositiveEvent);
        }

        public override void PostSpawnSetup(bool respawningAfterLoad)
        {
            base.PostSpawnSetup(respawningAfterLoad);
            if (!rolled && IsMage)
            {
                rolled = true;
                mana = MaxMana;
            }
            Sync();
        }

        public override void CompTickInterval(int delta)
        {
            if (!parent.IsHashIntervalTick(150, delta) || !IsMage) return;
            mana = Mathf.Min(MaxMana, mana + MaxMana * Rules.RegenPerDay * 150f / 60000f);
            if (parent.IsHashIntervalTick(600, delta)) Sync();
            if (shield > 0f && !ShieldUp) shield = 0f;
        }

        public void RaiseShield(float amount, float seconds) { shield = amount; shieldEnd = Find.TickManager.TicksGame + seconds.SecondsToTicks(); }

        /// <summary>보호막이 날아온 주문을 막으면 true.</summary>
        public bool BlockSpell(float cost)
        {
            if (!ShieldUp) return false;
            shield -= cost; HitFx(); return true;
        }

        void HitFx()
        {
            if (!Pawn.Spawned) return;
            SoundDefOf.EnergyShield_AbsorbDamage.PlayOneShot(new TargetInfo(Pawn.Position, Pawn.Map));
            if (shield <= 0f) MoteMaker.ThrowText(Pawn.DrawPos, Pawn.Map, "프로테고 깨짐");
        }

        // 보호막 벨트처럼 원거리와 폭발만 막는다. 근접 공격은 그대로 들어간다
        public override void PostPreApplyDamage(ref DamageInfo dinfo, out bool absorbed)
        {
            absorbed = false;
            if (!ShieldUp || dinfo.Def == WW_DefOf.WW_Damage_Curse || !(dinfo.Def.isRanged || dinfo.Def.isExplosive)) return;
            shield -= dinfo.Amount; HitFx(); absorbed = true;
        }

        public override void PostDraw()
        {
            if (!ShieldUp) return;
            Vector3 p = Pawn.DrawPos; p.y = AltitudeLayer.MoteOverhead.AltitudeFor();
            Matrix4x4 m = default; m.SetTRS(p, Quaternion.identity, new Vector3(1.6f, 1f, 1.6f));
            Graphics.DrawMesh(MeshPool.plane10, m, MagicUI.Bubble, 0);
        }

        public override IEnumerable<Gizmo> CompGetGizmosExtra()
        {
            if (IsMage && Pawn.IsColonistPlayerControlled && Find.Selector.SingleSelectedThing == Pawn) yield return new Gizmo_Magic(this);
        }

        public override void PostExposeData()
        {
            Scribe_Values.Look(ref mana, "wwMana", 100f);
            Scribe_Values.Look(ref shield, "wwShield");
            Scribe_Values.Look(ref shieldEnd, "wwShieldEnd", -1);
            Scribe_Values.Look(ref rolled, "wwRolled");
            Scribe_Collections.Look(ref slots, "wwSlots", LookMode.Def);
            Scribe_Collections.Look(ref fromBooks, "wwBooks", LookMode.Def);
            if (Scribe.mode == LoadSaveMode.PostLoadInit)
            {
                slots = slots?.Where(d => d != null).ToList() ?? new List<AbilityDef>();
                fromBooks = fromBooks?.Where(d => d != null).ToList() ?? new List<AbilityDef>();
            }
        }
    }
}
