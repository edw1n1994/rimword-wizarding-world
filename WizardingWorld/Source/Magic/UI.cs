using System.Collections.Generic;
using System.Linq;
using RimWorld;
using UnityEngine;
using Verse;
using Verse.Sound;

namespace WizardingWorld
{
    [StaticConstructorOnStartup]
    public static class MagicUI
    {
        public static readonly Material Bubble = MaterialPool.MatFrom("Other/ShieldBubble", ShaderDatabase.Transparent, new Color(0.62f, 0.8f, 1f));
        public static readonly Texture2D ManaTex = SolidColorMaterials.NewSolidColorTexture(new Color(0.26f, 0.42f, 0.62f));
        public static readonly Texture2D XpTex = SolidColorMaterials.NewSolidColorTexture(new Color(0.55f, 0.47f, 0.24f));
        public static readonly Texture2D BackTex = SolidColorMaterials.NewSolidColorTexture(new Color(0.12f, 0.12f, 0.13f));
        public static void Bar(Rect r, float pct, Texture2D tex, string label)
        {
            Widgets.FillableBar(r, Mathf.Clamp01(pct), tex, BackTex, true);
            Text.Anchor = TextAnchor.MiddleCenter; Text.Font = GameFont.Tiny; Widgets.Label(r, label);
            Text.Anchor = TextAnchor.UpperLeft; Text.Font = GameFont.Small;
        }
        public static void Mana(Rect r, CompMagic c) => Bar(r, c.mana / c.MaxMana, ManaTex, "마력 " + c.mana.ToString("0") + " / " + c.MaxMana.ToString("0"));
        public static string Title(CompMagic c) => "마법 " + c.SkillLevel + "  (레벨 " + c.level + (c.Level > c.level ? " +" + (c.Level - c.level) : "") + ")";
        public static void Xp(Rect r, CompMagic c)
        {
            SkillRecord s = c.Skill; if (s == null) return;
            bool top = s.levelInt >= SkillRecord.MaxLevel;
            Bar(r, top ? 1f : s.XpProgressPercent, XpTex, top ? "최고 기술" : "경험치 " + s.xpSinceLastLevel.ToString("0") + " / " + s.XpRequiredForLevelUp.ToString("0"));
        }
    }

    /// <summary>선택한 마법사의 레벨과 마력.</summary>
    public class Gizmo_Magic : Gizmo
    {
        readonly CompMagic c;
        public Gizmo_Magic(CompMagic c) { this.c = c; Order = -90f; }
        public override float GetWidth(float maxWidth) => 140f;
        public override GizmoResult GizmoOnGUI(Vector2 topLeft, float maxWidth, GizmoRenderParms parms)
        {
            Rect r = new Rect(topLeft.x, topLeft.y, GetWidth(maxWidth), 75f);
            Widgets.DrawWindowBackground(r);
            Rect q = r.ContractedBy(6f);
            Text.Font = GameFont.Tiny;
            Widgets.Label(new Rect(q.x, q.y, q.width, 18f), MagicUI.Title(c));
            MagicUI.Mana(new Rect(q.x, q.y + 19f, q.width, 22f), c);
            MagicUI.Xp(new Rect(q.x, q.y + 44f, q.width, 18f), c);
            Text.Font = GameFont.Small;
            return new GizmoResult(GizmoState.Clear);
        }
    }

    /// <summary>캐릭터 창의 마법 탭. 배운 주문 가운데 숏컷에 놓을 것을 최대 5개 고른다.</summary>
    public class ITab_Pawn_Magic : ITab
    {
        static readonly string[] Cats = { "전투", "방어", "보조", "공간", "일상", "어둠", "고대" };
        Vector2 scroll;
        public ITab_Pawn_Magic() { size = new Vector2(560f, 560f); labelKey = "WW_TabMagic"; }
        public override bool IsVisible => SelPawn != null && SelPawn.Faction == Faction.OfPlayer && CompMagic.Of(SelPawn) != null;

