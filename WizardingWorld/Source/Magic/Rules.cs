using System;

namespace WizardingWorld
{
    /// <summary>게임 없이도 검산할 수 있는 순수 계산식만 모은다.</summary>
    public static class Rules
    {
        public const int MaxLevel = 10;
        public const int MaxSlots = 5;
        public const float RegenPerDay = 0.48f;   // 하루에 회복하는 최대 마력의 비율(RoM: 150틱마다 0.12%)
        public const float XpPerMana = 60f;   // 마법 기술 경험치. 열정과 학습 속도는 바닐라가 곱한다

        /// <summary>마법 기술 0~20을 마법 레벨 1~10으로 바꾼다. 기술 2마다 1레벨.</summary>
        public static int LevelOfSkill(int skill) => Math.Min(MaxLevel, Math.Max(1, (skill + 1) / 2));
        /// <summary>그 레벨이 되는 가장 낮은 마법 기술.</summary>
        public static int SkillFor(int level) => level <= 1 ? 0 : 2 * level - 1;
        public static float MaxMana(int level) => 100f + 5f * (Math.Min(Math.Max(level, 1), MaxLevel) - 1);

        /// <summary>쓸 수 있는 가장 높은 단계의 번호. 첫 단계 레벨에 못 미치면 -1.</summary>
        public static int TierIndex(int[] tierLevels, int level)
        {
            int r = -1;
            for (int i = 0; i < tierLevels.Length; i++) if (level >= tierLevels[i]) r = i;
            return r;
        }

        /// <summary>상대가 있으면 레벨 차이마다 3%p, 없으면 시전자 레벨마다 1%p를 더한다.</summary>
        public static float Chance(float baseChance, int caster, int? target)
        {
            float c = target.HasValue ? baseChance + 0.03f * (caster - target.Value) : baseChance + 0.01f * (caster - 1);
            return Math.Min(target.HasValue ? 0.98f : 1f, Math.Max(0.05f, c));
        }
    }
}
