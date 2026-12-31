using RimWorld;
using Verse;
using Verse.AI;

namespace WizardingWorld
{
    /// <summary>폭력 불가 마법사도 지팡이는 들 수 있게 한다. 지팡이 공격과 공격 마법은 게임의 폭력 불가 규칙이 막는다.
    /// 게임이 이 종류의 클래스를 스스로 찾아 쓰므로 Harmony가 필요 없다.</summary>
    public class FloatMenuOptionProvider_EquipWand : FloatMenuOptionProvider
    {
        protected override bool Drafted => true;
        protected override bool Undrafted => true;
        protected override bool Multiselect => false;

        public static bool Applies(Pawn p, ThingDef weapon) =>
            CompMagic.IsWand(weapon) && p.equipment != null && CompMagic.Of(p) != null
            && (p.WorkTagIsDisabled(WorkTags.Violent) || p.WorkTagIsDisabled(WorkTags.Shooting));

        protected override FloatMenuOption GetSingleOptionFor(Thing t, FloatMenuContext context)
        {
            Pawn p = context.FirstSelectedPawn;
            if (!t.HasComp<CompEquippable>() || !Applies(p, t.def)) return null;
            string no = !p.CanReach(t, PathEndMode.ClosestTouch, Danger.Deadly) ? "NoPath".Translate().CapitalizeFirst().ToString()
                : !p.health.capacities.CapableOf(PawnCapacityDefOf.Manipulation) ? "Incapable".Translate().CapitalizeFirst().ToString()
                : t.IsBurning() ? "BurningLower".Translate().ToString()
                : p.IsQuestLodger() && !EquipmentUtility.QuestLodgerCanEquip(t, p) ? "QuestRelated".Translate().CapitalizeFirst().ToString()
                : EquipmentUtility.CanEquip(t, p, out string why, checkBonded: false) ? null : why.CapitalizeFirst();
            if (no != null) return new FloatMenuOption("CannotEquip".Translate(t.LabelShort) + ": " + no, null);
            return FloatMenuUtility.DecoratePrioritizedTask(new FloatMenuOption(t.LabelShort + " 들기 (주문 전용)", () =>
            {
                t.SetForbidden(false);
                p.jobs.TryTakeOrderedJob(JobMaker.MakeJob(JobDefOf.Equip, t), JobTag.Misc);
            }, MenuOptionPriority.High), p, t);
        }
    }
}
