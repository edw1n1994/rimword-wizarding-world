using System.Text;
using RimWorld;
using UnityEngine;
using Verse;

namespace WizardingWorld
{
    public class Ability_Spell : Ability
    {
        SpellExt ext;
        public Ability_Spell() { }
        public Ability_Spell(Pawn pawn) : base(pawn) { }
        public Ability_Spell(Pawn pawn, Precept p) : base(pawn, p) { }
        public Ability_Spell(Pawn pawn, AbilityDef def) : base(pawn, def) { }
        public Ability_Spell(Pawn pawn, Precept p, AbilityDef def) : base(pawn, p, def) { }

        public SpellExt Ext => ext ?? (ext = def.GetModExtension<SpellExt>());
        public CompMagic Magic => pawn?.TryGetComp<CompMagic>();
        public int CasterLevel => Magic?.Level ?? 1;
        public int TierIndex => Mathf.Max(0, Rules.TierIndex(Ext.Levels, CasterLevel));
        public SpellTier Tier => Ext.tiers[TierIndex];

        public override AcceptanceReport CanCast
        {
            get
            {
                AcceptanceReport r = base.CanCast;
                if (!r.Accepted) return r;
                CompMagic m = Magic;
                if (m == null || !m.IsMage) return "마법 재능이 없습니다.";
                if (!m.HasWand) return "지팡이를 들어야 주문을 쓸 수 있습니다.";
                if (Ext.combat && pawn.IsColonistPlayerControlled && !pawn.Drafted) return "전투 마법은 소집 상태에서만 쓸 수 있습니다.";
                if (m.Silenced) return "사일렌시오에 걸려 주문을 외울 수 없습니다.";
                if (m.mana < Tier.mana) return "마력이 부족합니다(" + Tier.mana.ToString("0") + " 필요).";
                return true;
            }
        }

        protected override void PreActivate(LocalTargetInfo? target)
        {
            base.PreActivate(target);
            StartCooldown(Tier.cooldown.SecondsToTicks());   // Def의 값 대신 현재 단계의 대기 시간을 쓴다
            Magic?.Spend(Tier.mana);
        }

        public float ChanceOn(Pawn victim)
        {
            bool vs = Ext.opposed && victim != null && victim != pawn;
            return Rules.Chance(Tier.chance, CasterLevel, vs ? CompMagic.LevelOf(victim) : (int?)null);
        }

        public static string Secs(float s) => s >= 1000f ? (s / 1000f).ToString("0.##") + "일" : s >= 125f ? (s * 24f / 1000f).ToString("0.#") + "시간" : s.ToString("0.##") + "초";

        public static string Describe(AbilityDef d, SpellTier t)
        {
            SpellExt x = d.GetModExtension<SpellExt>(); StringBuilder b = new StringBuilder();
            b.Append("마력 " + t.mana.ToString("0") + "  시전 " + t.cast.ToString("0.##") + "초  대기 " + Secs(t.cooldown) + "  " + (t.range > 0f ? "사거리 " + t.range.ToString("0") : "자신"));
            b.Append("\n성공률 " + t.chance.ToStringPercent());
            if (!x.powerLabel.NullOrEmpty()) b.Append("  " + string.Format(x.powerLabel, t.power.ToString("0.##"), t.extra.ToString("0.##")));
            if (t.radius > 0f) b.Append("  반경 " + t.radius.ToString("0.#"));
            if (t.duration > 0f) b.Append("  지속 " + Secs(t.duration));
            return b.ToString();
        }

        public override string Tooltip =>
            def.LabelCap.ToString().Colorize(ColoredText.TipSectionTitleColor) + "  " + (TierIndex + 1) + "단계\n\n" + def.description + "\n\n" + Describe(def, Tier)
            + "\n현재 레벨 보정 성공률 " + Rules.Chance(Tier.chance, CasterLevel, Ext.opposed ? 0 : (int?)null).ToStringPercent() + (Ext.opposed ? " (레벨이 없는 상대)" : "");
    }

    /// <summary>사거리와 시전 시간을 현재 단계에서 읽는다.</summary>
    public class Verb_Spell : Verb_CastAbility
    {
        SpellTier Tier => (ability as Ability_Spell)?.Tier;
        public override float EffectiveRange
        {
            get
            {
                if (Tier == null) return base.EffectiveRange;
                float cap = caster?.MapHeld?.weatherManager.CurWeatherMaxRangeCap ?? -1f;
                return cap >= 0f ? Mathf.Min(cap, Tier.range) : Tier.range;
            }
        }
        // 시전하는 동안 지팡이를 놓치면 주문이 나가지 않는다
        public override bool Available() => base.Available() && (CompMagic.Of(CasterPawn)?.HasWand ?? false);
        public override float WarmupTime => Tier?.cast ?? base.WarmupTime;
    }

    /// <summary>숏컷 순서대로 놓이고, 오른쪽 위에 마력 소모를 보여 주는 단추.</summary>
    public class Command_Spell : Command_Ability
    {
        public Command_Spell(Ability ability, Pawn pawn) : base(ability, pawn) { }
        int Slot => CompMagic.Of(Pawn)?.slots.IndexOf(ability.def) ?? -1;
        public override float Order { get => 5f + Mathf.Max(0, Slot) / 100f; set { } }
        public override string TopRightLabel => (ability as Ability_Spell)?.Tier.mana.ToString("0");
        public override GizmoResult GizmoOnGUI(Vector2 topLeft, float maxWidth, GizmoRenderParms parms)
        {
            switch (Slot)
            {
                case 0: hotKey = KeyBindingDefOf.Misc1; break;
                case 1: hotKey = KeyBindingDefOf.Misc2; break;
                case 2: hotKey = KeyBindingDefOf.Misc3; break;
                case 3: hotKey = KeyBindingDefOf.Misc4; break;
                case 4: hotKey = KeyBindingDefOf.Misc5; break;
                default: hotKey = null; break;
            }
            return base.GizmoOnGUI(topLeft, maxWidth, parms);
        }
    }
}
