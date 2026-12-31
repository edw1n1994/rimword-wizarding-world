using System.Collections.Generic;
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
