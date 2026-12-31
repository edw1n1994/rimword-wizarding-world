using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using RimWorld;
using UnityEngine;
using Verse;

namespace WizardingWorld
{
    /// <summary>바다가 있는 지도에서만 나오는 동물(히포캄푸스) 표시.</summary>
    public class SeaAnimal : DefModExtension { }

    public class RareBeasts : DefModExtension
    {
        public List<Group> groups = new List<Group>();
        public class Group
        {
            public List<PawnKindDef> kinds;   // 여럿이면 그중 하나(용 10품종)
            public float weight = 1f;
            public IntRange count = new IntRange(1, 1);
        }
    }

    /// <summary>바닐라 트럼보 방문과 같은 방식으로 XXXXX 등급 생물이 지나간다.</summary>
    public class IncidentWorker_RareBeast : IncidentWorker
    {
        private static bool Entry(Map map, out IntVec3 cell) => RCellFinder.TryFindRandomPawnEntryCell(out cell, map, CellFinder.EdgeRoadChance_Animal + 0.2f);

        private List<RareBeasts.Group> Usable(Map map) => def.GetModExtension<RareBeasts>().groups
            .Where(g => map.mapTemperature.SeasonAndOutdoorTemperatureAcceptableFor(g.kinds[0].race)).ToList();

        protected override bool CanFireNowSub(IncidentParms parms)
        {
            Map map = (Map)parms.target;
            return !map.gameConditionManager.ConditionIsActive(GameConditionDefOf.ToxicFallout) && Usable(map).Count > 0 && Entry(map, out _);
        }

        /// <summary>마릿수: 위협 점수를 전투력으로 나누되 정해진 범위를 넘지 않는다.</summary>
        public static int CountFor(float points, float combatPower, IntRange range) =>
            Mathf.Clamp(GenMath.RoundRandom(points / combatPower), range.min, range.RandomInRange);

        protected override bool TryExecuteWorker(IncidentParms parms)
        {
            Map map = (Map)parms.target;
            if (!Entry(map, out IntVec3 cell) || !Usable(map).TryRandomElementByWeight(g => g.weight, out RareBeasts.Group group)) return false;
            PawnKindDef kind = group.kinds.RandomElement();
            int count = CountFor(StorytellerUtility.DefaultThreatPointsNow(map), kind.combatPower, group.count);
            int stay = Rand.RangeInclusive(90000, 150000);
            if (!RCellFinder.TryFindRandomCellOutsideColonyNearTheCenterOfTheMap(cell, map, 10f, out IntVec3 goal)) goal = IntVec3.Invalid;
            Pawn pawn = null;
            for (int i = 0; i < count; i++)
            {
                pawn = PawnGenerator.GeneratePawn(kind);
                GenSpawn.Spawn(pawn, CellFinder.RandomClosewalkCellNear(cell, map, 10), map, Rot4.Random);
                pawn.mindState.exitMapAfterTick = Find.TickManager.TicksGame + stay;
                if (goal.IsValid) pawn.mindState.forcedGotoPosition = CellFinder.RandomClosewalkCellNear(goal, map, 10);
            }
            SendStandardLetter("WW_LetterLabelRareBeast".Translate(kind.label), "WW_LetterRareBeast".Translate(kind.label), LetterDefOf.NeutralEvent, parms, pawn);
            return true;
        }
    }

    /// <summary>바닐라의 해안 동물 기능은 DLC가 있어야 켜진다. 표시가 붙은 동물만 같은 규칙을 쓰게 한다.</summary>
    [HarmonyPatch(typeof(BiomeDef), nameof(BiomeDef.ShouldSpawnAnimalOnCoast))]
    public static class Patch_SeaEntry
    {
        public static void Postfix(PawnKindDef animalDef, ref bool __result) { if (animalDef.race.HasModExtension<SeaAnimal>()) __result = true; }
    }

    [HarmonyPatch(typeof(WildAnimalSpawner), "CommonalityOfAnimalNow")]
    public static class Patch_SeaOnly
    {
        public static void Postfix(PawnKindDef def, Map ___map, ref float __result) { if (__result > 0f && def.race.HasModExtension<SeaAnimal>() && !___map.TileInfo.IsCoastal) __result = 0f; }
    }
}
