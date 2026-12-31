using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace WizardingWorld
{
    /// <summary>마법 기술(WW_Skill_Magic)을 바닐라 기술 사이에 끼우는 데 필요한 수정만 모은다.</summary>
    [StaticConstructorOnStartup]
    public static class MagicSkill
    {
        static MagicSkill()
        {
            new Harmony("local.wizardingworld").PatchAll(typeof(MagicSkill).Assembly);
            CharacterCardUtility.BasePawnCardSize.y += SkillUI.SkillHeight + SkillUI.SkillYSpacing;   // 기술이 한 줄 늘었다
        }

        /// <summary>마법 재능이 없는 사람의 마법 기술인가.</summary>
        public static bool Barred(SkillDef d, Pawn p) => d == WW_DefOf.WW_Skill_Magic && p.story?.traits?.HasTrait(WW_DefOf.WW_Trait_Magical) != true;
    }

    // 시작 인물을 고르는 창 두 곳도 기술 한 줄만큼 키운다. 그대로 두면 마지막 줄이 잘린다
    [HarmonyPatch]
    static class Patch_StartPageHeight
    {
        static IEnumerable<MethodBase> TargetMethods()
        {
            yield return AccessTools.PropertyGetter(typeof(Page), nameof(Page.InitialSize));
            yield return AccessTools.PropertyGetter(typeof(Dialog_ChooseNewWanderers), nameof(Window.InitialSize));
        }
        static void Postfix(Window __instance, ref Vector2 __result)
        {
            if (__instance is Page_ConfigureStartingPawns || __instance is Dialog_ChooseNewWanderers) __result.y += SkillUI.SkillHeight + SkillUI.SkillYSpacing;
        }
    }

    // 머글은 마법 기술이 "-"로 나오고 배울 수도 없다
    [HarmonyPatch(typeof(SkillRecord), nameof(SkillRecord.TotallyDisabled), MethodType.Getter)]
    static class Patch_TotallyDisabled
    {
        static void Postfix(SkillRecord __instance, ref bool __result) { if (!__result) __result = MagicSkill.Barred(__instance.def, __instance.Pawn); }
    }

    [HarmonyPatch(typeof(SkillRecord), nameof(SkillRecord.PermanentlyDisabled), MethodType.Getter)]
    static class Patch_PermanentlyDisabled
    {
        static void Postfix(SkillRecord __instance, ref bool __result) { if (!__result) __result = MagicSkill.Barred(__instance.def, __instance.Pawn); }
    }

    // 바닐라 기술은 10부터 저절로 떨어진다. 마법은 떨어지지 않는다
    [HarmonyPatch(typeof(SkillRecord), nameof(SkillRecord.Interval))]
    static class Patch_NoDecay
    {
        static bool Prefix(SkillRecord __instance) => __instance.def != WW_DefOf.WW_Skill_Magic;
    }

    // 외부 마법사의 기술은 인물을 만들 때 정한다. 인물 종류에 범위가 적혀 있으면 그 값을 따른다
    [HarmonyPatch(typeof(PawnGenerator), "FinalLevelOfSkill")]
    static class Patch_OutsiderSkill
    {
        static void Postfix(Pawn pawn, SkillDef sk, PawnGenerationRequest request, ref int __result)
        {
            if (sk != WW_DefOf.WW_Skill_Magic) return;
            if (MagicSkill.Barred(sk, pawn)) { __result = 0; return; }
            if (request.Faction != null && request.Faction.IsPlayer) return;
            if (pawn.kindDef.skills != null && pawn.kindDef.skills.Any(r => r.Skill == sk)) return;
            __result = Rand.RangeInclusive(1, 12);
        }
    }
}