        protected override void FillTab()
        {
            CompMagic c = CompMagic.Of(SelPawn); if (c == null) return;
            Rect r = new Rect(0f, 0f, size.x, size.y).ContractedBy(16f);
            Text.Font = GameFont.Medium; Widgets.Label(new Rect(r.x, r.y, 220f, 30f), MagicUI.Title(c)); Text.Font = GameFont.Small;
            MagicUI.Mana(new Rect(r.x + 230f, r.y + 4f, 135f, 22f), c); MagicUI.Xp(new Rect(r.x + 372f, r.y + 4f, 135f, 22f), c);
            // 숏컷 5칸
            float y = r.y + 40f; Widgets.Label(new Rect(r.x, y, r.width, 22f), "숏컷 (" + c.slots.Count + " / " + Rules.MaxSlots + ")  누르면 빠진다" + (c.HasWand ? "" : "   지팡이를 들어야 주문을 쓸 수 있다")); y += 24f;
            AbilityDef remove = null;
            for (int i = 0; i < Rules.MaxSlots; i++)
            {
                Rect b = new Rect(r.x + i * 72f, y, 64f, 64f); Widgets.DrawMenuSection(b);
                if (i >= c.slots.Count) continue;
                AbilityDef d = c.slots[i]; bool usable = c.LockReason(d) == null;
                GUI.color = usable ? Color.white : new Color(1f, 1f, 1f, 0.35f); GUI.DrawTexture(b.ContractedBy(3f), d.uiIcon); GUI.color = Color.white;
                Widgets.DrawHighlightIfMouseover(b); TooltipHandler.TipRegion(b, d.LabelCap);
                if (Widgets.ButtonInvisible(b)) remove = d;
            }
            if (remove != null) { c.ToggleSlot(remove); SoundDefOf.Tick_Low.PlayOneShotOnCamera(); }
            y += 74f;
            // 주문 목록
            List<AbilityDef> all = CompMagic.AllSpells.ToList(); const float H = 56f;
            float h = Cats.Count(k => all.Any(d => d.GetModExtension<SpellExt>().category == k)) * 28f + all.Count * H;
            Rect outR = new Rect(r.x, y, r.width, r.yMax - y); Rect view = new Rect(0f, 0f, outR.width - 18f, h);
            Widgets.BeginScrollView(outR, ref scroll, view); float cy = 0f;
            foreach (string k in Cats)
            {
                List<AbilityDef> L = all.Where(d => d.GetModExtension<SpellExt>().category == k).OrderBy(d => d.GetModExtension<SpellExt>().tiers[0].level).ToList();
                if (L.Count == 0) continue;
                Widgets.Label(new Rect(4f, cy + 4f, 300f, 22f), k + " 마법" + (L[0].GetModExtension<SpellExt>().combat ? "  (소집 상태에서만 사용)" : "")); cy += 28f;
                foreach (AbilityDef d in L) { Row(new Rect(0f, cy, view.width, H - 4f), d, c); cy += H; }
            }
            Widgets.EndScrollView();
        }

        void Row(Rect r, AbilityDef d, CompMagic c)
        {
            SpellExt x = d.GetModExtension<SpellExt>(); string why = c.LockReason(d); int ti = Mathf.Max(0, Rules.TierIndex(x.Levels, c.Level));
            Widgets.DrawLightHighlight(r); Widgets.DrawHighlightIfMouseover(r);
            GUI.color = why == null ? Color.white : new Color(1f, 1f, 1f, 0.4f);
            GUI.DrawTexture(new Rect(r.x + 4f, r.y + 4f, 44f, 44f), d.uiIcon);
            Widgets.Label(new Rect(r.x + 56f, r.y + 2f, 300f, 22f), d.LabelCap + (why == null ? "  " + (ti + 1) + "단계" : ""));
            Text.Font = GameFont.Tiny;
            string next = why ?? (ti + 1 < x.tiers.Count ? "다음 강화: 마법 " + Rules.SkillFor(x.tiers[ti + 1].level) : "강화 완료");
            Widgets.Label(new Rect(r.x + 56f, r.y + 26f, 330f, 20f), "마력 " + x.tiers[ti].mana.ToString("0") + "   대기 " + Ability_Spell.Secs(x.tiers[ti].cooldown) + "   " + next);
            Text.Font = GameFont.Small; GUI.color = Color.white;
            string tip = d.LabelCap + "\n\n" + d.description; for (int i = 0; i < x.tiers.Count; i++) tip += "\n\n" + (i + 1) + "단계 (마법 " + Rules.SkillFor(x.tiers[i].level) + ")\n" + Ability_Spell.Describe(d, x.tiers[i]);
            Rect btn = new Rect(r.xMax - 96f, r.y + 10f, 90f, 30f);
            TooltipHandler.TipRegion(new Rect(r.x, r.y, r.width - 100f, r.height), tip);
            if (why != null) return;
            bool on = c.slots.Contains(d);
            if (Widgets.ButtonText(btn, on ? "빼기" : "숏컷에 놓기"))
            {
                if (c.ToggleSlot(d)) SoundDefOf.Tick_High.PlayOneShotOnCamera();
                else Messages.Message("숏컷은 최대 " + Rules.MaxSlots + "개입니다.", MessageTypeDefOf.RejectInput, false);
            }
        }
    }
}
