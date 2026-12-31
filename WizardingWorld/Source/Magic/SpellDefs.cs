using System.Collections.Generic;
using RimWorld;
using Verse;

namespace WizardingWorld
{
    public enum SpellEffect
    {
        Hediff, Damage, Explosion, Stun, Disarm, Shield, Field, Interceptor, HealMinor, HealMajor, PartyHediff,
        Obliviate, Sleep, Light, Teleport, Identify, Imperio, Kill, Repair, Weather, CleanFilth, GrowPlants, OpenDoor, Sentinels
    }

    /// <summary>주문 한 단계의 수치. 시간은 초, 마력은 최대치 100 기준.</summary>
    public class SpellTier
    {
        public int level = 1;
        public float range;
        public float cast = 1f;
        public float cooldown = 10f;
        public float mana = 10f;
        public float chance = 1f;
        public float power;
        public float duration;
        public float radius;
        public float extra;
    }

    public class SpellExt : DefModExtension
    {
        public string category;
        public string stage;                 // 0, 1, 2, 3, d
        public bool combat;                  // 소집 상태에서만 쓴다
        public bool opposed;                 // 상대 레벨에 따라 성공률이 달라진다
        public bool unblockable;             // 프로테고로 막지 못한다
        public bool fromBook;                // 서적으로만 배운다
        public string powerLabel;            // 화면에 표시할 효과 이름. {0}=power, {1}=extra
        public List<ResearchProjectDef> research = new List<ResearchProjectDef>();
        public List<SpellTier> tiers = new List<SpellTier>();
        int[] levels;
        public int[] Levels
        {
            get
            {
                if (levels == null) { levels = new int[tiers.Count]; for (int i = 0; i < levels.Length; i++) levels[i] = tiers[i].level; }
                return levels;
            }
        }
        public override IEnumerable<string> ConfigErrors()
        {
            foreach (string e in base.ConfigErrors()) yield return e;
            if (tiers.Count != 3) yield return "주문에는 단계가 3개 있어야 한다";
        }
    }

    [DefOf]
    public static class WW_DefOf
    {
        public static TraitDef WW_Trait_Magical;
        public static SkillDef WW_Skill_Magic;
        public static HediffDef WW_Hediff_Silencio;
        public static HediffDef WW_Hediff_MagicusExtremos;
        public static HediffDef WW_Hediff_Impedimenta;
        public static DamageDef WW_Damage_Curse;
        static WW_DefOf() { DefOfHelper.EnsureInitializedInCtor(typeof(WW_DefOf)); }
    }
}
